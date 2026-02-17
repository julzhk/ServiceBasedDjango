from django.contrib import admin

from services.shared.models import Category, Item


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_archived', 'created_at')
    list_filter = ('is_archived',)
    actions = ['archive_selected']

    @admin.action(description='Archive selected categories')
    def archive_selected(self, request, queryset):
        count = 0
        for category in queryset.filter(is_archived=False):
            category.archive()
            count += 1
        self.message_user(request, f'Archived {count} categories.')


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock_quantity', 'created_at')
    list_filter = ('category',)
