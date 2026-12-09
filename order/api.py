from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import mixins, viewsets
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db.models import Avg, Count, Sum, Max, Min
from rest_framework.decorators import action
from rest_framework.response import Response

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

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user:
            django_login(request, user)
            return Response({
                'success': True,
                'user_id': user.id,
                'username': user.username,
                'role': user.profile.role if hasattr(user, 'profile') else None
            }, status=200)
        
        return Response({'success': False, 'error': 'Неверный логин или пароль'}, status=403)

    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, request, *args, **kwargs):
        django_logout(request)
        return Response({'success': True})

    @action(detail=False, url_path="me", methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return Response({
                'is_authenticated': True,
                'id': request.user.id,
                'username': request.user.username,
                'role': request.user.profile.role if hasattr(request.user, 'profile') else None,
                'phone': request.user.profile.phone if hasattr(request.user, 'profile') else None,
            })
        return Response({'is_authenticated': False})
    
    @action(methods=['GET'], detail=False, url_path="stats", pagination_class=None)
    def get_stats(self, *args, **kwargs):
        stats = Profile.objects.aggregate(
            total_count=Count('id'),
            avg_rating=Avg('rating'),
            total_bonus=Sum('bonus_points')
        )
        roles_stats = Profile.objects.values('role').annotate(count=Count('id'))
        stats['roles'] = {item['role']: item['count'] for item in roles_stats}
        
        if stats['avg_rating']:
            stats['avg_rating'] = round(float(stats['avg_rating']), 2)
        return Response(stats)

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
    
    @action(methods=['GET'], detail=False, url_path="stats", pagination_class = None)
    def get_stats(self, *args, **kwargs):
        stats = Restaurant.objects.aggregate(
            total_count=Count('id'),
            avg_rating=Avg('rating'),
            max_rating=Max('rating'),
            min_rating=Min('rating')
        )
        
        if stats['avg_rating']:
            stats['avg_rating'] = round(float(stats['avg_rating']), 2)
            
        return Response(stats)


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
    
    @action(methods=['GET'], detail=False, url_path="stats", pagination_class = None)
    def get_stats(self, *args, **kwargs):
        stats = Dish.objects.aggregate(
            total_count=Count('id'),
            avg_price=Avg('price'),
            max_price=Max('price'),
            min_price=Min('price'),
            avg_cooking_time=Avg('cooking_time')
        )
        
        if stats['avg_price']:
            stats['avg_price'] = round(float(stats['avg_price']), 2)
        if stats['avg_cooking_time']:
            stats['avg_cooking_time'] = round(float(stats['avg_cooking_time']), 2)
            
        return Response(stats)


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
    
    @action(methods=['GET'], detail=False, url_path="stats", pagination_class = None)
    def get_stats(self, *args, **kwargs):
        stats = Order.objects.aggregate(
            total_count=Count('id'),
            total_revenue=Sum('total_amount'),
            avg_amount=Avg('total_amount'),
            max_amount=Max('total_amount'),
            min_amount=Min('total_amount')
        )
        
        if stats['total_revenue']:
            stats['total_revenue'] = round(float(stats['total_revenue']), 2)
        if stats['avg_amount']:
            stats['avg_amount'] = round(float(stats['avg_amount']), 2)
            
        return Response(stats)
    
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
    
    @action(methods=['GET'], detail=False, url_path="stats", pagination_class = None)
    def get_stats(self, *args, **kwargs):
        stats = OrderItem.objects.aggregate(
            total_count=Count('id'),
            total_quantity=Sum('quantity'),
            avg_price=Avg('price_at_order'),
            max_price=Max('price_at_order'),
            min_price=Min('price_at_order')
        )
        if stats['avg_price']:
            stats['avg_price'] = round(float(stats['avg_price']), 2)
        return Response(stats)