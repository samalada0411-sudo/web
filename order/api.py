from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from order.models import Restaurant, Dish, Order, OrderItem, Profile, Picture
from order.serializers import (
    RestaurantSerializer,
    DishSerializer,
    OrderSerializer,
    OrderItemSerializer,
    ProfileSerializer,
    PictureSerializer,
)

class ProfileViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer

class PictureViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Picture.objects.all()
    serializer_class = PictureSerializer
    parser_classes = (MultiPartParser, FormParser)

class RestaurantViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Restaurant.objects.all()
    serializer_class = RestaurantSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)


class DishViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Dish.objects.all()
    serializer_class = DishSerializer


class OrderViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if user.is_superuser:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(customer_id=user_id)
            return qs

        if not user.is_authenticated:
            return qs.none()

        if hasattr(user, 'profile') and user.profile.role == Profile.Role.COURIER:
            return qs.filter(courier=user)

        return qs.filter(customer=user)
    
    


class OrderItemViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer