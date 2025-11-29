from rest_framework.permissions import IsAuthenticated

from lists.models import ShoppingList


class IsAuthor(IsAuthenticated):
    def has_object_permission(self, request, view, obj: ShoppingList):
        return obj.author == request.user


class IsGuest(IsAuthenticated):
    def has_object_permission(self, request, view, obj: ShoppingList):
        user = request.user
        return obj.guests.contains(user)
