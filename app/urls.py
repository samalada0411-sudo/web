"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from order import views

from rest_framework.routers import DefaultRouter
from order.api import (
    RestaurantViewset,
    DishViewset,
    OrderViewset,
    OrderItemViewset,
)

router = DefaultRouter()
router.register("restaurant", RestaurantViewset, basename="restaurant")
router.register("dishe", DishViewset, basename="dish")
router.register("order", OrderViewset, basename="order")
router.register("order-item", OrderItemViewset, basename="order-item")
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    
    path('', views.ShowOrderView.as_view()),
]
