from django.contrib.auth.decorators import login_required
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
from .forms import PlantillaForm

from django.shortcuts import get_object_or_404
from django.http import HttpResponse

from django.db.models import Q

from django.contrib.auth.decorators import login_required

def es_admin(user):
    return user.is_superuser or (hasattr(user, 'profile') and user.profile.rol == 'admin')

@login_required
def home_redirect(request):
    # Admin -> admin de Django
    if request.user.is_superuser:
        return redirect('/admin/')
    # Editor -> sus plantillas
    return redirect('lista_templates')



@login_required
def lista_templates(request):
    # ADMIN: ve TODO
    # EDITOR: solo ve lo que creó
    if es_admin(request.user):
        return redirect('/admin/carnets/plantillacarnet/')

    profile = getattr(request.user, 'profile', None)
    rol = getattr(profile, 'rol', None) if profile else None
    company = getattr(profile, 'company', None) if profile else None
    
    if rol == 'editor' and company:
        plantillas = PlantillaCarnet.objects.filter(company=company)
    elif rol == 'editor' and not company:
        plantillas = PlantillaCarnet.objects.none()  # Sin compañía = no ve nada
    else:
        plantillas = PlantillaCarnet.objects.filter(created_by=request.user)


    plantillas = PlantillaCarnet.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, 'carnets/lista.html', {'plantillas': plantillas,'plantilla': None,})


@login_required
def crear_template(request):

    if es_admin(request.user):
        return redirect('/admin/carnets/plantillacarnet/add/')

    # Si es editor sin compañía, no lo dejes ni entrar al form
    profile = getattr(request.user, 'profile', None)
    rol = getattr(profile, 'rol', None) if profile else None
    company = getattr(profile, 'company', None) if profile else None

    if rol == 'editor' and not company and not request.user.is_superuser:
        return render(request, 'carnets/sin_compania.html', {
            'mensaje': 'You do not have an assigned company. Ask the administrator to assign a company to you so that you can create templates.'
        })
    
    if request.method == 'POST':
        form = PlantillaForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            plantilla = form.save(commit=False)

            if rol == 'editor' and company:
                plantilla.company = company
                plantilla.created_by = request.user
                plantilla.owner = request.user
            plantilla.save()
            return redirect('lista_templates')
    else:
        form = PlantillaForm(request.POST or None, request.FILES or None, user=request.user)
        
    return render(request, 'carnets/crear.html', {'form': form})
#fin add

@login_required
def editar_template(request, pk):
    if es_admin(request.user):
        plantilla = get_object_or_404(PlantillaCarnet, pk=pk)
    else:
        plantilla = get_object_or_404(PlantillaCarnet, pk=pk, owner=request.user)

    cara_actual = request.GET.get('cara', 'front')
    canvas_w = 856 if plantilla.orientacion == 'H' else 540
    canvas_h = 540 if plantilla.orientacion == 'H' else 856
    return render(request, 'carnets/editor_plantilla.html', {'plantilla': plantilla, 'canvas_w': canvas_w, 'canvas_h': canvas_h, 'cara_actual': cara_actual,})

def edit_data_template(request, pk):
    #print(f"EDIT DATA TEMPLATE")
    plantilla = get_object_or_404(PlantillaCarnet, pk=pk)

    if request.method == 'POST':
        # En POST también lleva instance, si no te crea una nueva en vez de editar
        form = PlantillaForm(request.POST, request.FILES, instance=plantilla)
        if form.is_valid():
            form.save()
            return redirect('editor_canvas', pk=plantilla.id)
            # O a tu lista: return redirect('lista_plantillas')
    else:
        # En GET es donde carga la info actual
        form = PlantillaForm(instance=plantilla)

    return render(request, 'carnets/editar.html', {
        'form': form,
        'plantilla': plantilla,  # <-- ESTO ES CLAVE, tu HTML usa {{ plantilla.nombre }}
    })

@require_POST
def cambiar_orientacion(request, pk):
    plantilla = get_object_or_404(PlantillaCarnet, pk=pk)
    plantilla.orientacion = request.POST.get('orientacion', 'H')
    plantilla.save()
    return redirect('editor_canvas', pk=pk)

@require_POST
def save_elemento(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Solo POST'}, status=405)
    
    data = json.loads(request.body)
    texto = data['texto_fijo'] or data['tipo']
    cara = data.get('cara', 'front') #new
    plantilla = PlantillaCarnet.objects.get(id=data['plantilla_id'])

    elemento_id = data.get('id')
    
    if elemento_id:
        try:
            elem = ElementoPlantilla.objects.get(id=elemento_id, plantilla=plantilla)
        except ElementoPlantilla.DoesNotExist:
            # Si el id no existe, lo crea pero con ese id no, crea nuevo
            elem = ElementoPlantilla(plantilla=plantilla)
    else:
        # No tiene id -> es nuevo, crea uno
        elem = ElementoPlantilla(plantilla=plantilla)

    elem.tipo = data['tipo']
    elem.figura_tipo = data.get('figura_tipo') or 'null'
    elem.texto_fijo = texto
    elem.x = float(data['x'])
    elem.y = float(data['y'])
    elem.width = float(data['width'])
    elem.height = float(data['height'])
    elem.fill_color = data.get('fill_color') or ''
    elem.background_color = data.get('background_color') or ''
    elem.border_color = data.get('border_color') or '#000000'
    elem.border_width = data.get('border_width') or 0
    elem.opacity = data.get('opacity') or 1
    elem.cara = cara
    elem.save()

    return JsonResponse({'status': 'ok', 'id': elem.id,  'tipo': elem.tipo,
            'get_tipo_display': elem.get_tipo_display()})

#no se esta usando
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
                'color': elem_data.get('color', "#222121"),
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
              'background_color','font_weight','text_align','texto_fijo','fill_color','border_color','border_width','opacity']
    
    for campo in campos:
        if campo in data:
            setattr(elem, campo, data[campo])

    elem.save()
    return JsonResponse({'status': 'ok'})

@require_POST
def eliminar_elemento(request):
    data = json.loads(request.body)
    #PlantillaCarnet.objects.filter(id=data['id']).delete()
    ElementoPlantilla.objects.filter(id=data['id']).delete()
    print(f" ELIMINAR ELEMENTO {data['id']}")
    return JsonResponse({'status': 'ok'})


@require_POST
def eliminar_template(request):
    data = json.loads(request.body)
    PlantillaCarnet.objects.filter(id=data['id']).delete()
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
import os
from django.conf import settings
from carnets.utils import generate_barcode_image, generar_imagen_carnet

def ajustar_texto_a_cajaOriginal(p, texto, font_name, font_size_inicial, ancho_max, alto_max):
    """
    Respeta el font_size asignado en el editor.
    El ALTO es solo el marco - si no cabe, corta las líneas que no caben.
    """
    if not texto:
        return font_size_inicial, []

    font_size = font_size_inicial
    p.setFont(font_name, font_size)

    # 1. Partir en líneas solo por ANCHO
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
            # Si una sola palabra es más ancha que la caja, la corta
            while stringWidth(palabra, font_name, font_size) > ancho_max and len(palabra) > 1:
                # Corta letra por letra hasta que quepa
                corte = ''
                for ch in palabra:
                    if stringWidth(corte + ch, font_name, font_size) <= ancho_max:
                        corte += ch
                    else:
                        break
                lineas.append(corte)
                palabra = palabra[len(corte):]
            linea_actual = palabra

    if linea_actual:
        lineas.append(linea_actual)

    # 2. Si no cabe en ALTO, corta las líneas de abajo, NO baja el font_size
    interlineado = font_size * 1.2
    max_lineas = int(alto_max // interlineado) if interlineado > 0 else 1
    if max_lineas < 1:
        max_lineas = 1

    if len(lineas) > max_lineas:
        lineas = lineas[:max_lineas]
        # Le pone ... a la última línea si la cortó
        if lineas:
            ultima = lineas[-1]
            while stringWidth(ultima + '...', font_name, font_size) > ancho_max and len(ultima) > 0:
                ultima = ultima[:-1]
            lineas[-1] = ultima + '...'

    return font_size, lineas

def ajustar_texto_a_caja(p, texto, font_name, font_size_inicial, ancho_max, alto_max):
    """
    Reduce la letra hasta que el texto quepa en la caja.
    No corta el texto, lo achica.
    Ejemplo: font_size 20, nombre muy largo -> baja a 16, 14, 12 hasta que quepa.
    """
    if not texto:
        return font_size_inicial, []

    font_size = font_size_inicial
    min_font = 6  # lo más chico que puede bajar

    while font_size >= min_font:
        p.setFont(font_name, font_size)

        # Parte en líneas por ancho con este font_size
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

        # ¿Cabe en alto y en ancho?
        altura_total = len(lineas) * (font_size * 1.2)
        cabe_ancho = all(stringWidth(l, font_name, font_size) <= ancho_max for l in lineas)

        if altura_total <= alto_max and cabe_ancho:
            return font_size, lineas

        # No cupo, baja 1 punto y vuelve a intentar
        font_size -= 1

    # Si ni con 6 cupo, regresa con 6 partido en líneas, sin cortar
    p.setFont(font_name, min_font)
    lineas = []
    palabras = texto.split(' ')
    linea_actual = ''
    for palabra in palabras:
        test_linea = linea_actual + ' ' + palabra if linea_actual else palabra
        if stringWidth(test_linea, font_name, min_font) <= ancho_max:
            linea_actual = test_linea
        else:
            if linea_actual:
                lineas.append(linea_actual)
            linea_actual = palabra
    if linea_actual:
        lineas.append(linea_actual)

    return min_font, lineas

def _dibujar_elementos_pdf(p, plantilla, datos_empleado, h, persona=None):
    """Función auxiliar para dibujar elementos. w=ancho, h=alto del carnet"""

    # Orden de dibujo: 0 = fondo, 1 = en medio, 2 = frente
    def orden_dibujo(elem):
        if elem.tipo == 'shape':
            return 0  # triangulo, rectangulo, circulo, estrella -> FONDO
        if elem.tipo in ['fondo', 'background', 'imagen']:
            return 1  # imagen de fondo -> después de shapes
        if elem.tipo in ['logo', 'photo', 'signature', 'qr', 'barcode']:
            return 2  # logo, foto, firma, qr -> FRENTE
        return 3  # texto, text_field, nombre, etc -> AL FRENTE DE TODO
    plantilla = sorted(list(plantilla), key=orden_dibujo)

    for elem in plantilla:
        x = (elem.x / 10) * mm
        y = h - ((elem.y / 10) * mm) - ((elem.height / 10) * mm)
        ancho = (elem.width / 10) * mm
        alto = (elem.height / 10) * mm

        # Si es imagen / logo / foto / firma / qr / barcode / shape / fondo
        # NO dibuja texto después
        es_solo_dibujo = elem.tipo in ['logo', 'photo', 'signature', 'qr', 'barcode', 'shape', 'imagen', 'fondo', 'background']

        # Color de fondo - SOLO si es texto, no si es shape (shape ya tiene su fill)
        if elem.background_color and elem.background_color != '' and elem.tipo != 'shape':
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

        elif elem.tipo == 'text_field':
            texto = elem.texto_fijo or "-"

        elif elem.tipo == 'imagen' and elem.imagen:
            p.drawImage(elem.imagen.path, x, y, width=ancho, height=alto, preserveAspectRatio=True)

        if elem.tipo == 'logo':
            logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'logo_default.png')
            if persona and persona.company.logo:
                logo_path = persona.company.logo.path
            if os.path.exists(logo_path):
                p.drawImage(logo_path, x, y, width=ancho, height=alto, preserveAspectRatio=True)

        elif elem.tipo == 'photo':
            if persona and persona.photo:
                photo_path = persona.photo.path
            else:
                photo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'photo_default.png')
            if os.path.exists(photo_path):
                p.drawImage(photo_path, x, y, width=ancho, height=alto,  mask='auto')
            else:
                p.setStrokeColor(colors.grey)
                p.setLineWidth(1)
                p.rect(x, y, ancho, alto, stroke=1, fill=0)
                p.setFillColor(HexColor('#999999'))
                p.setFont('Helvetica', 8)
                p.drawCentredString(x + ancho/2, y + alto/2, "NO PHOTO")

        elif elem.tipo == 'signature':
            if persona and persona.signature:
                signature_path = persona.signature.path
            else:
                signature_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'signature_default.png')
            if os.path.exists(signature_path):
                p.drawImage(signature_path, x, y, width=ancho, height=alto, preserveAspectRatio=True, mask='auto')
            else:
                p.setStrokeColor(colors.grey)
                p.setLineWidth(1)
                p.rect(x, y, ancho, alto, stroke=1, fill=0)
                p.setFillColor(HexColor('#999999'))
                p.setFont('Helvetica', 8)
                p.drawCentredString(x + ancho/2, y + alto/2, "NO SIGNATURE")

        elif elem.tipo == 'barcode' and persona:
            if persona.barcode_data:
                barcode_file = generate_barcode_image(persona.barcode_data, persona.barcode_type or 'code128', False)
                p.drawImage(ImageReader(barcode_file), x, y, width=ancho, height=alto)
        elif elem.tipo == 'barcode' and not persona:
            barcode_file = generate_barcode_image(datos_empleado['code'], 'code128')
            p.drawImage(ImageReader(barcode_file), x, y, width=ancho, height=alto)
        elif elem.tipo == 'qr' and persona:
            if persona.qr_code:
                p.drawImage(persona.qr_code.path, x, y, width=ancho, height=alto)
            else:
                qr = qrcode.QRCode(box_size=2, border=1)
                qr.add_data(persona.card_number)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")
                img_buf = io.BytesIO()
                img.save(img_buf, format='PNG')
                img_buf.seek(0)
                p.drawImage(ImageReader(img_buf), x, y, width=ancho, height=alto)
        elif elem.tipo == 'qr' and not persona:
            qr = qrcode.QRCode(box_size=2, border=1)
            qr.add_data(texto or datos_empleado['code'])
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            img_buf = io.BytesIO()
            img.save(img_buf, format='PNG')
            img_buf.seek(0)
            p.drawImage(ImageReader(img_buf), x, y, width=ancho, height=alto)

        elif elem.tipo == 'shape':
            fill = elem.fill_color or '#ff0000'
            opacity = elem.opacity if elem.opacity is not None else 1.0
            border_color = elem.border_color or '#000000'
            border_width = elem.border_width or 0

            p.saveState()
            p.setFillAlpha(opacity)
            p.setStrokeAlpha(opacity)
            p.setFillColor(HexColor(fill))
            p.setStrokeColor(HexColor(border_color))
            p.setLineWidth(border_width)

            if elem.figura_tipo == 'circulo':
                p.ellipse(x, y, x+ancho, y+alto, stroke=1 if border_width > 0 else 0, fill=1)
            elif elem.figura_tipo in ['cuadrado', 'rectangulo']:
                p.rect(x, y, ancho, alto, stroke=1 if border_width > 0 else 0, fill=1)
            elif elem.figura_tipo == 'triangulo':
                path = p.beginPath()
                path.moveTo(x + ancho/2, y + alto)
                path.lineTo(x, y)
                path.lineTo(x + ancho, y)
                path.close()
                p.drawPath(path, stroke=1 if border_width > 0 else 0, fill=1)
            elif elem.figura_tipo == 'estrella':
                import math
                path = p.beginPath()
                cx, cy = x + ancho/2, y + alto/2
                r_outer = min(ancho, alto)/2
                r_inner = r_outer * 0.4
                for i in range(10):
                    angle = math.radians(90 + i * 36)
                    r = r_outer if i % 2 == 0 else r_inner
                    px = cx + r * math.cos(angle)
                    py = cy + r * math.sin(angle)
                    if i == 0:
                        path.moveTo(px, py)
                    else:
                        path.lineTo(px, py)
                path.close()
                p.drawPath(path, stroke=1 if border_width > 0 else 0, fill=1)
            p.restoreState()

        # Si es imagen/shape, NO dibujesse dibuja el texto
            continue

        # Solo para textos 
        p.setFillColor(HexColor(elem.color or "#000000"))

        # Ajusta solo por ANCHO, respeta tu font_size
        font_size_final, lineas = ajustar_texto_a_caja(
            p, texto, font_name, elem.font_size, ancho - 4, alto - 4
        )

        p.setFont(font_name, font_size_final)
        interlineado = font_size_final * 1.2

        # Centrado vertical dentro del marco (height = marco)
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

def generar_pdf_plantilla(request, pk):
    plantilla = PlantillaCarnet.objects.get(pk=pk)
    cara_filtro = request.GET.get('cara', None)
    
    #persona = CarnetPersona.objects.select_related('plantilla', 'company').get(pk='5e3a9bcc-ae01-44d6-b72f-2f7118199c8e')
    # Horizontal: 85.6mm ancho x 54mm alto
    # Vertical: 54mm ancho x 85.6mm alto
    if plantilla.orientacion == 'H':
        w, h = (85.6*mm, 54*mm)
    else:
        w, h = (54*mm, 85.6*mm)
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=(w, h))

    # Fondo
    if plantilla.imagen_fondo:
        p.drawImage(plantilla.imagen_fondo.path, 0, 0, width=w, height=h)

    datos_empleado = {
        'full_name': 'JHON DOE GARCIA RODRIGUEZ',
        #'last_name':'DIAZ',
        'role': 'Developer Full Stack Senior',
        'company': plantilla.company.name if plantilla.company else 'The company name',
        'identification': '12345678',
        'phone': '999-888-777',
        'num_employed': 'EMP-001',
        'code': '123456789'
    }

    # FILTER
    if cara_filtro == 'front':
        elementos = plantilla.elementos.filter(cara__in=['front', '', None])
    else:
        elementos = plantilla.elementos.filter(cara='back')

    if cara_filtro == 'back' and not elementos.exists():
         return
    
    _dibujar_elementos_pdf(p, elementos, datos_empleado,  h, persona=None)

    p.showPage()
    p.save()
    buffer.seek(0)
        
    return FileResponse(buffer, filename=f'carnet_{plantilla.id}.pdf')

def generar_pdf_persona(request, pk):
    from django.core.files.base import ContentFile
    try:
        cara_filtro = request.GET.get('cara', None)

        #print(f"datos request ,{cara_filtro} ")

        if request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.rol == 'admin'):
            persona = get_object_or_404(CarnetPersona, pk=pk)
        else:
            persona = get_object_or_404(CarnetPersona, pk=pk, created_by=request.user)
        
        plantilla = persona.plantilla

        # Horizontal: 85.6mm ancho x 54mm alto
        # Vertical: 54mm ancho x 85.6mm alto
        if plantilla.orientacion == 'H':
            w, h = (85.6*mm, 54*mm)
        else:
            w, h = (54*mm, 85.6*mm)
        
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=(w, h))
        
        if plantilla.imagen_fondo:
            p.drawImage(plantilla.imagen_fondo.path, 0, 0, width=w, height=h)
        
        # Datos reales del empleado
        datos_empleado = {
            'full_name': persona.full_name.upper(),
            #'last_name': persona.person_last_name.upper(),
            'role': persona.person_title,
            'company': persona.company.name,
            'identification': persona.id_number,
            'phone': persona.phone,
            'num_employed': persona.employee_num,
            'code': persona.barcode_data,
        }

        if cara_filtro == 'front':
            elementos = plantilla.elementos.filter(
                Q(cara='front') | Q(cara='frente') | Q(cara='F') | Q(cara='') | Q(cara__isnull=True)
            )
        else:
            elementos = plantilla.elementos.filter(
                Q(cara='back') | Q(cara='reverso') | Q(cara='R') | Q(cara='trasero')
            )

        if not elementos.exists():
            print(f"⚠️ Plantilla {plantilla.nombre} no tiene elementos en {cara_filtro}")
    
        _dibujar_elementos_pdf(p, elementos, datos_empleado,  h, persona=persona)

        p.showPage()
        p.save()
        buffer.seek(0)

        return FileResponse(buffer, filename=f'carnet_{persona.id_number}.pdf') 
    except Exception as e:
        # Esto te mostrará el error real en el navegador
        import traceback
        error_msg = f"Error al generar PDF:\n{str(e)}\n\n{traceback.format_exc()}"
        return HttpResponse(error_msg, content_type='text/plain', status=500)

def test_carnet(request):
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm

    buffer = io.BytesIO()
    w, h = 85.6*mm, 54*mm
    p = canvas.Canvas(buffer, pagesize=(w, h))

    # Dibuja un borde para ver si se corta
    p.setStrokeColorRGB(1, 0, 0) # Rojo
    p.setLineWidth(1)
    p.rect(0, 0, w, h) # Rectángulo exacto del carnet

    p.setFillColorRGB(0, 0, 1) # Azul
    p.setFont("Helvetica", 12)
    p.drawString(5*mm, h-10*mm, "PRUEBA HORIZONTAL")
    p.drawString(5*mm, 5*mm, "ESQUINA INFERIOR")

    p.showPage()
    p.save()
    buffer.seek(0)
    return FileResponse(buffer, filename='test.pdf')