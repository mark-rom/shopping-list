from django.urls import include, path
from rest_framework.routers import DefaultRouter

from users import views

router = DefaultRouter()

router.register(r'users', views.UserViewSet)


urlpatterns = [
    path('auth/', include('djoser.urls.authtoken'))
]

urlpatterns += router.urls
