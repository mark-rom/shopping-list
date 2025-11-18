from typing import Any

from django.db import transaction, connection, reset_queries
from django.db.models import Q, Count
from rest_framework import serializers

from lists import models as list_models
from users import models as user_models


class ShoppingListItemSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = list_models.ShoppingListItem
        fields = [
            'name', 'amount', 'unit', 'is_purchased', 'notes'
        ]

    def get_name(self, obj):
        return obj.item.name


class WriteShoppingListItemSerializer(serializers.ModelSerializer):
    name = serializers.CharField()

    class Meta:
        model = list_models.ShoppingListItem
        fields = [
            'name', 'amount', 'unit', 'is_purchased', 'notes'
        ]


class UserSharedSerializer(serializers.ListSerializer):

    class Meta:
        model = user_models.User
        fields = ['username']


class GuestsSerializer(serializers.ModelSerializer):
    username = serializers.SerializerMethodField()

    class Meta:
        model = list_models.ShoppingListUser
        fields = ['username']

    def get_username(self, obj):
        return obj.username


class WriteGuestsSerializer(serializers.ModelSerializer):
    username = serializers.CharField()

    class Meta:
        model = list_models.ShoppingListUser
        fields = ['username']


class ReadShoppingListSerializer(serializers.ModelSerializer):
    items = ShoppingListItemSerializer(read_only=True, many=True)
    guests = GuestsSerializer(read_only=True, many=True)

    class Meta:
        model = list_models.ShoppingList
        fields = ['id', 'name', 'created_at', 'reminder_date', 'guests', 'items']


class WriteShoppingListSerializer(serializers.ModelSerializer):
    items = WriteShoppingListItemSerializer(many=True, required=False)
    guests = WriteGuestsSerializer(many=True, required=False)

    class Meta:
        model = list_models.ShoppingList
        fields = ['id', 'name', 'reminder_date', 'guests', 'items']

    def _add_items_to_list(
        self, items: list[dict[str:Any]],
        list_instance: list_models.ShoppingList,
        author: user_models.User
    ):
        shoppinglistitems_bulk = [None for _ in items]
        items_to_create = [None for i in items if i['name'] not in items_bulk]
        useritems_to_create = [None for _ in items_to_create]
        count_new_items = len(items_to_create)

        items_bulk = list_models.Item.objects.annotate(
            user_count=Count('users')
        ).filter(
            Q(user_count=0) | Q(users=author)
        )

        for idx, item in enumerate(items):
            item_name = item.pop('name')

            if item_name in items_bulk:
                list_item = items_bulk.get(name=item_name)
            else:
                # create new item tied to specific user
                list_item = list_models.Item(name=item_name)
                items_to_create[-count_new_items] = list_item
                useritems_to_create[-count_new_items] = list_models.UserItem(
                    item=list_item, user=author
                )
                count_new_items -= 1

            new_shoppinglist_item_instance = list_models.ShoppingListItem(
                list=list_instance,
                item=list_item,
                **item
            )
            shoppinglistitems_bulk[idx] = new_shoppinglist_item_instance

        if items_to_create:
            list_models.Item.objects.bulk_create(items_to_create)
            list_models.UserItem.objects.bulk_create(useritems_to_create)

        list_models.ShoppingListItem.objects.bulk_create(
            shoppinglistitems_bulk
        )

    def _add_guests_to_list(
        self, guests: list[dict[str:str]],
        list_instance: list_models.ShoppingList
    ):
        shoppinglistuser_bulk = [None for _ in guests]
        guests_bulk = user_models.User.objects.filter(
            username__in=[guest.get('username') for guest in guests]
        )
        for idx, guest in enumerate(guests):
            new_instance = list_models.ShoppingListUser(
                list=list_instance,
                user=guests_bulk.get(username=guest.get('username'))
            )
            shoppinglistuser_bulk[idx] = new_instance
        list_models.ShoppingListUser.objects.bulk_create(shoppinglistuser_bulk)

    @transaction.atomic
    def create(self, validated_data):
        # reset_queries()
        items = validated_data.pop('items', None)
        guests = validated_data.pop('guests', None)
        new_list = super().create(validated_data)
        author = validated_data.get('author')

        if items:
            self._add_items_to_list(items, new_list, author)
        # TODO: create a separate endpoint for guests
        if guests:
            self._add_guests_to_list(guests, new_list)
        # print(f'Queries to create list {len(connection.queries)}')
        # print(f'Queries list: {connection.queries}')
        return new_list

    @transaction.atomic
    def update(self, instance: list_models.ShoppingList, validated_data: dict):
        items = validated_data.pop('items', None)
        guests = validated_data.pop('guests', None)
        author = validated_data.get('author')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        instance.items.all().delete()
        if items:
            self._add_items_to_list(items, instance, author)

        # TODO: create a separate endpoint for guests
        instance.shoppinglistuser_set.all().delete()
        if guests:
            self._add_guests_to_list(guests, instance)
        return instance

    def to_representation(self, value):
        serializer = ReadShoppingListSerializer(value, context=self.context)
        return serializer.data
