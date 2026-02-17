from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import render

from services.shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'fulfillment_service', 'status': 'ok'})


def category_summary(request):
    categories = Category.objects.annotate(
        item_count=Count('items'),
        avg_price=Avg('items__price'),
    )
    return render(request, 'fulfillment_interface/category_summary.html', {'categories': categories})


def item_search(request):
    query = request.GET.get('q', '')
    items = Item.objects.filter(name__icontains=query).select_related('category')[:50] if query else []
    return render(request, 'fulfillment_interface/item_search.html', {
        'query': query,
        'items': items,
    })
