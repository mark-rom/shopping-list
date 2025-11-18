from djoser.views import UserViewSet as UserView
from rest_framework.mixins import CreateModelMixin
from rest_framework.viewsets import GenericViewSet

from users.models import User
from users.serializers import CreateUserSerializer


class CreateUserViewSet(CreateModelMixin, GenericViewSet):
    queryset = User.objects.all()
    serializer_class = CreateUserSerializer


class UserViewSet(UserView):
    pass
