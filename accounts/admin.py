from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False

class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = ['username', 'email', 'get_rol', 'is_active', 'is_staff']
    list_filter = ['profile__rol', 'is_active']

    def get_rol(self, obj):
        return obj.profile.rol if hasattr(obj, 'profile') else '-'
    get_rol.short_description = 'Rol'

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Register your models here.
