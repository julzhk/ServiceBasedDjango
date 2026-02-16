from decimal import Decimal, InvalidOperation

from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from shared import services
from shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'service_a', 'status': 'ok'})


def category_list(request):
    categories = Category.objects.filter(is_archived=False)
    return render(request, 'service_a/category_list.html', {'categories': categories})


def items_by_category(request, category_id):
    try:
        category = Category.objects.get(pk=category_id)
    except Category.DoesNotExist:
        raise Http404
    items = Item.objects.filter(category=category)
    return render(request, 'service_a/items_by_category.html', {
        'category': category,
        'items': items,
    })


# ── Domain Command Endpoints ────────────────────────────────


@require_POST
def rename_category(request, category_id):
    new_name = request.POST.get('new_name', '').strip()
    try:
        result = services.rename_category(category_id, new_name)
        return JsonResponse({'status': 'ok', 'event_type': result.event_type, 'data': result.data})
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def archive_category(request, category_id):
    try:
        result = services.archive_category(category_id)
        return JsonResponse({'status': 'ok', 'event_type': result.event_type, 'data': result.data})
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def add_item(request, category_id):
    name = request.POST.get('name', '')
    description = request.POST.get('description', '')
    try:
        price = Decimal(request.POST.get('price', '0'))
    except InvalidOperation:
        return JsonResponse({'status': 'error', 'message': 'Invalid price'}, status=400)
    try:
        result = services.add_item(category_id, name=name, description=description, price=price)
        return JsonResponse({'status': 'ok', 'item_id': result.data['item_id'], 'item_name': result.data['item_name']})
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def rename_item(request, item_id):
    new_name = request.POST.get('new_name', '').strip()
    try:
        result = services.rename_item(item_id, new_name)
        return JsonResponse({'status': 'ok', 'event_type': result.event_type, 'data': result.data})
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def reprice_item(request, item_id):
    try:
        new_price = Decimal(request.POST.get('new_price', ''))
    except (InvalidOperation, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid price'}, status=400)
    try:
        result = services.reprice_item(item_id, new_price)
        return JsonResponse({'status': 'ok', 'event_type': result.event_type, 'data': result.data})
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_POST
def purchase_item(request, item_id):
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid quantity'}, status=400)
    buyer_ref = request.POST.get('buyer_ref', '')
    try:
        result = services.purchase_item(item_id, quantity=quantity, buyer_ref=buyer_ref)
        return JsonResponse({'status': 'ok', 'event_type': result.event_type, 'data': result.data})
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
