from django.db.models import Q
from django.shortcuts import get_object_or_404, get_list_or_404
from rest_framework import response, status
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from lists.models import ShoppingList, ShoppingListUser
from lists import serializers as list_serializers
from users import models as user_models


class ShoppingListViewSet(ModelViewSet):

    def get_queryset(self):
        user = self.request.user

        return ShoppingList.objects.select_related('author').prefetch_related('guests', 'items').filter(
            Q(author=user) | Q(guests=user)
        ).all()

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return list_serializers.ReadShoppingListSerializer
        return list_serializers.WriteShoppingListSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        serializer.save(author=self.request.user)

    @action(methods=['get', 'post'], detail=True)
    def share(self, request, pk):
        if request.method == 'POST':
            shopping_list = get_object_or_404(ShoppingList, pk=pk)

            serializer = list_serializers.WriteGuestsSerializer(data=request.data, context={'request': request})
            serializer.is_valid(raise_exception=True)
            guest = get_object_or_404(
                user_models.User, username=serializer.data.get('username')
            )
            ShoppingListUser.objects.get_or_create(
                list=shopping_list, user=guest
            )

            serializer = list_serializers.GuestsSerializer(list(shopping_list.guests.all()), many=True)
            return response.Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        list_instance = ShoppingList.objects.prefetch_related('guests').get(pk=pk)
        guests = list_instance.guests.all()
        serializer = list_serializers.GuestsSerializer(list(guests), many=True)
        return response.Response(serializer.data, status=status.HTTP_200_OK)

    @share.mapping.delete
    def share_delete(self, request, pk):
        shopping_list = get_object_or_404(ShoppingList, pk=pk)

        serializer = list_serializers.WriteGuestsSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        guest = get_object_or_404(
            user_models.User, username=serializer.data.get('username')
        )

        instance = ShoppingListUser.objects.filter(
            list=shopping_list, user=guest
        )
        if instance.exists():
            instance.delete()
            return response.Response(status=status.HTTP_204_NO_CONTENT)

        return response.Response(
            {"error": "This user was not invited to this list"},
            status=status.HTTP_400_BAD_REQUEST
        )
