from django import forms
from companies.models import Company

class CrearUsuarioForm(forms.Form):
    username = forms.CharField(max_length=100)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    first_name = forms.CharField(label='Nombre', required=False)
    rol = forms.ChoiceField(choices=[('admin', 'Administrador'), ('editor', 'Editor')])
    company = forms.ModelChoiceField(queryset=Company.objects.all(), required=False, label='Empresa (si es editor)')