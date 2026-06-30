from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from reportlab.lib import colors
from barcode import Code128
from barcode.writer import ImageWriter
import json
from .models import PlantillaCarnet, ElementoPlantilla
from carnets_persona.models import CarnetPersona

from django.shortcuts import get_object_or_404
from django.http import HttpResponse

def editar_plantilla(request, pk):
    plantilla = get_object_or_404(PlantillaCarnet, pk=pk)
    dims = plantilla.get_dimensiones_px()
    return render(request, 'carnets/editor_plantilla.html', {
        'plantilla': plantilla,
        'canvas_w': dims['w'],
        'canvas_h': dims['h']
    })

@require_POST
def cambiar_orientacion(request, pk):
    plantilla = get_object_or_404(PlantillaCarnet, pk=pk)
    plantilla.orientacion = request.POST.get('orientacion', 'H')
    plantilla.save()
    return redirect('editar_plantilla', pk=pk)

@require_POST
def crear_elemento(request):
    data = json.loads(request.body)
    
    texto = data['texto_fijo'] or data['tipo']
    
    elemento = ElementoPlantilla.objects.create(
        plantilla_id=data['plantilla_id'],
        tipo=data['tipo'],
        x=float(data['x']),
        y=float(data['y']),
        color=data['color'],
        texto_fijo = texto,
        width=float(data.get('width', 150)),
        height=float(data.get('height', 30))
    )
    return JsonResponse({
        'status': 'ok',
        'id': elemento.id,
        'tipo': elemento.tipo,
        'get_tipo_display': elemento.get_tipo_display()
    })

@csrf_exempt
def guardar_plantilla(request, pk):
    if request.method == 'POST':
        plantilla = PlantillaCarnet.objects.get(pk=pk)
        data = json.loads(request.body)
        
        # Borra elementos que ya no están
        ids_enviados = [e.get('id') for e in data['elementos'] if e.get('id')]
        plantilla.elementos.exclude(id__in=ids_enviados).delete()

        texto = data['texto_fijo'] or data['tipo']
        
        for elem_data in data['elementos']:
            elem_id = elem_data.get('id')
            defaults = {
                'tipo': elem_data['tipo'],
                'texto_fijo': texto,
                'x': elem_data['x'],
                'y': elem_data['y'],
                'width': elem_data['width'],
                'height': elem_data['height'],
                'font_size': elem_data['font_size'],
                'font_family': elem_data['font_family'],
                'color': elem_data.get('color', "#3A3838"),
                'background_color': elem_data.get('background_color', ''),
                'font_weight': elem_data.get('font_weight', 'normal'),
                'text_align': elem_data.get('text_align', 'left'),
            }
            if elem_id:
                ElementoPlantilla.objects.filter(id=elem_id).update(**defaults)
            else:
                ElementoPlantilla.objects.create(plantilla=plantilla, **defaults)
        
        return JsonResponse({'status': 'ok'})
    
@require_POST
def actualizar_elemento(request):
    data = json.loads(request.body)
    #print('Recibido:', data) # probar
    elem = ElementoPlantilla.objects.get(id=data['id'])

    # Lista completa de campos que se pueden actualizar
    campos = ['x','y','width','height','font_size','font_family','color',
              'background_color','font_weight','text_align','texto_fijo']
    
    for campo in campos:
        if campo in data:
            setattr(elem, campo, data[campo])

    elem.save()
    return JsonResponse({'status': 'ok'})

@require_POST
def eliminar_elemento(request):
    data = json.loads(request.body)
    ElementoPlantilla.objects.filter(id=data['id']).delete()
    return JsonResponse({'status': 'ok'})


## PDF

from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from django.http import FileResponse
import io
import qrcode
from barcode import Code128
from barcode.writer import ImageWriter

def ajustar_texto_a_caja(p, texto, font_name, font_size_inicial, ancho_max, alto_max):
    """
    Reduce el font_size hasta que el texto quepa en ancho_max y alto_max.
    Si no cabe ni con font_size=6, corta el texto con...
    """
    font_size = font_size_inicial
    min_font = 6

    while font_size >= min_font:
        p.setFont(font_name, font_size)
        lineas = []
        palabras = texto.split(' ')
        linea_actual = ''

        for palabra in palabras:
            test_linea = linea_actual + ' ' + palabra if linea_actual else palabra
            if stringWidth(test_linea, font_name, font_size) <= ancho_max:
                linea_actual = test_linea
            else:
                if linea_actual:
                    lineas.append(linea_actual)
                linea_actual = palabra

        if linea_actual:
            lineas.append(linea_actual)

        altura_total = len(lineas) * (font_size * 1.2) # 1.2 = interlineado

        if altura_total <= alto_max and all(stringWidth(l, font_name, font_size) <= ancho_max for l in lineas):
            return font_size, lineas

        font_size -= 1

    # Si no cupo, corta con...
    p.setFont(font_name, min_font)
    if stringWidth(texto, font_name, min_font) > ancho_max:
        while stringWidth(texto + '...', font_name, min_font) > ancho_max and len(texto) > 0:
            texto = texto[:-1]
        return min_font, [texto + '...' if texto else '']

    return min_font, [texto]

def generar_pdf_plantilla(request, pk):
    plantilla = PlantillaCarnet.objects.get(pk=pk)

    w, h = (85.6*mm, 54*mm) if plantilla.orientacion == 'H' else (54*mm, 85.6*mm)
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=(w, h))

    # Fondo
    if plantilla.imagen_fondo:
        p.drawImage(plantilla.imagen_fondo.path, 0, 0, width=w, height=h)

    datos_empleado = {
        'nombre': 'JHON DOE GARCIA RODRIGUEZ',
        'cargo': 'Developer Full Stack Senior',
        'empresa': plantilla.company.name if plantilla.company else 'The company',
        'identificacion': '12345678',
        'telefono': '999-888-777',
        'num_empleado': 'EMP-001',
        'codigo': '123456789'
    }

    for elem in plantilla.elementos.all():
        x = (elem.x / 10) * mm
        y = h - ((elem.y / 10) * mm) - ((elem.height / 10) * mm)
        ancho = (elem.width / 10) * mm
        alto = (elem.height / 10) * mm

        # Color de fondo
        if elem.background_color and elem.background_color!= '':
            p.setFillColor(HexColor(elem.background_color))
            p.rect(x, y, ancho, alto, fill=1, stroke=0)

        # FUENTE
        font_name = elem.font_family or 'Helvetica'
        if elem.font_weight == 'bold':
            if 'Helvetica' in font_name:
                font_name = 'Helvetica-Bold'
            elif 'Times' in font_name:
                font_name = 'Times-Bold'

        try:
            p.setFont(font_name, elem.font_size)
        except:
            font_name = 'Helvetica'
            p.setFont('Helvetica', elem.font_size)

        # Texto a mostrar
        texto = ""
        if elem.tipo in datos_empleado:
            texto = datos_empleado[elem.tipo]
        elif elem.tipo == 'texto':
            texto = elem.texto_fijo or ""

        if elem.tipo == 'logo' and plantilla.company.logo:
            p.drawImage(plantilla.company.logo.path, x, y, width=ancho, height=alto, preserveAspectRatio=True)

        elif elem.tipo == 'barcode':
            code = Code128(texto or datos_empleado['codigo'], writer=ImageWriter())
            img_buf = io.BytesIO()
            code.write(img_buf)
            img_buf.seek(0)
            p.drawImage(ImageReader(img_buf), x, y, width=ancho, height=alto)

        elif elem.tipo == 'qr':
            qr = qrcode.QRCode(box_size=2, border=1)
            qr.add_data(texto or datos_empleado['codigo'])
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            img_buf = io.BytesIO()
            img.save(img_buf, format='PNG')
            img_buf.seek(0)
            p.drawImage(ImageReader(img_buf), x, y, width=ancho, height=alto)

        elif elem.tipo == 'foto':
            p.setStrokeColor(colors.grey)
            p.setLineWidth(1)
            p.rect(x, y, ancho, alto, stroke=1, fill=0)
            p.setFillColor(HexColor('#999999'))
            p.drawCentredString(x + ancho/2, y + alto/2, "FOTO")

        else: # Textos con auto-ajuste
            p.setFillColor(HexColor(elem.color or "#000000"))

            # Ajusta tamaño y divide en líneas
            font_size_final, lineas = ajustar_texto_a_caja(
                p, texto, font_name, elem.font_size, ancho - 4, alto - 4
            )

            p.setFont(font_name, font_size_final)
            interlineado = font_size_final * 1.2

            # Calcular Y inicial para centrar verticalmente
            altura_total = len(lineas) * interlineado
            y_inicial = y + alto - 2 - (alto - altura_total) / 2

            for i, linea in enumerate(lineas):
                y_linea = y_inicial - (i * interlineado)

                if elem.text_align == 'center':
                    p.drawCentredString(x + ancho/2, y_linea, linea)
                elif elem.text_align == 'right':
                    p.drawRightString(x + ancho - 2, y_linea, linea)
                else:
                    p.drawString(x + 2, y_linea, linea)

    p.showPage()
    p.save()
    buffer.seek(0)
    return FileResponse(buffer, filename=f'carnet_{plantilla.id}.pdf')

def generar_pdf_persona(request, persona_id):
    try:
        persona = CarnetPersona.objects.select_related('plantilla', 'company').get(pk=persona_id)
        plantilla = persona.plantilla
        
        print('Recibido:', persona)
        
        w, h = (85.6*mm, 54*mm) if plantilla.orientacion == 'H' else (54*mm, 85.6*mm)
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=(w, h))
        
        if plantilla.imagen_fondo:
            p.drawImage(plantilla.imagen_fondo.path, 0, 0, width=w, height=h)
        
        # Datos reales del empleado
        datos_empleado = {
            'nombre': persona.person_name.upper(),
            'cargo': persona.person_title,
            'empresa': persona.company.name,
            'identificacion': persona.id_number,
            'telefono': persona.phone,
            'num_empleado': persona.employee_num,
            'codigo': persona.barcode_data,
        }

        for elem in plantilla.elementos.all():
            x = (elem.x / 10) * mm
            y = h - ((elem.y / 10) * mm) - ((elem.height / 10) * mm)
            ancho = (elem.width / 10) * mm
            alto = (elem.height / 10) * mm
            
            # Color de fondo
            if elem.background_color and elem.background_color!= '':
                p.setFillColor(HexColor(elem.background_color))
                p.rect(x, y, ancho, alto, fill=1, stroke=0)
            
            # FUENTE
            font_name = elem.font_family or 'Helvetica'
            if elem.font_weight == 'bold':
                if 'Helvetica' in font_name:
                    font_name = 'Helvetica-Bold'
                elif 'Times' in font_name:
                    font_name = 'Times-Bold'

            try:
                p.setFont(font_name, elem.font_size)
            except:
                font_name = 'Helvetica'
                p.setFont('Helvetica', elem.font_size)
            
             # Texto a mostrar
            texto = ""
            if elem.tipo in datos_empleado:
                texto = datos_empleado[elem.tipo]
            elif elem.tipo == 'texto':
                texto = elem.texto_fijo or ""

            if elem.tipo == 'logo' and persona.company.logo:
                p.drawImage(persona.company.logo.path, x, y, width=ancho, height=alto, preserveAspectRatio=True)
            
            elif elem.tipo == 'foto' and persona.photo:
                p.drawImage(persona.photo.path, x, y, width=ancho, height=alto, preserveAspectRatio=True)
            
            elif elem.tipo == 'barcode':
                code = Code128(persona.employee_num, writer=ImageWriter())
                img_buf = io.BytesIO()
                code.write(img_buf)
                img_buf.seek(0)
                p.drawImage(ImageReader(img_buf), x, y, width=ancho, height=alto)
            
            elif elem.tipo == 'qr':               
                # Ahora solo usa el qr_code guardado en la persona
                if persona.qr_code:
                    p.drawImage(persona.qr_code.path, x, y, width=ancho, height=alto)
                else:
                    # Fallback: genera con card_number si no hay imagen
                    qr = qrcode.QRCode(box_size=2, border=1)
                    qr.add_data(persona.card_number)
                    qr.make(fit=True)
                    img = qr.make_image(fill_color="black", back_color="white")
                    img_buf = io.BytesIO()
                    img.save(img_buf, format='PNG')
                    img_buf.seek(0)
                    p.drawImage(ImageReader(img_buf), x, y, width=ancho, height=alto)
            else:
                # Textos con auto-ajuste
                p.setFillColor(HexColor(elem.color or "#000000"))

                # Ajusta tamaño y divide en líneas
                font_size_final, lineas = ajustar_texto_a_caja(
                    p, texto, font_name, elem.font_size, ancho - 4, alto - 4
                )

                p.setFont(font_name, font_size_final)
                interlineado = font_size_final * 1.2

                # Calcular Y inicial para centrar verticalmente
                altura_total = len(lineas) * interlineado
                y_inicial = y + alto - 2 - (alto - altura_total) / 2

                for i, linea in enumerate(lineas):
                    y_linea = y_inicial - (i * interlineado)

                    if elem.text_align == 'center':
                        p.drawCentredString(x + ancho/2, y_linea, linea)
                    elif elem.text_align == 'right':
                        p.drawRightString(x + ancho - 2, y_linea, linea)
                    else:
                        p.drawString(x + 2, y_linea, linea)
        
        p.showPage()
        p.save()
        buffer.seek(0)
        return FileResponse(buffer, filename=f'carnet_{persona.employee_num}.pdf')
    except Exception as e:
        # Esto te mostrará el error real en el navegador
        import traceback
        error_msg = f"Error al generar PDF:\n{str(e)}\n\n{traceback.format_exc()}"
        return HttpResponse(error_msg, content_type='text/plain', status=500)