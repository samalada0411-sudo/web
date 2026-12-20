from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from rest_framework.decorators import action
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework import mixins, viewsets
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db.models import Avg, Count, Sum, Max, Min
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import FileResponse
from docxtpl import DocxTemplate
from django.conf import settings
import time
import io
import datetime
import pyotp
from order.permissions import TotpRequired
from rest_framework.permissions import IsAuthenticated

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
            
            #для проверки totp
            totp_timeout = request.session.get('totp_timeout')
            totp_activated = request.session.get('totp_activated', False)
            if not totp_timeout or totp_timeout < time.time():
                totp_activated = False
            
            return Response({
                'is_authenticated': True,
                'id': request.user.id,
                'username': request.user.username,
                'role': request.user.profile.role if hasattr(request.user, 'profile') else None,
                'phone': request.user.profile.phone if hasattr(request.user, 'profile') else None,
                'totp_activated': totp_activated,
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
    
    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)
        url = k.provisioning_uri(name=self.request.user.username, issuer_name="Система заказов")
        return Response({"url": url})
    
    @action(detail=False, url_path="validate-totp", methods=["POST"])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()
        
        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()
        
        # Проверка, что totp_key не пустой
        if not self.request.user.profile.totp_key:
            return Response({'status': 'no_key'}, status=400)
        
        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)
        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"] = True
            request.session['totp_timeout'] = (datetime.datetime.now() + datetime.timedelta(seconds=30)).timestamp()
            return Response({'status': 'ok'})
        request.session["totp_activated"] = False
        return Response({'status': 'restricted'})
    
    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), TotpRequired()]
        return super().get_permissions()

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
    
    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), TotpRequired()]
        return super().get_permissions()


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
    
    @action(methods=['GET'], detail=False, url_path='generate-word')
    def generate_word(self, request, *args, **kwargs):
        path = settings.BASE_DIR / 'order' / 'templates' / 'order' / 'order_template.docx'
        doc = DocxTemplate(path)

        orders = self.get_queryset().select_related('restaurant', 'customer', 'courier')

        context = {
            "items": [
                {
                    "id": o.id,
                    "restaurant": o.restaurant.name if o.restaurant else '',
                    "customer": o.customer.username if o.customer else '',
                    "address": o.delivery_address,
                    "status": o.status,
                    "total": str(o.total_amount),
                }
                for o in orders
            ]
        }

        doc.render(context)

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        return FileResponse(
            buffer,
            as_attachment=True,
            filename="Заказы.docx"
        )
    
    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), TotpRequired()]
        return super().get_permissions()
    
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
    
    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), TotpRequired()]
        return super().get_permissions()