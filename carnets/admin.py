#se registran las opciones del menu admin
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from.models import PlantillaCarnet, ElementoPlantilla


""" muestra en el formulario de plantilla en una tablita en la parte inferior los elementos asociados"""
class ElementoPlantillaInline(admin.TabularInline):
    model = ElementoPlantilla
    extra = 0
    fields = ['tipo', 'texto_fijo','cara',  'font_size','color']
     # Aquí cambias el nombre del panel
    verbose_name = "Template Element"
    verbose_name_plural = "Template Elements"
    

@admin.register(PlantillaCarnet)
class PlantillaCarnetAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre', 'company','owner', 'created_at','orientacion','editar_canvas', 'descargar_pdf']
    exclude = ['empresa']
    readonly_fields = ['created_by', 'owner']

    search_fields = ['nombre','company__name']
    list_filter = ['company']

    inlines = [ElementoPlantillaInline]

    # El editor no ve owner ni created_by en el form del admin
    def get_fields(self, request, obj=None):
        if request.user.is_superuser:
            return ['nombre', 'company', 'orientacion', 'imagen_fondo', 'owner', 'created_by']
        return ['nombre', 'company', 'orientacion', 'imagen_fondo']


    def editar_canvas(self, obj):
        # reverse arma la URL correcta: /templates/1/editor/
        url = reverse('editor_canvas', args=[obj.id])
        return format_html(
            '<a class="button" href="{}" target="_blank" style="background:#2a5de9;color:white;padding:5px 10px;border-radius:4px;text-decoration:none;">Edit View</a>',
            url
        )
    editar_canvas.short_description = "Edit View"
    editar_canvas.allow_tags = True

    def descargar_pdf(self, obj):
        url = reverse('generar_template_pdf', args=[obj.id])
        return format_html('<a class="button" href="{}" target="_blank">TEMPLATE PDF</a>', url)
    descargar_pdf.short_description = "Preview"

    # Si es editor, solo ve las suyas en el admin
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        if hasattr(request.user, 'profile') and request.user.profile.rol == 'editor':
            return qs.filter(owner=request.user)
        return qs

    # Al crear desde admin, asigna dueño automático
    def save_model(self, request, obj, form, change):
        if not obj.owner:
            obj.owner = request.user
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(ElementoPlantilla)
class ElementoPlantillaAdmin(admin.ModelAdmin):
    list_display = ['id', 'plantilla', 'tipo', 'texto_fijo', 'x', 'y']
    list_per_page = 20

    search_fields = ['plantilla__nombre', 'texto_fijo', 'tipo']
    list_filter = ['plantilla', 'tipo']
    
