from django.contrib.auth.models import User
from django.db import models

class Profile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Administrador'),
        ('editor', 'Editor'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    rol = models.CharField(max_length=10, choices=ROLE_CHOICES, default='editor')
    # opcional: a qué empresa pertenece el editor
    company = models.ForeignKey('companies.Company', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.rol}"

    @property
    def is_admin(self):
        return self.rol == 'admin' or self.user.is_superuser

    @property
    def is_editor(self):
        return self.rol == 'editor'
