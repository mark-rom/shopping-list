import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _
from users.models import User


class ShoppingList(models.Model):
    id = models.UUIDField(
        verbose_name='List ID',
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )
    # TODO: make name optional with defauld value 'Untitled'
    name = models.CharField()
    author = models.ForeignKey(
        verbose_name='List author',
        to=User,
        related_name='shopping_lists',
        # TODO: specify on_delete logic
        on_delete=models.CASCADE
    )
    guests = models.ManyToManyField(
        verbose_name='List guest',
        to=User,
        through='ShoppingListUser',
        related_name='shared_lists',
        blank=True
        # TODO: specify on_delete logic
    )
    items = models.ManyToManyField(
        'Item',
        name='added_items',
        through='ShoppingListItem'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    reminder_date = models.DateTimeField(blank=True, null=True)


class Item(models.Model):
    id = models.UUIDField(
        verbose_name='List ID',
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )
    name = models.CharField()
    # TO DO: add categories
    users = models.ManyToManyField(
        to=User,
        through='UserItem'
        # null=True
    )

    def __str__(self):
        return self.name


class ShoppingListItem(models.Model):
    class Units(models.TextChoices):
        GRAM = 'gr', _('grams')
        KILOGRAM = 'kg', _('kilograms')
        LITER = 'l', _('liters')
        PIECE = 'pc', _('pieces')

    id = models.UUIDField(
        verbose_name='List ID',
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )
    list = models.ForeignKey(
        to=ShoppingList,
        blank=False,
        related_name='items',
        null=True,
        # TODO: specify on_delete logic
        on_delete=models.SET_NULL
    )
    item = models.ForeignKey(
        to=Item,
        on_delete=models.DO_NOTHING
    )
    amount = models.DecimalField(
        verbose_name='amount',
        max_digits=100,
        decimal_places=2,
        blank=True,
        null=True
    )
    unit = models.CharField(
        verbose_name='unit',
        max_length=3,
        choices=Units,
        blank=True
    )
    is_purchased = models.BooleanField(
        verbose_name='purchased'
    )
    notes = models.CharField(
        verbose_name='Notes',
        max_length=1000,
        blank=True
    )


class UserItem(models.Model):
    user = models.ForeignKey(
        to=User,
        on_delete=models.CASCADE
    )
    item = models.ForeignKey(
        to=Item,
        # technically we can have multiple users with same items
        # what change CASCADE to in this case?
        on_delete=models.CASCADE
    )


class ShoppingListUser(models.Model):
    id = models.UUIDField(
        verbose_name='List ID',
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )
    list = models.ForeignKey(
        to=ShoppingList,
        on_delete=models.CASCADE
    )
    # user-list must be a unique pair
    user = models.ForeignKey(
        to=User,
        on_delete=models.CASCADE
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['list', 'user'],
                name='unique_guest'
            )
        ]
