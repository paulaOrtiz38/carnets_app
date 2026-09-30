from io import BytesIO
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont
from django.core.files.base import ContentFile
import io
import os
import qrcode
from barcode import Code128
from barcode.writer import ImageWriter
from django.conf import settings

#GENERA LA IMAGEN DEL BARCODE
def generate_barcode_image(barcode_data, barcode_type='code128',image=False):
    """Genera imagen de código de barras"""
    try:
        import barcode
        from barcode.writer import ImageWriter
        
        try:
            barcode_class = barcode.get_barcode_class(barcode_type)
        except:
            barcode_class = barcode.get_barcode_class('code128')  # Fallback

        writer = ImageWriter()
        
        # Configuración optimizada
        writer.set_options({
            'module_width': 0.3,      # Más ancho para mejor legibilidad
            'module_height': 30,      # Más alto
            'font_size': 12,          # Texto más grande
            'text_distance': 2,       # Distancia texto
            'quiet_zone': 5,          # Zona tranquila
            'background': 'white',    # Fondo blanco
            'foreground': 'black',    # Barras negras
            'write_text': True,       # Mostrar texto
            'text': barcode_data,     # Texto a mostrar
        })
        
        barcode_obj = barcode_class(barcode_data, writer=writer)
        buffer = BytesIO()
        barcode_obj.write(buffer)
        buffer.seek(0)
        
        if image == False:
            return buffer
        
        #si se quiere guardar la imagen
        return ContentFile(buffer.read(), name=f'barcode_{barcode_data}.png')
        
    except ImportError:
        print("⚠️  python-barcode no instalado. Usando fallback.")
        return generate_simple_barcode(barcode_data)
    except Exception as e:
        print(f"⚠️  Error generando barcode, usando simple: {e}")
        return generate_simple_barcode(barcode_data)
    
def generate_simple_barcode(data):
    """Genera código de barras simple de emergencia"""
    if not data:
        data = "NO-DATA"
    
    width, height = 300, 80
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Texto
    draw.text((50, 10), f"CÓDIGO: {data}", fill='black', font=ImageFont.load_default())
    
    # Línea simple como barcode
    draw.rectangle([30, 40, width-30, 50], fill='black')
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return ContentFile(buffer.read(), name=f'simple_barcode_{data}.png')

def generar_imagen_carnet(persona):
    """
    Genera una imagen PNG del carnet completo y la guarda en composite_image
    """
    plantilla = persona.plantilla

    # Dimensiones en píxeles: 85.6mm x 54mm a 300 DPI ≈ 1012x638px
    # Para mejor calidad usa 300 DPI. Si pesa mucho, baja a 203 DPI
    DPI = 300
    if plantilla.orientacion == 'H':
        width_px, height_px = 1012, 638 # Horizontal
    else:
        width_px, height_px = 638, 1012 # Vertical

    # Crea canvas base
    if plantilla.imagen_fondo:
        img = Image.open(plantilla.imagen_fondo.path).convert('RGBA')
        img = img.resize((width_px, height_px))
    else:
        img = Image.new('RGBA', (width_px, height_px), 'white')

    draw = ImageDraw.Draw(img)

    # Factor de conversión: tu editor usa 856x540px. PDF usa mm.
    # Aquí usamos píxeles directos. Factor: 1.18 para pasar de 856px a 1012px
    scale_factor = width_px / 856 if plantilla.orientacion == 'H' else height_px / 856

    # Diccionario de datos del empleado
    datos_empleado = {
        'name': persona.person_name.upper(),
        'rol': persona.person_title or '',
        'company': persona.company.name,
        'identification': persona.id_number,
        'phone': persona.phone or '',
        'num_employed': persona.employee_num or '',
        'code': persona.card_number,
    }

    print(f"Esta es la persona**: {datos_empleado}")
    for elem in plantilla.elementos.all():
        # Convierte coords del editor a píxeles de la imagen
        x = int(elem.x * scale_factor)
        y = int(elem.y * scale_factor)
        w = int(elem.width * scale_factor)
        h = int(elem.height * scale_factor)

        # Fondo del elemento
        if elem.background_color and elem.background_color!= '':
            draw.rectangle([x, y, x + w, y + h], fill=elem.background_color)

        # Renderizado por tipo
        if elem.tipo == 'logo' and plantilla.company.logo:
            logo = Image.open(plantilla.company.logo.path).convert('RGBA')
            logo.thumbnail((w, h))
            img.paste(logo, (x, y), logo)

        elif elem.tipo == 'photo':
            if persona and persona.photo:
                foto_path = persona.photo.path
            else:
                foto_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'photo_default.png')


            if os.path.exists(foto_path):
                foto = Image.open(foto_path).convert('RGBA')
                # Redimensionar manteniendo proporción
                foto.thumbnail((w, h), Image.Resampling.LANCZOS)
                img.paste(foto, (x, y), foto)
                              
               
        elif elem.tipo == 'qr':
            print(f"ENTRA A QR**")
            # Genera QR al vuelo, no guarda
            qr = qrcode.QRCode(box_size=4, border=1)
            qr.add_data(persona.card_number)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white").convert('RGBA')
            qr_img.thumbnail((w, h), Image.LANCZOS)
            img.paste(qr_img, (x, y), qr_img)
        elif elem.tipo == 'barcode':          
            # Genera barcode            
            barcode_file = generate_barcode_image(persona.barcode_data, persona.barcode_type or 'code128',False)
            barcode = Image.open(barcode_file).convert('RGBA')
            barcode.thumbnail((w, h))
            img.paste(barcode, (x, y), barcode)

        elif elem.tipo == 'image' and elem.image:
            elem_img = Image.open(elem.image.path).convert('RGBA')
            elem_img.thumbnail((w, h))
            img.paste(elem_img, (x, y), elem_img)

        else: # Textos
             # FUENTE
            font_name = 'arial'

            if elem.font_weight == 'bold':
                font_name = 'arialbd'
                """   if 'helvetica' in font_name:
                    font_name = 'helveticabd'
                elif 'times' in font_name:
                    font_name = 'timesbd'
                elif 'arial' in font_name:
                    font_name = 'arialbd'
                elif 'courier' in font_name:
                    font_name = 'courierbd' """

            print(f"FUENTE**: {font_name}")  
            # Fuente: PIL usa ttf. Por simplicidad usa default
            try:
                font_size = int(elem.font_size) or 12
                font = ImageFont.truetype(f"{font_name}.ttf", font_size)
                print(f"FUENTE desde el diseno: {font_name}")
            except:
                font = ImageFont.load_default()
                print(f"FUENTE por defecto: ")

            texto = datos_empleado.get(elem.tipo, elem.texto_fijo or "")
            if not texto:
                continue

            fill_color = elem.color or "#000000"

            # Alineación básica
            if elem.text_align == 'center':
                bbox = draw.textbbox((0, 0), texto, font=font)
                text_w = bbox[2] - bbox[0]
                text_x = x + (w - text_w) / 2
            elif elem.text_align == 'right':
                bbox = draw.textbbox((0, 0), texto, font=font)
                text_w = bbox[2] - bbox[0]
                text_x = x + w - text_w - 4
            else:
                text_x = x + 4

            text_y = y + (h - font_size) / 2
            draw.text((text_x, text_y), texto, font=font, fill=fill_color)

    # Guarda la imagen en composite_image
    if persona.composite_image:
        try:
            os.remove(persona.composite_image.path)
        except:
            pass

    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    filename = f'carnet_{persona.employee_num}.png'

    persona.composite_image.save(filename, ContentFile(buffer.getvalue()), save=True)

    #return persona.composite_image.url 
   
    return True
    