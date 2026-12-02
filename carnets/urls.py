from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
#from.views import editar_template, generar_pdf_plantilla

urlpatterns = [
    path('', views.lista_templates, name='lista_templates'),
    #path('plantilla/<int:pk>/editar/', views.editar_template, name='editar_template'),
    path('<int:pk>/orientacion/', views.cambiar_orientacion, name='cambiar_orientacion'),
    path('<int:pk>/pdf/', views.generar_pdf_plantilla, name='generar_template_pdf'),  # Nueva
    path('api/save-elemento/', views.save_elemento, name='save_elemento'),
    path('api/actualizar-elemento/', views.actualizar_elemento, name='actualizar_elemento'),
    path('api/eliminar-elemento/', views.eliminar_elemento, name='eliminar_elemento'),
    # PDF de persona real
    path('<uuid:persona_id>/pdf/', views.generar_pdf_persona, name='generar_pdf_persona'),
    #prueba
    path('<int:pk>/editor/', views.editar_template, name='editor_canvas'),
    
    path('<int:pk>/eliminar-template/', views.eliminar_template, name='eliminar_template'),
    path('<int:pk>/edit-data-template', views.edit_data_template, name='edit_data_template'),
    path('crear/', views.crear_template, name='crear_template'),

    #path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    
]
