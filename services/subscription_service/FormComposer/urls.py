from django.urls import path
from . import views

app_name = 'form_composer'

urlpatterns = [
    path('<int:form_id>/', views.form_detail, name='form_detail'),
    path('<int:form_id>/submit/', views.submit_form, name='submit_form'),
]
