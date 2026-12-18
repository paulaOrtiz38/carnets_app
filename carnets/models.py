from django.db import models
from companies.models import Company
from django.contrib.auth.models import User

class PlantillaCarnet(models.Model):
    ORIENTACION_CHOICES = [
        ('H', 'Landscape'),
        ('V', 'Portrait'),
    ]
    
    #company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='plantillas')
    company = models.ForeignKey(
            Company,
            on_delete=models.CASCADE,
            null=True,  # Esto es clave
            blank=True,
            related_name='plantillas',
            verbose_name='Company'
        )
    nombre = models.CharField('Template name',max_length=100)
    # DUEÑO - quien lo creó
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='plantillas', null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='plantillas_creadas')
    created_at = models.DateTimeField(auto_now_add=True)
    #empresa = models.ForeignKey('Empresa', on_delete=models.CASCADE)
    empresa = models.CharField('Company name',max_length=100, default='My company')
    imagen_fondo = models.ImageField('Background Image',upload_to='templates/', null=True, blank=True)
    orientacion = models.CharField('Orientation',max_length=1, choices=ORIENTACION_CHOICES, default='H')
    ancho_mm = models.FloatField('Width',default=85.6)  # CR80
    alto_mm = models.FloatField('Height',default=54.0)

    def __str__(self):
        return f"{self.company.name} - {self.nombre}"

    def __str__(self):
        return self.nombre

    def get_dimensiones_px(self, escala=10):
        """Escala 10 = 1mm = 10px para pantalla"""
        if self.orientacion == 'H':
            return {'w': self.ancho_mm * escala, 'h': self.alto_mm * escala}
        else:
            return {'w': self.alto_mm * escala, 'h': self.ancho_mm * escala}

    def __str__(self):
        return f"{self.nombre} - {self.company}"

class ElementoPlantilla(models.Model):
    TIPO_CHOICES = [
        ('name', 'Name'),
        ('role', 'Role'),
        ('company', 'Company'),
        ('code', 'Code'),
        ('qr', 'QR'),
        ('photo', 'Photo'),
        ('logo', 'Logo'),           
        ('barcode', 'Codebar'),   
        ('identification', 'Identification'),      
        ('phone', 'Phone'),           
        ('num_employed', 'Employed'),    
        ('signature', 'Signature'),      
        ('text_field', 'Field Text'),         
        ('full_name', 'Full Name'),         
        ('shape', 'Shape'), # Nuevo
    ]
    #nuevo start
    FIGURA_CHOICES = [
        ('circulo', 'Circle'),
        ('cuadrado', 'Square'),
        ('triangulo', 'Triangule'),
        ('estrella', 'Star'),
        ('rectangulo', 'Rectangule'),
    ]

    CARA_CHOICES = [
        ('front', 'Front'),
        ('back', 'Back'),
    ]

    figura_tipo = models.CharField(max_length=20, choices=FIGURA_CHOICES, null=True, blank=True) 
    fill_color = models.CharField(max_length=20, default='#000000') 

    cara = models.CharField(max_length=10, choices=CARA_CHOICES, default='front')

    opacity = models.FloatField(default=1.0) # 0.0 a 1.0 - Nuevo
    border_color = models.CharField(max_length=20, default='#000000', null=True, blank=True)
    border_width = models.IntegerField(default=0)
    #nuevo fin

    plantilla = models.ForeignKey(PlantillaCarnet, on_delete=models.CASCADE, related_name='elementos',verbose_name='Template')
    tipo = models.CharField('Type',max_length=20, choices=TIPO_CHOICES)
    texto_fijo = models.CharField('Fixed text',max_length=200, blank=True, null=True)

    # Posición y tamaño
    x = models.FloatField(default=20)
    y = models.FloatField(default=20)
    width = models.FloatField(default=150)
    height = models.FloatField(default=40)

    #estilos nuevos
    font_size = models.IntegerField(default=16)
    font_family = models.CharField('Font', max_length=50, default='Helvetica',
                                   choices=[
                                       ('Helvetica', 'Helvetica'),
                                       ('Helvetica-Bold', 'Helvetica Bold'),
                                       ('Times-Roman', 'Times'),
                                       ('Courier', 'Courier'),
                                       ('Arial', 'Arial'),  # Necesita registrar TTF
                                       ('Calibri', 'Calibri'),  # Necesita registrar TTF
                                   ])
    color = models.CharField(max_length=7, default="#000000")
    background_color = models.CharField('Background color', max_length=7, default='', blank=True, help_text='Hex o empty')
    font_weight = models.CharField('Font weigth', max_length=10, default='normal', 
                                   choices=[('normal','Normal'), ('bold','Bold')])
    text_align = models.CharField('Align', max_length=10, default='left',
                                  choices=[('left','Left'), ('center','Center'), ('right','Rigth')])
                                  
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.plantilla}"
