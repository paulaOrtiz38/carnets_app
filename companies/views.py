from django.shortcuts import render
from companies.models import Company

def lista_companias(request):
    # ADMIN VE TODO, EDITOR SOLO LA SUYA
    if request.user.profile.rol == 'admin':
        companias = Company.objects.all()
    else:
        # CASO 1: Si tu Profile tiene 1 compañía (FK)
        if hasattr(request.user.profile, 'company') and request.user.profile.company:
            companias = Company.objects.filter(id=request.user.profile.company.id)
        # CASO 2: Si tu Profile tiene varias (ManyToMany)
        elif hasattr(request.user.profile, 'companies'):
            companias = request.user.profile.companies.all()
        # CASO 3: Si tu Company tiene usuarios asignados (ManyToMany)
        else:
            companias = Company.objects.filter(usuarios=request.user)

    return render(request, 'companies/lista.html', {
        'companias': companias,
        'companies': companias, # por si tu template usa companies
    })