from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

class Profile(models.Model):
    class Role(models.IntegerChoices):
        UNDEFINED = 0, "Не определена"
        CLIENT = 1, "Клиент"
        COURIER = 2, "Курьер"
        ADMIN = 3, "Администратор"

    user = models.OneToOneField(
        "auth.User",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Пользователь",
    )
    role = models.IntegerField(
        "Роль",
        choices=Role,
        default=Role.UNDEFINED,
    )
    phone = models.TextField("Телефон", null=True, blank=True)
    default_address = models.TextField("Адрес по умолчанию", null=True, blank=True)

    # Поля для курьера
    vehicle_type = models.TextField("Тип транспорта", null=True, blank=True)
    rating = models.DecimalField(
        "Рейтинг",
        max_digits=2,
        decimal_places=1,
        null=True,
        blank=True,
    )
    hired_at = models.DateField("Дата найма", null=True, blank=True)

    bonus_points = models.IntegerField("Бонусные баллы", default=0)
    
    totp_key = models.TextField("TOTP ключ", null=True, blank=True)

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        if self.user:
            return f"{self.user.username} ({self.get_role_display()})"
        return f"Профиль #{self.id}"

@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
    if created:
        Profile.objects.create(user=instance, role=Profile.Role.UNDEFINED)

class Picture(models.Model):
    image = models.ImageField("Изображение", upload_to="pictures")

    class Meta:
        verbose_name = "Изображение"
        verbose_name_plural = "Изображения"

    def __str__(self):
        return f"Изображение #{self.id}"
    
    
class Restaurant(models.Model):
    name = models.TextField("Название ресторана")
    address = models.TextField("Адрес")
    phone = models.TextField("Телефон")
    rating = models.DecimalField("Рейтинг", max_digits=2, decimal_places=1, default=0.0)
    cuisine_type = models.TextField("Тип кухни")
    is_active = models.BooleanField("Работает сейчас", default=True)
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)
    image = models.ImageField("Главная Картинка", null=True, blank=True, upload_to="restaurant")
    images = models.ManyToManyField(
        Picture,
        blank=True,
        related_name="restaurants",
        verbose_name="Альбом",
    )

    class Meta:
        verbose_name = "Ресторан"
        verbose_name_plural = "Рестораны"

    def __str__(self):
        return self.name

class Dish(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        null=True,
        verbose_name="Ресторан",
    )
    name = models.TextField("Название блюда")
    description = models.TextField("Описание")
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    cooking_time = models.IntegerField("Время приготовления (мин)")
    is_available = models.BooleanField("Доступно", default=True)
    category = models.TextField("Категория")
    image = models.ImageField("Картинка", null=True, blank=True, upload_to="dish")

    class Meta:
        verbose_name = "Блюдо"
        verbose_name_plural = "Блюда"
    
    def __str__(self):
        return self.name


class Order(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        null=True,
        verbose_name="Ресторан",
    )
    courier = models.ForeignKey(
        "auth.User",
        on_delete=models.CASCADE,
        null=True,
        verbose_name="Курьер",
        related_name="orders_as_courier",
    )
    customer = models.ForeignKey(
        "auth.User",
        on_delete=models.CASCADE,
        null=True,
        verbose_name="Клиент",
        related_name="orders_as_customer",
    )
    delivery_address = models.TextField("Адрес доставки")
    order_date = models.DateTimeField("Дата заказа", auto_now_add=True)
    delivery_time = models.DateTimeField("Время доставки", null=True, blank=True)

    class StatusType(models.TextChoices):
        CREATED = "C", "Создан"
        COOKING = "COOK", "Готовится"
        DELIVERING = "DELING", "Доставляется"
        DELIVERED = "DELED", "Доставлен"
        CANCELLED = "CANCEL", "Отменен"

    status = models.TextField(
        "Статус", choices=StatusType, default=StatusType.CREATED
    )
    total_amount = models.DecimalField("Сумма заказа", max_digits=10, decimal_places=2)
    delivery_fee = models.DecimalField("Стоимость доставки", max_digits=10, decimal_places=2)

    class PaymentMethod(models.TextChoices):
        CASH = "CASH", "Наличные"
        CARD_ONLINE = "CONLINE", "Картой онлайн"
        CARD_COURIER = "CCOURIER", "Картой курьеру"

    payment_method = models.TextField("Способ оплаты", choices=PaymentMethod)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
    
    def __str__(self):
        return f"Заказ #{self.id} — {self.customer}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        null=True,
        verbose_name="Заказ",
    )
    dish = models.ForeignKey(
        Dish,
        on_delete=models.CASCADE,
        null=True,
        verbose_name="Блюдо",
    )
    quantity = models.IntegerField("Количество", default=1)
    price_at_order = models.DecimalField("Цена на момент заказа", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"
    
    def __str__(self):
        return f"{self.dish} x{self.quantity}"
