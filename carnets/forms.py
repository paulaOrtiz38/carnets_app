from django import forms
from .models import PlantillaCarnet
from companies.models import Company

class PlantillaForm(forms.ModelForm):
    class Meta:
        model = PlantillaCarnet
        fields = ['nombre', 'company', 'orientacion', 'imagen_fondo']

    def __init__(self, *args, **kwargs):
       # Igual que en CarnetPersonaForm - saca el user ANTES del super
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user and not user.is_superuser:
            # ¿Tiene profile?
            profile = getattr(user, 'profile', None)
            company = getattr(profile, 'company', None) if profile else None

            # Revisa si es editor
            rol = getattr(profile, 'rol', None) if profile else None

            if rol == 'editor':
                if company:
                    # Editor CON compañía - solo ve SU compañía
                    self.fields['company'].queryset = Company.objects.filter(pk=company.pk)
                    self.fields['company'].initial = company
                    # Opcional: que no la pueda cambiar
                    # self.fields['company'].disabled = True
                else:
                    # Editor SIN compañía - NO ve ninguna
                    self.fields['company'].queryset = Company.objects.none()
                    self.fields['company'].empty_label = "No tienes compañía asignada - contacta al admin"
            else:
                # Admin - ve todas
                self.fields['company'].queryset = Company.objects.all()