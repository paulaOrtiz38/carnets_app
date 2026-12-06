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
    if es_admin(request.user):
        return redirect('/admin/carnets_persona/carnetpersona/')

    # Editor solo puede editar plantillas de SU compañía
    profile = getattr(request.user, 'profile', None)
    rol = getattr(profile, 'rol', None) if profile else None
    company = getattr(profile, 'company', None) if profile else None

    if rol == 'editor' and not company and not request.user.is_superuser:
        return render(request, 'carnets/sin_compania.html', {
            'mensaje': 'You do not have an assigned company. Ask the administrator to assign a company.'
        })
    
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

    print(f"DATOS TARJETA EDITAR {tarjeta}")
    return render(request, 'carnets_persona/editar.html', {'form': form, 'tarjeta': tarjeta})

@login_required
def ver_tarjeta(request, pk):
    if es_admin(request.user):
        t = get_object_or_404(CarnetPersona, pk=pk)
    else:
        t = get_object_or_404(CarnetPersona, pk=pk, created_by=request.user)

    # Busca los elementos por el related_name real, no por .elementos
    # Prueba el que tengas: elementos / elementos_plantilla / elementoplantilla_set
    try:
        todos = t.plantilla.elementos.all()
    except Exception:
        try:
            todos = t.plantilla.elementos_plantilla.all()
        except Exception:
            todos = t.plantilla.elementoplantilla_set.all()

    # Separa por cara aceptando front/frente/F y back/reverso/R
    elementos_front = [e for e in todos if str(getattr(e, 'cara', 'front')).lower() in ('front', 'frente', 'f', '1', '', 'none')]
    elementos_back = [e for e in todos if str(getattr(e, 'cara', '')).lower() in ('back', 'reverso', 'r', '2', 'trasero')]
    
    return render(request, 'carnets_persona/detalle.html', {
        't': t,
        'elementos': todos,
        'elementos_front': elementos_front,
        'elementos_back': elementos_back,
        'es_admin': request.user.profile.rol == 'admin' if hasattr(request.user, 'profile') else False,
    })

def ver_tarjeta2(request, pk):
    if es_admin(request.user):
        tarjeta = get_object_or_404(CarnetPersona, pk=pk)
    else:
        tarjeta = get_object_or_404(CarnetPersona, pk=pk, created_by=request.user)

    return render(request, 'carnets_persona/detalle.html', {'t': tarjeta})

def generar_pdf_tarjeta(request, pk):
    print(f"Esta es la persona**:")