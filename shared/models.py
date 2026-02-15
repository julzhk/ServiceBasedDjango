from decimal import Decimal

from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name

    # ── Domain Commands ──────────────────────────────────────

    def rename(self, new_name: str):
        """Rename this category. Name must be non-empty and different."""
        from shared.domain.events import DomainEvent, publish_domain_event

        if not new_name or not new_name.strip():
            raise ValueError('Category name cannot be empty')
        old_name = self.name
        if new_name.strip() == old_name:
            raise ValueError('New name is the same as the current name')

        self.name = new_name.strip()
        self.save(update_fields=['name'])

        event = DomainEvent(
            event_type='category.renamed',
            aggregate_type='category',
            aggregate_id=self.pk,
            data={'old_name': old_name, 'new_name': self.name},
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        publish_domain_event(event)
        return event

    def archive(self):
        """Soft-archive this category. Cannot archive if already archived."""
        from shared.domain.events import DomainEvent, publish_domain_event

        if self.is_archived:
            raise ValueError(f'Category "{self.name}" is already archived')

        self.is_archived = True
        self.save(update_fields=['is_archived'])

        event = DomainEvent(
            event_type='category.archived',
            aggregate_type='category',
            aggregate_id=self.pk,
            data={'name': self.name, 'item_count': self.items.count()},
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        publish_domain_event(event)
        return event

    def add_item(self, name: str, description: str = '', price: Decimal = Decimal('0')):
        """Factory: create an Item in this category. Cannot add to archived category."""
        from shared.domain.events import DomainEvent, publish_domain_event

        if self.is_archived:
            raise ValueError(f'Cannot add items to archived category "{self.name}"')
        if price < 0:
            raise ValueError('Price cannot be negative')

        item = Item.objects.create(
            category=self,
            name=name.strip(),
            description=description,
            price=price,
        )

        event = DomainEvent(
            event_type='category.item_added',
            aggregate_type='category',
            aggregate_id=self.pk,
            data={'item_id': item.pk, 'item_name': item.name, 'price': str(price)},
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        publish_domain_event(event)
        return item


class Item(models.Model):
    name = models.CharField(max_length=255)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='items',
    )
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    stock_quantity = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    # ── Domain Commands ──────────────────────────────────────

    def rename(self, new_name: str):
        """Rename this item. Name must be non-empty and different."""
        from shared.domain.events import DomainEvent, publish_domain_event

        if not new_name or not new_name.strip():
            raise ValueError('Item name cannot be empty')
        old_name = self.name
        if new_name.strip() == old_name:
            raise ValueError('New name is the same as the current name')

        self.name = new_name.strip()
        self.save(update_fields=['name'])

        event = DomainEvent(
            event_type='item.renamed',
            aggregate_type='item',
            aggregate_id=self.pk,
            data={'old_name': old_name, 'new_name': self.name},
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        publish_domain_event(event)
        return event

    def reprice(self, new_price: Decimal):
        """Change this item's price. Must be non-negative and different."""
        from shared.domain.events import DomainEvent, publish_domain_event

        if new_price < 0:
            raise ValueError('Price cannot be negative')
        old_price = self.price
        if new_price == old_price:
            raise ValueError('New price is the same as the current price')

        self.price = new_price
        self.save(update_fields=['price'])

        event = DomainEvent(
            event_type='item.repriced',
            aggregate_type='item',
            aggregate_id=self.pk,
            data={
                'old_price': str(old_price),
                'new_price': str(new_price),
                'category': self.category.name,
            },
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        publish_domain_event(event)
        return event

    def purchase(self, quantity: int, buyer_ref: str = ''):
        """Purchase this item. Quantity must be positive and not exceed stock."""
        from shared.domain.events import DomainEvent, publish_domain_event

        if quantity <= 0:
            raise ValueError('Quantity must be positive')
        if quantity > self.stock_quantity:
            raise ValueError(
                f'Insufficient stock: requested {quantity}, available {self.stock_quantity}'
            )

        self.stock_quantity -= quantity
        self.save(update_fields=['stock_quantity'])

        event = DomainEvent(
            event_type='item.purchased',
            aggregate_type='item',
            aggregate_id=self.pk,
            data={
                'quantity': quantity,
                'unit_price': str(self.price),
                'total_price': str(self.price * quantity),
                'remaining_stock': self.stock_quantity,
                'buyer_ref': buyer_ref,
                'item_name': self.name,
                'category': self.category.name,
            },
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        publish_domain_event(event)
        return event

    def recategorize(self, new_category: Category):
        """Move to a different category. Target must not be archived."""
        from shared.domain.events import DomainEvent, publish_domain_event

        if new_category.pk == self.category_id:
            raise ValueError('Item is already in this category')
        if new_category.is_archived:
            raise ValueError(f'Cannot move to archived category "{new_category.name}"')

        old_category_name = self.category.name
        self.category = new_category
        self.save(update_fields=['category_id'])

        event = DomainEvent(
            event_type='item.recategorized',
            aggregate_type='item',
            aggregate_id=self.pk,
            data={
                'item_name': self.name,
                'old_category': old_category_name,
                'new_category': new_category.name,
            },
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        publish_domain_event(event)
        return event
