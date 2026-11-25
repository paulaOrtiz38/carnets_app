# C:\carnets_app\carnets_persona\forms.py - REEMPLAZA TODO EL ARCHIVO
from django import forms
from .models import CarnetPersona
from companies.models import Company

class CarnetPersonaForm(forms.ModelForm):
    class Meta:
        model = CarnetPersona
        fields = ['plantilla', 'company', 'person_name', 'person_last_name', 'person_title', 'phone', 'department', 'employee_num', 'id_number', 'id_type', 'photo', 'signature', 'card_number', 'status']

    # ESTO TIENE QUE TENER 4 ESPACIOS AL INICIO - SI LO PONES SIN ESPACIOS, NO SIRVE
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user and hasattr(user, 'profile') and getattr(user.profile, 'rol', '') != 'admin':
            if getattr(user.profile, 'company', None):
                self.fields['company'].queryset = Company.objects.filter(id=user.profile.company.id)
                self.fields['company'].initial = user.profile.company
                if 'plantilla' in self.fields:
                    self.fields['plantilla'].queryset = self.fields['plantilla'].queryset.filter(company=user.profile.company)