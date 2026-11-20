from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from .forms import CrearUsuarioForm

def es_admin(user):
    return user.is_superuser or (hasattr(user, 'profile') and user.profile.rol == 'admin')

@login_required
@user_passes_test(es_admin)
def crear_usuario(request):
    if request.method == 'POST':
        form = CrearUsuarioForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
            )
            user.profile.rol = form.cleaned_data['rol']
            user.profile.company = form.cleaned_data.get('company')
            user.profile.save()
            # Si es editor, no es staff del admin de Django
            user.is_staff = form.cleaned_data['rol'] == 'admin'
            user.save()
            return redirect('lista_usuarios')
    else:
        form = CrearUsuarioForm()
    return render(request, 'accounts/crear_usuario.html', {'form': form})

@login_required
@user_passes_test(es_admin)
def lista_usuarios(request):
    usuarios = User.objects.all().select_related('profile')
    return render(request, 'accounts/lista_usuarios.html', {'usuarios': usuarios})
