from decimal import Decimal, InvalidOperation

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'service_a', 'status': 'ok'})


def category_list(request):
    categories = Category.objects.filter(is_archived=False)
    return render(request, 'service_a/category_list.html', {'categories': categories})


def items_by_category(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    items = Item.objects.filter(category=category)
    return render(request, 'service_a/items_by_category.html', {
        'category': category,
        'items': items,
    })


# ── Domain Command Endpoints ────────────────────────────────


@require_POST
def rename_category(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    new_name = request.POST.get('new_name', '').strip()
    try:
        event = category.rename(new_name)
        return JsonResponse({'status': 'ok', 'event_type': event.event_type, 'data': event.data})
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def archive_category(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    try:
        event = category.archive()
        return JsonResponse({'status': 'ok', 'event_type': event.event_type, 'data': event.data})
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def add_item(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    name = request.POST.get('name', '')
    description = request.POST.get('description', '')
    try:
        price = Decimal(request.POST.get('price', '0'))
    except InvalidOperation:
        return JsonResponse({'status': 'error', 'message': 'Invalid price'}, status=400)
    try:
        result = category.add_item(name=name, description=description, price=price)
        return JsonResponse({'status': 'ok', 'item_id': result.data['item_id'], 'item_name': result.data['item_name']})
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def rename_item(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    new_name = request.POST.get('new_name', '').strip()
    try:
        event = item.rename(new_name)
        return JsonResponse({'status': 'ok', 'event_type': event.event_type, 'data': event.data})
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def reprice_item(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    try:
        new_price = Decimal(request.POST.get('new_price', ''))
    except (InvalidOperation, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid price'}, status=400)
    try:
        event = item.reprice(new_price)
        return JsonResponse({'status': 'ok', 'event_type': event.event_type, 'data': event.data})
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def purchase_item(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid quantity'}, status=400)
    buyer_ref = request.POST.get('buyer_ref', '')
    try:
        event = item.purchase(quantity=quantity, buyer_ref=buyer_ref)
        return JsonResponse({'status': 'ok', 'event_type': event.event_type, 'data': event.data})
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
