from django.http import JsonResponse

from shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'service_a', 'status': 'ok'})


def category_list(request):
    categories = Category.objects.values('id', 'name', 'description')
    return JsonResponse({
        'service': 'service_a',
        'categories': list(categories),
    })


def items_by_category(request, category_id):
    items = Item.objects.filter(category_id=category_id).values(
        'id', 'name', 'description', 'price',
    )
    return JsonResponse({
        'service': 'service_a',
        'category_id': category_id,
        'items': list(items),
    })
