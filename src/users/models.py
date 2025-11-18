import uuid

from django.db import models
from django.contrib.auth import models as auth_models


class User(auth_models.AbstractUser):
    id = models.UUIDField(
        verbose_name='User ID',
        primary_key=True,
        editable=False,
        default=uuid.uuid4
    )
    username = models.CharField(
        verbose_name='Username',
        max_length=90,
        unique=True
    )
    email = models.EmailField(
        verbose_name='Email',
        unique=True
    )
    password = models.CharField(
        verbose_name='Password',
        null=False,
        blank=False,
        max_length=150
    )
    # role =
    created_at = models.DateTimeField(auto_now_add=True)
