from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from .models import CarnetPersona
from .forms import CarnetPersonaForm

def es_admin(user):
    return user.is_superuser or (hasattr(user, 'profile') and user.profile.rol == 'admin')


@login_required
def lista_tarjetas(request):
    print('entra a lista lista_tarjetas:') # probar
    if es_admin(request.user):
        return redirect('/admin/carnets_persona/carnetpersona/')
    
    tarjetas = CarnetPersona.objects.filter(created_by=request.user).order_by('-created_at')
    return render(request, 'carnets_persona/lista.html', {
        'tarjetas': tarjetas,
        'usuarios': None,
        'filtro_usuario': '',
        'es_admin': False,
    })

@login_required
def crear_tarjeta(request):

    if es_admin(request.user):
        return redirect('/admin/carnets_persona/carnetpersona/add/')
    
    if request.method == 'POST':
        form = CarnetPersonaForm(request.POST, request.FILES, user=request.user)

        if form.is_valid():
            tarjeta = form.save(commit=False)
            # Dueño automático, no lo ve en el form
            tarjeta.created_by = request.user
            tarjeta.owner = request.user
            # Si es editor, forzar su empresa
            if hasattr(request.user, 'profile') and request.user.profile.rol == 'editor' and request.user.profile.company:
                tarjeta.company = request.user.profile.company

            tarjeta.save()
            return redirect('lista_tarjetas')
    else:
        #form = CarnetPersonaForm()
        form = CarnetPersonaForm(user=request.user)
    return render(request, 'carnets_persona/crear.html', {'form': form})

@login_required
def editar_tarjeta(request, pk):
    if es_admin(request.user):
        tarjeta = get_object_or_404(CarnetPersona, pk=pk)
    else:
        tarjeta = get_object_or_404(CarnetPersona, pk=pk, created_by=request.user)

    if request.method == 'POST':
        form = CarnetPersonaForm(request.POST, request.FILES, instance=tarjeta)
        # Filtra aquí, después de crear el form
        if hasattr(request.user, 'profile') and request.user.profile.rol == 'editor' and request.user.profile.company:
            form.fields['company'].queryset = form.fields['company'].queryset.filter(id=request.user.profile.company.id)
            form.fields['plantilla'].queryset = form.fields['plantilla'].queryset.filter(owner=request.user)
        
        if form.is_valid():
            tarjeta = form.save(commit=False)
            if hasattr(request.user, 'profile') and request.user.profile.rol == 'editor' and request.user.profile.company:
                tarjeta.company = request.user.profile.company
            tarjeta.save()
            return redirect('lista_tarjetas')
    else:
        form = CarnetPersonaForm(instance=tarjeta)
        # Filtra aquí también para el GET
        if hasattr(request.user, 'profile') and request.user.profile.rol == 'editor' and request.user.profile.company:
            form.fields['company'].queryset = form.fields['company'].queryset.filter(id=request.user.profile.company.id)
            form.fields['plantilla'].queryset = form.fields['plantilla'].queryset.filter(owner=request.user)

    return render(request, 'carnets_persona/editar.html', {'form': form, 'tarjeta': tarjeta})

@login_required
def ver_tarjeta(request, pk):
    if es_admin(request.user):
        tarjeta = get_object_or_404(CarnetPersona, pk=pk)
    else:
        tarjeta = get_object_or_404(CarnetPersona, pk=pk, created_by=request.user)

        print(f"TARJETA DATA {tarjeta}")
    return render(request, 'carnets_persona/detalle.html', {'tarjeta': tarjeta})

def generar_pdf_tarjeta(request, pk):
    print(f"Esta es la persona**:")