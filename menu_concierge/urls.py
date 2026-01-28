from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls), # Standard Django Admin
    path('', include('core.urls')),      # Leitet alles andere an die App 'core' weiter
    path('accounts/', include('django.contrib.auth.urls')),
]