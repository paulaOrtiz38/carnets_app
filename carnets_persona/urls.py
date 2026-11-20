from django.urls import path
from . import views
from carnets.views import generar_pdf_persona

urlpatterns = [
    path('', views.lista_tarjetas, name='lista_tarjetas'),
    path('crear/', views.crear_tarjeta, name='crear_tarjeta'),
    path('<uuid:pk>/editar/', views.editar_tarjeta, name='editar_tarjeta'),
    path('<uuid:pk>/', views.ver_tarjeta, name='ver_tarjeta'),


    
    path('<uuid:pk>/pdf/', generar_pdf_persona, name='pdf_tarjeta'),

    
]