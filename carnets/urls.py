from django.urls import path
from . import views
from.views import editar_plantilla, generar_pdf_plantilla

urlpatterns = [
    #path('plantilla/<int:pk>/editar/', views.editar_plantilla, name='editar_plantilla'),
    #path('plantilla/<int:pk>/editar/', views.editar_plantilla, name='guardar_plantilla'),
    path('plantilla/<int:pk>/orientacion/', views.cambiar_orientacion, name='cambiar_orientacion'),
    path('plantilla/<int:pk>/pdf/', generar_pdf_plantilla, name='generar_pdf'),  # Nueva
    path('api/save-elemento/', views.save_elemento, name='save_elemento'),
    path('api/actualizar-elemento/', views.actualizar_elemento, name='actualizar_elemento'),
    path('api/eliminar-elemento/', views.eliminar_elemento, name='eliminar_elemento'),
    # PDF de persona real
    path('persona/<uuid:persona_id>/pdf/', views.generar_pdf_persona, name='generar_pdf_persona'),
    #prueba
    path('test/', views.test_carnet, name='test_carnet'),

    path('', views.lista_templates, name='lista_templates'),
    path('crear/', views.crear_template, name='crear_template'),
    path('<int:pk>/editar/', views.editar_template, name='editar_template'),
    path('<int:pk>/editor/', views.editar_plantilla, name='editar_plantilla'),
]