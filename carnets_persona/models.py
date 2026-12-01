import uuid
from django.db import models
from carnets.models import PlantillaCarnet
from companies.models import Company
from carnets.utils import generate_barcode_image, generar_imagen_carnet
from django.contrib.auth.models import User

class CarnetPersona(models.Model):
    """Tarjeta de identificación individual"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('revoked', 'Revoked'),
        ('lost', 'Lost'),
        ('damaged', 'Damaged'),
    ]
    
    CARD_TYPES = [
        ('employee', 'Employee'),
        ('student', 'Student'),
        ('visitor', 'Visitor'),
        ('contractor', 'Contractor'),
        ('temporary', 'Temporary'),
    ]

    ID_TYPE_CHOICES = [
        ('dni', 'Identification'),
        ('ce', 'Driver License'),
        ('passport', 'Passport'),
        ('ruc', 'RUC'),
        ('other', 'Other'),
    ]
    
    BARCODE_TYPES = [
        ('code39', 'Code 39'),
        ('code39A', 'Code 39 Extended ASCII'),
        ('codabar', 'Codabar'),
        ('interleaved', 'Interleaved 2 of 5'),
        ('code93', 'Code 93'),
        ('code128', 'Code 128'),
        ('GS1128', 'UCC/EAN 128'),
        ('EAN13', 'EAN 13'),
        ('EAN13PLUS2D', 'EAN 13 plus 2 Digits'),
        ('EAN13PLUS5D', 'EAN 13 plus 5 Digits'),
        ('EAN8', 'EAN 8'),
        ('EAN8PLUS2D', 'EAN 8 plus 2 Digits'),
        ('EAN8PLUS5D', 'EAN 8 plus 5 Digits'),
        ('UPCAPLUS5D', 'UPCA Plus 5 Digits'),
        ('ISBN', 'ISBN'),
        ('CODE11', 'Code 11'),
        ('UPCE', 'UPC-E'),
        ('pdf417', 'PDF417'),
        ('DATASTRIP', 'Datastrip'),
        ('qr', 'QR Code'),
    ]
    
    # Identificación
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plantilla = models.ForeignKey(PlantillaCarnet, on_delete=models.CASCADE,verbose_name='Template')
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    # Número único de tarjeta
    card_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        verbose_name="Card number"
    )
    
    # Información personal
    person_name = models.CharField(max_length=200, verbose_name="Name")
    person_last_name = models.CharField(max_length=200, verbose_name="Last name")
    person_title = models.CharField(max_length=100, blank=True, verbose_name="Position/title")
    phone = models.CharField('Phone number', max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True, verbose_name="Department")  # Corregido typo
    employee_num = models.CharField(max_length=50, blank=True, verbose_name="Employee number")  # Corregido typo
    
    # Documentos
    id_number = models.CharField(max_length=100, db_index=True, verbose_name="ID Number")
    id_type = models.CharField(max_length=50, choices=ID_TYPE_CHOICES, default='id', verbose_name="ID Type")
    
    # Fotos y gráficos
    photo = models.ImageField(upload_to='cards_photos/', verbose_name="Photo", null=True, blank=True)
    signature = models.ImageField(upload_to='cards_signatures/', null=True, blank=True, verbose_name="Signature")
    
    # Códigos
    barcode_type = models.CharField(max_length=20, choices=BARCODE_TYPES, default='code128')
    barcode_data = models.CharField(max_length=100, blank=True, verbose_name="Barcode string data")  # blank=True por si se genera auto
    barcode_image = models.ImageField(
        upload_to='cards_barcodes/',
        null=True,
        blank=True,
        verbose_name="Barcode image"
    )
    
    qr_code = models.ImageField(upload_to='cards_qr_codes/', null=True, blank=True, verbose_name="QR Code")
    
    # Fechas
    issue_date = models.DateField(auto_now_add=True, verbose_name="Issue date")
    valid_from = models.DateField(null=True, blank=True, verbose_name="Valid from")  # Corregido typo
    expiration_date = models.DateField(null=True, blank=True, verbose_name="Expiration date")
    
    # Estado
    card_type = models.CharField(max_length=20, choices=CARD_TYPES, default='employee')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    printed = models.BooleanField(default=False, verbose_name="Printed")
    printed_at = models.DateTimeField(null=True, blank=True, verbose_name="Printed at")
    printed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='printed_cards',
        verbose_name="Printed by"
    )
   
    # Archivos generados
    composite_image = models.ImageField(
        upload_to='cards_images/',  # Corregido typo: cards_imgages
        null=True,
        blank=True,
        verbose_name="Composite image"
    )
    pdf_file = models.FileField(
        upload_to='cards_pdfs/',
        null=True,
        blank=True,
        verbose_name="PDF File"
    )
    
    # Auditoría

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created at")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated at")
    last_accessed = models.DateTimeField(null=True, blank=True, verbose_name="Last accessed")


    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_cards')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='owner_card')
    
    # Metadata adicional
    metadata = models.JSONField(default=dict, blank=True, verbose_name="Metadata")

    def __str__(self):
        return f"{self.person_name} {self.person_last_name} - {self.company.name}"

    @property
    def full_name(self):
        return f"{self.person_name} {self.person_last_name}"

    def save(self, *args, **kwargs):
        if not self.barcode_data:
            self.barcode_data = self.employee_num or str(self.id)[:12]
  
        #arregalr el generar el qr

        # Genera barcode si no existe
        """ if not self.barcode_image:
            self.generar_barcode(self) """
           
        super().save(*args, **kwargs)

        # Genera la imagen compuesta después de guardar
        # Import aquí para evitar import circular
        from carnets.views import generar_imagen_carnet
        
        if not self.composite_image:
            generar_imagen_carnet(self)

    def generar_barcode(p):
        generate_barcode_image(p.barcode_data, p.barcode_type or 'code128',False)

   
    
    class Meta:
        verbose_name = "Card Person"
        verbose_name_plural = "Cards Person"
        ordering = ['person_last_name', 'person_name']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['expiration_date']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['company', 'employee_num'],
                condition=models.Q(employee_num__gt=''),
                name='unique_employee_num_per_company'
            )
        ]