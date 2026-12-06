# C:\carnets_app\carnets_persona\forms.py - REEMPLAZA TODO EL ARCHIVO
from django import forms
from .models import CarnetPersona
from companies.models import Company
from carnets.models import PlantillaCarnet

class CarnetPersonaForm(forms.ModelForm):
    class Meta:
        model = CarnetPersona
        fields = ['plantilla', 'company', 'person_name', 'person_last_name', 'person_title', 'phone', 'department','card_type', 'employee_num','id_type', 'id_number', 'barcode_type', 'barcode_data',  'photo', 'signature', 'card_number', 'status']

    # ESTO TIENE QUE TENER 4 ESPACIOS AL INICIO - SI LO PONES SIN ESPACIOS, NO SIRVE
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user and hasattr(user, 'profile') and getattr(user.profile, 'rol', '') != 'admin':
            # 1. COMPAÑÍA
            if getattr(user.profile, 'company', None):
                self.fields['company'].queryset = Company.objects.filter(id=user.profile.company.id)
                self.fields['company'].initial = user.profile.company

                # 2. PLANTILLAS - SOLO LAS DE SU COMPAÑÍA - ESTO ES LO NUEVO
                if 'plantilla' in self.fields:
                    self.fields['plantilla'].queryset = PlantillaCarnet.objects.filter(
                        company=user.profile.company
                    )