from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'service_a', 'status': 'ok'})


def category_list(request):
    categories = Category.objects.all()
    return render(request, 'service_a/category_list.html', {'categories': categories})


def items_by_category(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    items = Item.objects.filter(category=category)
    return render(request, 'service_a/items_by_category.html', {
        'category': category,
        'items': items,
    })
