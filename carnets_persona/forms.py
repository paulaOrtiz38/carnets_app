from django import forms
from .models import CarnetPersona
from carnets.models import PlantillaCarnet

class CarnetPersonaForm(forms.ModelForm):
    class Meta:
        model = CarnetPersona
        # NO incluyas created_by ni owner
        fields = ['plantilla', 'company', 'person_name', 'person_last_name', 'person_title', 'phone', 'department', 'employee_num', 'id_number', 'photo']

        def __init__(self, *args, **kwargs):
            # Recibimos el usuario desde la vista
            user = kwargs.pop('user', None)
            super().__init__(*args, **kwargs)

            if user and not user.is_superuser and hasattr(user, 'profile'):
                rol = user.profile.rol
                empresa_asignada = user.profile.company

                if rol == 'editor' and empresa_asignada:
                    # EDITOR: solo su empresa
                    self.fields['company'].queryset = self.fields['company'].queryset.filter(id=empresa_asignada.id)
                    # Deja preseleccionada su empresa y la deja fija
                    self.fields['company'].initial = empresa_asignada
                    # Si solo tiene 1 empresa, no necesita elegir, pero lo dejamos visible
                    # Si quieres ocultarlo del todo, descomenta esto:
                    #self.fields['company'].widget = forms.HiddenInput()

                    # EDITOR: solo sus plantillas
                    self.fields['plantilla'].queryset = PlantillaCarnet.objects.filter(owner=user)
                elif rol == 'editor':
                    # Editor sin empresa asignada -> no ve nada
                    self.fields['company'].queryset = self.fields['company'].queryset.none()
                    self.fields['plantilla'].queryset = PlantillaCarnet.objects.filter(owner=user)