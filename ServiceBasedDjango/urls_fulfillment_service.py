from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('services.fulfillment_service.fulfillment_interface.urls')),
]
