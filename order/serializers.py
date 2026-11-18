from rest_framework import serializers

from order.models import Restaurant, Dish, Order, OrderItem, Profile, Picture

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = [
            "id",
            "user",
            "role",
            "phone",
            "default_address",
            "vehicle_type",
            "rating",
            "hired_at",
            "bonus_points",
        ]

class PictureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Picture
        fields = ["id", "image"]

class RestaurantSerializer(serializers.ModelSerializer):
    images = PictureSerializer(many=True, read_only=True)
    images_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Picture.objects.all(), write_only=True, required=False, source='images'
    )
    
    class Meta:
        model = Restaurant
        fields = "__all__"


class DishSerializer(serializers.ModelSerializer):
    restaurant = RestaurantSerializer(read_only=True)
    restaurant_id = serializers.PrimaryKeyRelatedField(
        queryset=Restaurant.objects.all(),
        source="restaurant",
        write_only=True,
        required=False,
        allow_null=True,
    )
    
    class Meta:
        model = Dish
        fields = [
            "id",
            "name",
            "description",
            "price",
            "cooking_time",
            "is_available",
            "category",
            "image",
            "restaurant",
            "restaurant_id",
        ]


class OrderSerializer(serializers.ModelSerializer):
    restaurant = RestaurantSerializer(read_only=True)
    restaurant_id = serializers.PrimaryKeyRelatedField(
        queryset=Restaurant.objects.all(),
        source="restaurant",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Order
        fields = [
            "id",
            "restaurant",
            "restaurant_id",
            "courier",
            "customer",
            "delivery_address",
            "order_date",
            "delivery_time",
            "status",
            "total_amount",
            "delivery_fee",
            "payment_method",
        ]



class OrderItemSerializer(serializers.ModelSerializer):
    dish = DishSerializer(read_only=True)
    dish_id = serializers.PrimaryKeyRelatedField(
        queryset=Dish.objects.all(),
        source="dish",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "order",
            "dish",
            "dish_id",
            "quantity",
            "price_at_order",
        ]