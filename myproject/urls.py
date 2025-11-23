from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('myapp.urls')),
    path('lab3/', include('lab3.urls')),
    path('lab4/', include('lab4.urls')),  
    path('i18n/', include('django.conf.urls.i18n')),  # Для смены языка
    path('lab5/', include('lab5.urls')),
    path('lab6/', include('lab6.urls')),
    path('lab7/', include('lab7.urls')),
    path('lab8/', include('lab8.urls')),
]

handler404 = 'lab6.views.custom_404'
handler500 = 'lab6.views.custom_500'