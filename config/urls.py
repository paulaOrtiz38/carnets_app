from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from carnets.views import home_redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    #path('', include('carnets.urls')),
    path('accounts/', include('django.contrib.auth.urls')), # login/logout
    path('templates/', include('carnets.urls')),
    path('tarjetas/', include('carnets_persona.urls')),
    path('usuarios/', include('accounts.urls')),
    path('', home_redirect, name='home'),  # <-- raíz
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)