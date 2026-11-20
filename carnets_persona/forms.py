from django import forms
from .models import CarnetPersona
from carnets.models import PlantillaCarnet

class CarnetPersonaForm(forms.ModelForm):
    class Meta:
        model = CarnetPersona
        # NO incluyas created_by ni owner
        fields = ['plantilla', 'company', 'person_name', 'person_last_name', 'person_title', 'phone', 'department', 'employee_num', 'id_number', 'photo']

        def __init__(self, *args, **kwargs):
            # AQUÍ ESTABA EL ERROR - faltaba sacar 'user' antes de llamar a super()
            user = kwargs.pop('user', None)
            super().__init__(*args, **kwargs)

            if user and not user.is_superuser and hasattr(user, 'profile'):
                rol = user.profile.rol
                empresa_asignada = user.profile.company

                if rol == 'editor' and empresa_asignada:
                    self.fields['company'].queryset = self.fields['company'].queryset.filter(id=empresa_asignada.id)
                    self.fields['company'].initial = empresa_asignada
                    self.fields['plantilla'].queryset = PlantillaCarnet.objects.filter(owner=user)
                elif rol == 'editor':
                    self.fields['company'].queryset = self.fields['company'].queryset.none()
                    self.fields['plantilla'].queryset = PlantillaCarnet.objects.filter(owner=user)