from django.contrib import admin
from django.utils.html import format_html
from.models import CarnetPersona
from django.urls import reverse

@admin.register(CarnetPersona)
class CarnetPersonaAdmin(admin.ModelAdmin):
    # Configuración de listado
    list_display = ['card_number','phone' ,'person_name', 'foto_preview','company','plantilla','status', 'get_issue_date', 'btn_pdf','btn_pdf_back']
    list_filter = ['company', 'status', 'card_type']
    search_fields = ['card_number', 'person_name','person_last_name', 'id_number', 'employee_num']
    list_per_page = 50
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Main Information', {
            'fields': (
                'company', 
                'plantilla', 
                'card_number', 
                'card_type', 
                'status'
            )
        }),
        ('Personal Information', {
            'fields': (
                'person_name', 
                'person_last_name',
                'phone',                 
                'department', 
                'person_title',
                'photo', 
                'signature'
            )
        }),
        ('Identification', {
            'fields': (
                'id_number', 
                'id_type', 
                'employee_num',
                
            )
        }),
        ('Barcode data', {
            'fields': (
                'barcode_type', 
                'barcode_data',
            ),
            'description': 'El código de barras se generará automáticamente'
        }),        
        ('Dates', {
            'fields': (
                'valid_from',     # Editable
                'expiration_date' # Editable
                # ¡issue_date NO está aquí!
            )
        }),
        ('Preview', {
            'fields': ('card_preview',),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': (
                'issue_date_display',
                'created_at_display',
                'updated_at_display',
                'printed_count_display',
                'metadata'
            ),
            'classes': ('collapse',),
            'description': 'System readOnly Information'
        }),
    )

    # Campos de solo lectura (después de creados)
    readonly_fields = [
        'card_preview','qrcode_preview', 'issue_date_display',
        'created_at_display', 'updated_at_display', 'printed_count_display'
    ]

    # Relaciones con widget de búsqueda
    raw_id_fields = ['company','printed_by']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(created_by=request.user)

    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
            obj.owner = request.user
        super().save_model(request, obj, form, change)
   
    # Métodos personalizados para display (solo lectura)
    def get_issue_date(self, obj):
        return obj.issue_date.strftime('%Y-%m-%d') if obj.issue_date else ''
    
    get_issue_date.short_description = 'Issue date'
    get_issue_date.admin_order_field = 'issue_date'
    
    def issue_date_display(self, obj):
        if obj.issue_date:
            return obj.issue_date.strftime('%Y-%m-%d')
        return 'No asigneded'
    issue_date_display.short_description = 'Issue date'
    
    def created_at_display(self, obj):
        if obj.created_at:
            return obj.created_at.strftime('%Y-%m-%d %H:%M:%S')
        return ''
    created_at_display.short_description = 'Created at'
    
    def updated_at_display(self, obj):
        if obj.updated_at:
            return obj.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        return ''
    updated_at_display.short_description = 'Updated atl'
    
    def printed_count_display(self, obj):
        return obj.printed_count
    printed_count_display.short_description = 'Printed count'
    
    def has_barcode(self, obj):
        return "✅" if obj.barcode_image else "❌"
    has_barcode.short_description = "Barcode"

    def barcode_preview(self, obj):
        if obj.barcode_image:
            return format_html(
                '<img src="{}" width="200" style="border: 1px solid #ccc;" />',
                obj.barcode_image.url
            )
        return "Generation Barcode"
    
    barcode_preview.short_description = "Vista previa código de barras"

    def qrcode_preview(self, obj):
        return "QR "
    
    qrcode_preview.short_description = "Vista previa código de barras"


    def card_preview(self, obj):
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
                300
            )
        
        return "La vista previa se generará al guardar"
    card_preview.short_description = "Vista previa de la tarjeta*"
    ##########################################

    def foto_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 4px;" />', obj.photo.url)
        return "No photo"
    foto_preview.short_description = 'Photo'

    def foto_preview_large(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="200" style="border-radius: 8px;" />', obj.photo.url)
        return "No photo"
    foto_preview_large.short_description = 'Preview'

    def btn_pdf(self, obj):
        url = reverse('pdf_tarjeta', args=[obj.id])
        return format_html(
                '<a class="button" href="{}" target="_blank" style="background:#d63384;color:white;padding:5px 10px;border-radius:4px;text-decoration:none;">PDF FRONT</a>',
                url
            )
    btn_pdf.short_description = 'Card PDF'

    def btn_pdf_back(self, obj):
            url = reverse('pdf_tarjeta', args=[obj.id])
            return format_html(
                    '<a class="button" href="{}" target="_blank" style="background:#d63384;color:white;padding:5px 10px;border-radius:4px;text-decoration:none;">PDF BACK</a>',
                    url
                )
    btn_pdf_back.short_description = 'Card back PDF'

