from django.urls import path

from services.subscription_service.subscription_interface import views

app_name = 'subscription_interface'

urlpatterns = [
    path('health/', views.health, name='health'),
    path('categories/', views.category_list, name='category-list'),
    path('categories/<int:category_id>/items/', views.items_by_category, name='items-by-category'),

    # Domain command endpoints
    path('categories/<int:category_id>/rename/', views.rename_category, name='rename-category'),
    path('categories/<int:category_id>/archive/', views.archive_category, name='archive-category'),
    path('categories/<int:category_id>/add-item/', views.add_item, name='add-item'),
    path('items/<int:item_id>/rename/', views.rename_item, name='rename-item'),
    path('items/<int:item_id>/reprice/', views.reprice_item, name='reprice-item'),
    path('items/<int:item_id>/purchase/', views.purchase_item, name='purchase-item'),
    path('', views.category_list, name='category-index'),
]
