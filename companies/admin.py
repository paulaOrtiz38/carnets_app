from django.contrib import admin
from .models import Company

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
  # Configuración de listado
    list_display = ['name', 'contact_email',  'is_active']
    list_filter = ['is_active', 'is_verified']
    search_fields = ['name', 'contact_email']
    list_per_page = 25
    actions = ['activate_companies', 'deactivate_companies']

# Campos de solo lectura (siempre)
    readonly_fields = [
        'created_at', 'updated_at'
    ]

    
    # Campos editables en formulario
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'name', 'slug','contact_email', 'contact_phone', 'contact_person')
        }),
        ('Styles', {
            'fields': ('logo', 'primary_color', 'secondary_color'),            
        }),
        ('Suscription', {
            'fields': (
                'subscription_plan', 
                'subscription_start',  # Solo lectura
                'subscription_end'
            ),
            'classes': ('collapse',),
        }),
        ('Configuration', {
            'fields': ( 'is_verified', 'is_active'),
        }),
        ('System Information', {
            'fields': (
                'created_at', 
                'updated_at'
            ),
            'classes': ('collapse',),
        }),
    )
    
    # Métodos personalizados para display
    def created_at_preview(self, obj):
        return obj.created_at.strftime('%Y-%m-%d %H:%M')
    created_at_preview.short_description = 'Created at'
    
    # Acciones personalizadas
    def activate_companies(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} company actives.')
    activate_companies.short_description = "Active seleted companies"
    
    def deactivate_companies(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} Company inactive.')
    deactivate_companies.short_description = "Inactive seleted companies"
    
    # Prepopulate slug field
    prepopulated_fields = {
        'slug': ('name',)
    }