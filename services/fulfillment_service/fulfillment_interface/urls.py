from django.urls import path

from services.fulfillment_service.fulfillment_interface import views

app_name = 'fulfillment_interface'

urlpatterns = [
    path('health/', views.health, name='health'),
    path('summary/', views.category_summary, name='category-summary'),
    path('search/', views.item_search, name='item-search'),
    path('', views.category_summary, name='summary-index'),
]
