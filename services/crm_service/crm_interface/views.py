from decimal import Decimal, InvalidOperation

from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from services.shared import services
from services.shared.models import Category, Item


def health(request):
    return JsonResponse({'service': 'crm_service', 'status': 'ok'})


def category_list(request):
    categories = Category.objects.filter(is_archived=False)
    return render(request, 'crm_interface/category_list.html', {'categories': categories})


def items_by_category(request, category_id):
    try:
        category = Category.objects.get(pk=category_id)
    except Category.DoesNotExist:
        raise Http404
    items = Item.objects.filter(category=category)
    return render(request, 'crm_interface/items_by_category.html', {
        'category': category,
        'items': items,
    })


# -- Domain Command Endpoints ---------------------------------------


@require_POST
def rename_category(request, category_id):
    new_name = request.POST.get('name', '').strip()
    try:
        services.rename_category(category_id, new_name)
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        response = HttpResponse(status=422)
        response['HX-Reswap'] = 'none'
        response['HX-Trigger'] = f'{{"showError": "{e}"}}'
        return response

    category = Category.objects.get(pk=category_id)
    return HttpResponse(render_to_string(
        'crm_interface/partials/category_row.html',
        {'category': category},
        request=request,
    ))


@require_POST
def archive_category(request, category_id):
    try:
        services.archive_category(category_id)
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        response = HttpResponse(status=422)
        response['HX-Reswap'] = 'none'
        response['HX-Trigger'] = f'{{"showError": "{e}"}}'
        return response

    return HttpResponse('')


@require_POST
def add_item(request, category_id):
    name = request.POST.get('name', '')
    description = request.POST.get('description', '')
    try:
        price = Decimal(request.POST.get('price', '0'))
    except InvalidOperation:
        response = HttpResponse(status=422)
        response['HX-Reswap'] = 'none'
        response['HX-Trigger'] = '{"showError": "Invalid price"}'
        return response
    try:
        result = services.add_item(category_id, name=name, description=description, price=price)
    except Category.DoesNotExist:
        raise Http404
    except ValueError as e:
        response = HttpResponse(status=422)
        response['HX-Reswap'] = 'none'
        response['HX-Trigger'] = f'{{"showError": "{e}"}}'
        return response

    item = Item.objects.get(pk=result.data['item_id'])
    return HttpResponse(render_to_string(
        'crm_interface/partials/item_row.html',
        {'item': item},
        request=request,
    ))


@require_POST
def rename_item(request, item_id):
    new_name = request.POST.get('name', '').strip()
    try:
        services.rename_item(item_id, new_name)
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        response = HttpResponse(status=422)
        response['HX-Reswap'] = 'none'
        response['HX-Trigger'] = f'{{"showError": "{e}"}}'
        return response

    item = Item.objects.get(pk=item_id)
    return HttpResponse(render_to_string(
        'crm_interface/partials/item_row.html',
        {'item': item},
        request=request,
    ))


@require_POST
def reprice_item(request, item_id):
    try:
        new_price = Decimal(request.POST.get('price', ''))
    except (InvalidOperation, TypeError):
        response = HttpResponse(status=422)
        response['HX-Reswap'] = 'none'
        response['HX-Trigger'] = '{"showError": "Invalid price"}'
        return response
    try:
        services.reprice_item(item_id, new_price)
    except Item.DoesNotExist:
        raise Http404
    except ValueError as e:
        response = HttpResponse(status=422)
        response['HX-Reswap'] = 'none'
        response['HX-Trigger'] = f'{{"showError": "{e}"}}'
        return response

    item = Item.objects.get(pk=item_id)
    return HttpResponse(render_to_string(
        'crm_interface/partials/item_row.html',
        {'item': item},
        request=request,
    ))
