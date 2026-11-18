from django.contrib import admin
from django.utils.html import format_html
from order.models import Restaurant, Dish, Order, OrderItem, Profile, Picture

@admin.register(Picture)
class PictureAdmin(admin.ModelAdmin):
    list_display = ("id", "image")
    
@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "address", "phone", "rating", "cuisine_type", "is_active")

@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "restaurant", "price", "preview", "is_available", "category")
    readonly_fields = ("preview",)

    @admin.display(description="Превью")
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="80" height="80" style="object-fit: cover;" />', obj.image.url)
        return "—"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "restaurant", "status", "total_amount", "order_date")


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "dish", "quantity", "price_at_order")
    
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "role", "phone", "rating", "bonus_points")
    list_filter = ("role",)
    search_fields = ("user__username", "user__first_name", "phone")