from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from carnets.views import home_redirect
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    #path('', include('carnets.urls')),
    path('accounts/', include('django.contrib.auth.urls')), # login/logout
    path('templates/', include('carnets.urls')),
    path('tarjetas/', include('carnets_persona.urls')),
    path('usuarios/', include('accounts.urls')),
    path('', home_redirect, name='home'),  # <-- raíz
    #path('logout/', auth_views.LogoutView.as_view(template_name='logout.html', next_page='login'), name='logout'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)