from django.contrib import admin
from django.utils.html import format_html
from.models import CarnetPersona

@admin.register(CarnetPersona)
class CarnetPersonaAdmin(admin.ModelAdmin):
    # Configuración de listado
    list_display = ['card_number', 'person_name', 'foto_preview','company','plantilla','status', 'get_issue_date', 'has_barcode','btn_pdf']
    list_filter = ['company', 'status', 'card_type', 'printed']
    search_fields = ['card_number', 'person_name', 'id_number', 'employee_num']
    list_per_page = 50
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Información Principal', {
            'fields': (
                'company', 
                'plantilla', 
                'card_number', 
                'card_type', 
                'status'
            )
        }),
        ('Datos Personales', {
            'fields': (
                'person_name', 
                'person_last_name',
                'person_title', 
                'department', 
                'employee_num'
            )
        }),
        ('Identificación', {
            'fields': (
                'id_number', 
                'id_type', 
                'photo', 
                'signature'
            )
        }),
        ('Barcode data', {
            'fields': (
                'barcode_type', 
                'barcode_data',
                'barcode_preview'  # Solo lectura
            ),
            'description': 'El código de barras se generará automáticamente'
        }),        
        ('Fechas', {
            'fields': (
                'valid_from',     # Editable
                'expiration_date' # Editable
                # ¡issue_date NO está aquí!
            )
        }),
        ('Impresión', {
            'fields': (
                'printed', 
                'printed_at', 
                'printed_by'
            ),
            'classes': ('collapse',)
        }),
        ('Vista Previa', {
            'fields': ('card_preview',),
            'classes': ('collapse',)
        }),
        ('Información del Sistema', {
            'fields': (
                'issue_date_display',
                'created_at_display',
                'updated_at_display',
                'printed_count_display',
                'metadata'
            ),
            'classes': ('collapse',),
            'description': 'Información de solo lectura generada por el sistema'
        }),
    )

    # Campos de solo lectura (después de creados)
    readonly_fields = [
        'card_preview', 'barcode_preview', 'qrcode_preview', 'issue_date_display',
        'created_at_display', 'updated_at_display', 'printed_count_display'
    ]

    # Relaciones con widget de búsqueda
    raw_id_fields = ['company','printed_by']
   
    # Métodos personalizados para display (solo lectura)
    def get_issue_date(self, obj):
        return obj.issue_date.strftime('%Y-%m-%d') if obj.issue_date else ''
    
    get_issue_date.short_description = 'Emisión'
    get_issue_date.admin_order_field = 'issue_date'
    
    def issue_date_display(self, obj):
        if obj.issue_date:
            return obj.issue_date.strftime('%Y-%m-%d')
        return 'No asignada'
    issue_date_display.short_description = 'Fecha de emisión'
    
    def created_at_display(self, obj):
        if obj.created_at:
            return obj.created_at.strftime('%Y-%m-%d %H:%M:%S')
        return ''
    created_at_display.short_description = 'Creado el'
    
    def updated_at_display(self, obj):
        if obj.updated_at:
            return obj.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        return ''
    updated_at_display.short_description = 'Actualizado el'
    
    def printed_count_display(self, obj):
        return obj.printed_count
    printed_count_display.short_description = 'Veces impresa'
    
    def has_barcode(self, obj):
        return "✅" if obj.barcode_image else "❌"
    has_barcode.short_description = "Barcode"

    def barcode_preview(self, obj):
        if obj.barcode_image:
            return format_html(
                '<img src="{}" width="200" style="border: 1px solid #ccc;" />',
                obj.barcode_image.url
            )
        return "El código de barras se generará al guardar"
    barcode_preview.short_description = "Vista previa código de barras"

    def qrcode_preview(self, obj):
        """  if obj.barcode_image:
            return format_html(
                '<img src="{}" width="200" style="border: 1px solid #ccc;" />',
                obj.barcode_image.url
            ) 
        """
        return "El código de barras se generará al guardar"
    qrcode_preview.short_description = "Vista previa código de barras"


    def card_preview(self, obj):
        """
        if obj.composite_image:
            return format_html(
                '''
                <div style="text-align: center;">
                    <img src="{}" width="300" style="border: 2px solid #ccc; border-radius: 5px;" />
                    <br/>
                    <small>{} × {} mm • {} DPI</small>
                </div>
                ''',
                obj.composite_image.url,
                obj.plantilla.alto_mm if obj.plantilla else 85.6,
                obj.plantilla.ancho_mm if obj.plantilla else 53.98,
                obj.plantilla.dpi if obj.plantilla else 300
            )
        """
        return "La vista previa se generará al guardar"
    card_preview.short_description = "Vista previa de la tarjeta*"
    ##########################################

    def foto_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 4px;" />', obj.photo.url)
        return "Sin foto"
    foto_preview.short_description = 'Foto'

    def foto_preview_large(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="200" style="border-radius: 8px;" />', obj.photo.url)
        return "Sin foto"
    foto_preview_large.short_description = 'Vista previa'

    def btn_pdf(self, obj):
        return format_html(
            '<a class="button" href="/persona/{}/pdf/" target="_blank" style="background:#d63384;color:white;padding:5px 10px;border-radius:4px;text-decoration:none;">PDF</a>',
            obj.id
        )
    btn_pdf.short_description = 'Carnet'
