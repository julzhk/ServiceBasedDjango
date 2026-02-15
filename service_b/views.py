from django.db.models import Avg, Count
from django.http import JsonResponse

from shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'service_b', 'status': 'ok'})


def category_summary(request):
    categories = Category.objects.annotate(
        item_count=Count('items'),
        avg_price=Avg('items__price'),
    ).values('id', 'name', 'item_count', 'avg_price')
    return JsonResponse({
        'service': 'service_b',
        'category_summary': list(categories),
    })


def item_search(request):
    query = request.GET.get('q', '')
    items = Item.objects.filter(name__icontains=query).values(
        'id', 'name', 'category__name', 'price',
    )[:50]
    return JsonResponse({
        'service': 'service_b',
        'query': query,
        'items': list(items),
    })
