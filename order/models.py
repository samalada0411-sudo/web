from django.db import models

# Create your models here.
class Order(models.Model):
    restaurant = models.ForeignKey("Order.Restaurant", on_delete=models.CASCADE, null=True)
    courier = models.ForeignKey("Order.Courier", on_delete=models.CASCADE, null=True)
    customer_name = models.TextField()
    customer_phone = models.TextField()
    delivery_address = models.TextField()
    order_date = models.DateTimeField(auto_now_add=True)
    delivery_time = models.DateTimeField()
    class StatusType(models.TextChoices):
        CREATED = 'C', 'Создан'
        COOKING = 'COOK', 'Готовится' 
        DELIVERING = 'DELING', 'Доставляется'
        DELIVERED = 'DELED', 'Доставлен'
        CANCELLED = 'CANCEL', 'Отменен'
    status = models.TextField(choices=Order.StatusType)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2)
    class PaymentMethod (models.TextChoices):
        CASH = 'CASH', 'Наличные'
        CARD_ONLINE = 'CONLINE', 'Картой онлайн'
        CARD_COURIER = 'CCOURIER', 'Картой курьеру'
    payment_method = models.TextField(choices = Order.PaymentMethod)

    class Restaurant(models.Model):
        name = models.TextField()
        address = models.TextField()
        phone = models.TextField()
        rating = models.DecimalField(max_digits=2, decimal_places=1, default=0.0)
        cuisine_type = models.TextField()
        is_active = models.BooleanField(default=True)
        created_at = models.DateTimeField(auto_now_add=True)

    class Dish(models.Model):
        restaurant = models.ForeignKey("Order.Restaurant", on_delete=models.CASCADE, null=True)
        name = models.TextField()
        description = models.TextField()
        price = models.DecimalField(max_digits=10, decimal_places=2)
        cooking_time = models.IntegerField()
        is_available = models.BooleanField(default=True)
        category = models.TextField()

    class Courier(models.Model):
        full_name = models.TextField()
        phone = models.TextField(unique=True)
        vehicle_type = models.TextField()
        class StatusType(models.TextChoices):
            FREE = 'FREE', 'Свободен'
            BUSY = 'BUSY', 'Занят'
            OFFLINE = 'OFFLINE', 'Не в сети'
        status = models.TextField(choices=StatusType, default=StatusType.FREE)
        rating = models.DecimalField(max_digits=2, decimal_places=1, default=5.0)
        hired_at = models.DateField()

    class OrderItem(models.Model):
        order = models.ForeignKey("Order.Order", on_delete=models.CASCADE, null=True)
        dish = models.ForeignKey("Order.Dish", on_delete=models.CASCADE, null=True)
        quantity = models.IntegerField(default=1)
        price_at_order = models.DecimalField(max_digits=10, decimal_places=2)