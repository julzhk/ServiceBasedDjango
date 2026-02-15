from django.urls import path

from service_b import views

app_name = 'service_b'

urlpatterns = [
    path('health/', views.health, name='health'),
    path('summary/', views.category_summary, name='category-summary'),
    path('search/', views.item_search, name='item-search'),
    path('', views.category_summary, name='summary-index'),
]
