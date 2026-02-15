from django.urls import path

from service_a import views

app_name = 'service_a'

urlpatterns = [
    path('health/', views.health, name='health'),
    path('categories/', views.category_list, name='category-list'),
    path('categories/<int:category_id>/items/', views.items_by_category, name='items-by-category'),
]
