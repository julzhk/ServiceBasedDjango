from decimal import Decimal, InvalidOperation

from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from django.http import JsonResponse

from services.shared import services
from services.shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'subscription_service', 'status': 'ok'})


def category_list(request):
    categories = Category.objects.filter(is_archived=False)
    return render(request, 'subscription_interface/category_list.html', {'categories': categories})


def items_by_category(request, category_id):
    try:
        category = Category.objects.get(pk=category_id)
    except Category.DoesNotExist:
        raise Http404
    items = Item.objects.filter(category=category)
    return render(request, 'subscription_interface/items_by_category.html', {
        'category': category,
        'items': items,
    })


# ── Helpers ────────────────────────────────────────────────


def _toast(request, message, success=True):
    return render_to_string(
        'subscription_interface/partials/toast.html',
        {'message': message, 'success': success},
        request=request,
    )


def _error_response(request, message):
    html = _toast(request, message, success=False)
    response = HttpResponse(html)
    response['HX-Reswap'] = 'none'
    return response


# ── Domain Command Endpoints ────────────────────────────────


@require_POST
def rename_category(request, category_id):
    new_name = (request.headers.get('HX-Prompt') or '').strip()
    try:
        services.rename_category(category_id, new_name)
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        return _error_response(request, str(e))

    category = Category.objects.get(pk=category_id)
    html = render_to_string(
        'subscription_interface/partials/category_card.html',
        {'category': category},
        request=request,
    )
    html += _toast(request, f'Renamed to "{category.name}"')
    return HttpResponse(html)


@require_POST
def archive_category(request, category_id):
    try:
        result = services.archive_category(category_id)
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        return _error_response(request, str(e))

    html = _toast(request, f'Archived "{result.data["name"]}"')
    return HttpResponse(html)


@require_POST
def add_item(request, category_id):
    name = request.POST.get('name', '')
    description = request.POST.get('description', '')
    try:
        price = Decimal(request.POST.get('price', '0'))
    except InvalidOperation:
        return _error_response(request, 'Invalid price')
    try:
        result = services.add_item(category_id, name=name, description=description, price=price)
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        return _error_response(request, str(e))

    item = Item.objects.get(pk=result.data['item_id'])
    html = render_to_string(
        'subscription_interface/partials/item_row.html',
        {'item': item},
        request=request,
    )
    html += _toast(request, f'Added "{item.name}"')
    return HttpResponse(html)


@require_POST
def rename_item(request, item_id):
    new_name = (request.headers.get('HX-Prompt') or '').strip()
    try:
        services.rename_item(item_id, new_name)
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        return _error_response(request, str(e))

    item = Item.objects.get(pk=item_id)
    html = render_to_string(
        'subscription_interface/partials/item_row.html',
        {'item': item},
        request=request,
    )
    html += _toast(request, f'Renamed to "{item.name}"')
    return HttpResponse(html)


@require_POST
def reprice_item(request, item_id):
    try:
        new_price = Decimal(request.headers.get('HX-Prompt') or '')
    except (InvalidOperation, TypeError):
        return _error_response(request, 'Invalid price')
    try:
        services.reprice_item(item_id, new_price)
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        return _error_response(request, str(e))

    item = Item.objects.get(pk=item_id)
    html = render_to_string(
        'subscription_interface/partials/item_row.html',
        {'item': item},
        request=request,
    )
    html += _toast(request, f'Repriced to \u00a3{item.price}')
    return HttpResponse(html)


@require_POST
def purchase_item(request, item_id):
    try:
        quantity = int(request.headers.get('HX-Prompt') or '1')
    except (ValueError, TypeError):
        return _error_response(request, 'Invalid quantity')
    try:
        result = services.purchase_item(item_id, quantity=quantity, buyer_ref='web-ui')
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        return _error_response(request, str(e))

    item = Item.objects.get(pk=item_id)
    html = render_to_string(
        'subscription_interface/partials/item_row.html',
        {'item': item},
        request=request,
    )
    html += _toast(request, f'Purchased {quantity} \u00d7 "{item.name}" (\u00a3{result.data["total_price"]})')
    return HttpResponse(html)
