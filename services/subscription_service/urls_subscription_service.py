from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('form/', include('services.subscription_service.FormComposer.urls')),
    path('', include('services.subscription_service.subscription_interface.urls')),
]
