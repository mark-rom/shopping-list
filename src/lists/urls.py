from django.urls import include, path
from rest_framework.routers import DefaultRouter

from lists import views

router = DefaultRouter()

router.register(r'lists', views.ShoppingListViewSet, basename='ShoppingList')

urlpatterns = []

urlpatterns += router.urls
