from django.contrib import admin

from users.models import User


class UserAdmin(admin.ModelAdmin):
    model = User
    list_display = ['username', 'email', 'is_active']
    search_fields = ['username', 'email']
    list_filter = ['username', 'email']
    empty_value_display = '-empty-'


admin.site.register(User, UserAdmin)
