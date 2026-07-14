#se registran las opciones del menu admin
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from.models import PlantillaCarnet, ElementoPlantilla

class ElementoPlantillaInline(admin.TabularInline):
    model = ElementoPlantilla
    extra = 0
    fields = ['tipo', 'texto_fijo', 'x', 'y', 'width', 'height', 'font_size','color']
     # Aquí cambias el nombre del panel
    verbose_name = "Template Element"
    verbose_name_plural = "Template Elements"
    

@admin.register(PlantillaCarnet)
class PlantillaCarnetAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre', 'company', 'orientacion','editar_canvas', 'descargar_pdf']
    exclude = ['empresa']

    inlines = [ElementoPlantillaInline]

    def editar_canvas(self, obj):
        url = f"/plantilla/{obj.id}/editar/"
        return format_html('<a class="button" href="{}" target="_blank">Visual edition</a>', url)

    editar_canvas.short_description = "Visual Edition"
    editar_canvas.allow_tags = True

    def descargar_pdf(self, obj):
        url = reverse('generar_pdf', args=[obj.id])
        return format_html('<a class="button" href="{}" target="_blank">PDF</a>', url)
    descargar_pdf.short_description = "Preview"

@admin.register(ElementoPlantilla)
class ElementoPlantillaAdmin(admin.ModelAdmin):
    list_display = ['id', 'plantilla', 'tipo', 'texto_fijo', 'x', 'y']
    list_per_page = 20
