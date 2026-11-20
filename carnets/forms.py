from django import forms
from .models import PlantillaCarnet

class PlantillaForm(forms.ModelForm):
    class Meta:
        model = PlantillaCarnet
        fields = ['nombre', 'company', 'orientacion', 'imagen_fondo']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user and not user.is_superuser and hasattr(user, 'profile'):
            if user.profile.rol == 'editor' and user.profile.company:
                self.fields['company'].queryset = self.fields['company'].queryset.filter(id=user.profile.company.id)
                self.fields['company'].initial = user.profile.company