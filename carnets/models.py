from django.db import models
from companies.models import Company

class PlantillaCarnet(models.Model):
    ORIENTACION_CHOICES = [
        ('H', 'Horizontal'),
        ('V', 'Vertical'),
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
    #empresa = models.ForeignKey('Empresa', on_delete=models.CASCADE)
    empresa = models.CharField('Company name',max_length=100, default='My company')
    imagen_fondo = models.ImageField('Background Image',upload_to='templates/', null=True, blank=True)
    orientacion = models.CharField('Orientation',max_length=1, choices=ORIENTACION_CHOICES, default='H')
    ancho_mm = models.FloatField('Width',default=85.6)  # CR80
    alto_mm = models.FloatField('Height',default=54.0)

    def __str__(self):
        return f"{self.company.name} - {self.nombre}"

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
        ('logo', 'Logo'),           # Nuevo
        ('barcode', 'Codebar'),    # Nuevo
        ('identification', 'Identification'),       # Nuevo
        ('phone', 'Phone'),           # Nuevo
        ('num_employed', 'Employed'),    # Nuevo
        ('signature', 'Signature'),      # Nuevo
        ('text_field', 'Field Text'),         # Nuevo
    ]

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
