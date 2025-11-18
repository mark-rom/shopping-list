from django.contrib import admin

from lists.models import ShoppingList, Item, ShoppingListItem, UserItem


class ShoppingListItemInline(admin.StackedInline):
    model = ShoppingListItem
    extra = 1


class UserItemInline(admin.StackedInline):
    model = UserItem
    extra = 1


class GuestsInline(admin.TabularInline):
    model = ShoppingList.guests.through


class ShoppingListAdmin(admin.ModelAdmin):
    model = ShoppingList
    inline_type = 'stacked'
    inlines = (ShoppingListItemInline, GuestsInline)
    list_display = ['name', 'author', 'display_items',
                    'created_at', 'reminder_date']
    # search_fields = ['username', 'email']
    # list_filter = ['username', 'email']
    empty_value_display = '-empty-'

    @admin.display(description='items')
    def display_items(self, obj: ShoppingList):
        return self._list_from_queryset(obj.items.all(), 'item')

    def _list_from_queryset(self, qs, attr: str):
        result = [getattr(obj, attr).name for obj in qs]
        return result if result else None


class ItemAdmin(admin.ModelAdmin):
    model = Item
    inline_type = 'stacked'
    inlines = (UserItemInline,)
    list_display = ['id', 'name']


admin.site.register(ShoppingList, ShoppingListAdmin)
admin.site.register(Item, ItemAdmin)
