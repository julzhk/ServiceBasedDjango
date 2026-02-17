"""
Application service layer.

These functions are the entry point for all domain commands.
They load aggregates, call domain commands, and return CommandResults.
Callable from views, management commands, Celery tasks, or tests.
"""

from decimal import Decimal

from services.shared.domain.events import CommandResult
from services.shared.models import Category, Item


def rename_category(category_id: int, new_name: str) -> CommandResult:
    category = Category.objects.get(pk=category_id)
    return category.rename(new_name)


def archive_category(category_id: int) -> CommandResult:
    category = Category.objects.get(pk=category_id)
    return category.archive()


def add_item(
    category_id: int,
    name: str,
    description: str = '',
    price: Decimal = Decimal('0'),
) -> CommandResult:
    category = Category.objects.get(pk=category_id)
    return category.add_item(name=name, description=description, price=price)


def rename_item(item_id: int, new_name: str) -> CommandResult:
    item = Item.objects.get(pk=item_id)
    return item.rename(new_name)


def reprice_item(item_id: int, new_price: Decimal) -> CommandResult:
    item = Item.objects.get(pk=item_id)
    return item.reprice(new_price)


def purchase_item(
    item_id: int, quantity: int, buyer_ref: str = ''
) -> CommandResult:
    item = Item.objects.get(pk=item_id)
    return item.purchase(quantity=quantity, buyer_ref=buyer_ref)


def recategorize_item(item_id: int, new_category_id: int) -> CommandResult:
    item = Item.objects.get(pk=item_id)
    new_category = Category.objects.get(pk=new_category_id)
    return item.recategorize(new_category)
