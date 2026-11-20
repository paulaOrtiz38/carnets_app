from django import forms
from .models import PlantillaCarnet

class PlantillaForm(forms.ModelForm):
    class Meta:
        model = PlantillaCarnet
        fields = ['nombre', 'company', 'orientacion', 'imagen_fondo']
        # owner NO va en el form, se asigna solo en la vistav