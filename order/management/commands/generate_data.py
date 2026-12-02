from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from faker import Faker
import random
from decimal import Decimal

from order.models import Restaurant, Dish, Order, OrderItem, Profile


class Command(BaseCommand):
    help = 'Генерирует тестовые данные для проекта (по 1000 записей)'

    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])
        self.stdout.write("Начинаем генерацию данных...")
        
        clients = []
        couriers = []
        
        for i in range(5):
            username_c = f"client_{i}"
            user_c, created_c = User.objects.get_or_create(username=username_c)
            if created_c:
                user_c.set_password("password123")
                user_c.save()
            profile_c, _ = Profile.objects.get_or_create(user=user_c)
            profile_c.role = Profile.Role.CLIENT
            profile_c.save()
            clients.append(user_c)

            username_k = f"courier_{i}"
            user_k, created_k = User.objects.get_or_create(username=username_k)
            if created_k:
                user_k.set_password("password123")
                user_k.save()
            profile_k, _ = Profile.objects.get_or_create(user=user_k)
            profile_k.role = Profile.Role.COURIER
            profile_k.save()
            couriers.append(user_k)

        self.stdout.write(self.style.SUCCESS("Пользователи готовы."))

       
        restaurants = []
        cuisines = ['Русская', 'Итальянская', 'Японская', 'Китайская', 'Грузинская', 'Французская', 'Мексиканская', 'Индийская']
        
        for _ in range(1000):
            name = f"{fake.company()} {fake.company_suffix()}"
            address = fake.address().replace('\n', ', ')
            phone = fake.phone_number()
            
            restaurant, created = Restaurant.objects.get_or_create(
                name=name,
                defaults={
                    'address': address,
                    'phone': phone,
                    'rating': Decimal(random.uniform(1.0, 5.0)).quantize(Decimal('0.1')),
                    'cuisine_type': random.choice(cuisines),
                    'is_active': fake.boolean(chance_of_getting_true=90)
                }
            )
            restaurants.append(restaurant)

        self.stdout.write(self.style.SUCCESS("Рестораны готовы."))

        dishes = []
        categories = ['Салаты', 'Супы', 'Горячее', 'Десерты', 'Напитки', 'Закуски']
        
        dish_names = [
            "Салат Цезарь", "Борщ", "Пельмени", "Стейк Рибай", "Паста Карбонара",
            "Суши Филадельфия", "Пицца Маргарита", "Тирамису", "Крем-суп из грибов",
            "Куриный бульон", "Картофель фри", "Бургер с говядиной", "Чизкейк",
            "Мороженое", "Чай зеленый", "Кофе американо", "Свежевыжатый сок"
        ]
        
        for _ in range(1000):
            dish_name = f"{random.choice(dish_names)} по-{fake.word()}"
            description = fake.text(max_nb_chars=150)
            
            dish, created = Dish.objects.get_or_create(
                name=dish_name,
                restaurant=random.choice(restaurants),
                defaults={
                    'description': description,
                    'price': Decimal(random.uniform(150, 5000)).quantize(Decimal('0.01')),
                    'cooking_time': random.randint(5, 60),
                    'is_available': fake.boolean(chance_of_getting_true=85),
                    'category': random.choice(categories)
                }
            )
            dishes.append(dish)

        self.stdout.write(self.style.SUCCESS("Блюда готовы."))

        orders = []
        statuses = [s[0] for s in Order.StatusType.choices]
        payments = [p[0] for p in Order.PaymentMethod.choices]

        for _ in range(1000):
            order, created = Order.objects.get_or_create(
                delivery_address=fake.address().replace('\n', ', '),
                defaults={
                    'restaurant': random.choice(restaurants),
                    'courier': random.choice(couriers),
                    'customer': random.choice(clients),
                    'delivery_time': timezone.now() + timezone.timedelta(hours=random.randint(1, 48)),
                    'status': random.choice(statuses),
                    'total_amount': Decimal(random.uniform(500, 15000)).quantize(Decimal('0.01')),
                    'delivery_fee': Decimal(random.uniform(0, 500)).quantize(Decimal('0.01')),
                    'payment_method': random.choice(payments)
                }
            )
            orders.append(order)

        self.stdout.write(self.style.SUCCESS("Заказы готовы."))

        for _ in range(1000):
            order = random.choice(orders)
            restaurant_dishes = [d for d in dishes if d.restaurant_id == order.restaurant_id]
            if not restaurant_dishes:
                restaurant_dishes = dishes  
                
            dish = random.choice(restaurant_dishes)
            
            OrderItem.objects.get_or_create(
                order=order,
                dish=dish,
                defaults={
                    'quantity': random.randint(1, 3),
                    'price_at_order': dish.price
                }
            )

        self.stdout.write(self.style.SUCCESS('Успешно сгенерировано 1000 записей в каждой основной таблице!'))