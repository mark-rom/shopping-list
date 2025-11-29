from typing import Any

from django.db import transaction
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

    def validate(self, data):
        username = data.get('username')
        request = self.context.get('request')

        if request and request.user.username == username:
            raise serializers.ValidationError(
                'Author of the list cannot be added as a guest.'
            )

        return data


class ReadShoppingListSerializer(serializers.ModelSerializer):
    items = ShoppingListItemSerializer(read_only=True, many=True)
    guests = GuestsSerializer(read_only=True, many=True)
    author = serializers.SerializerMethodField()

    class Meta:
        model = list_models.ShoppingList
        fields = [
            'id', 'name', 'created_at', 'reminder_date', 'author',
            'guests', 'items'
        ]

    def get_author(self, obj):
        return obj.author.username


class WriteShoppingListSerializer(serializers.ModelSerializer):
    items = WriteShoppingListItemSerializer(many=True, required=False)

    class Meta:
        model = list_models.ShoppingList
        fields = ['id', 'name', 'reminder_date', 'items']

    def _add_items_to_list(
        self, items: list[dict[str:Any]],
        list_instance: list_models.ShoppingList,
        author: user_models.User
    ):
        shoppinglistitems_bulk = [None for _ in items]

        items_bulk = list_models.Item.objects.annotate(
            user_count=Count('users')
        ).filter(
            Q(user_count=0) | Q(users=author)
        )
        items_to_create = [None for i in items if i['name'] not in items_bulk]
        useritems_to_create = [None for _ in items_to_create]
        count_new_items = len(items_to_create)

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

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop('items', None)
        new_list = super().create(validated_data)
        author = validated_data.get('author')

        if items:
            self._add_items_to_list(items, new_list, author)

        return new_list

    @transaction.atomic
    def update(self, instance: list_models.ShoppingList, validated_data: dict):
        items = validated_data.pop('items', None)
        author = validated_data.get('author')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        instance.items.all().delete()
        if items:
            self._add_items_to_list(items, instance, author)

        return instance

    def to_representation(self, value):
        serializer = ReadShoppingListSerializer(value, context=self.context)
        return serializer.data
