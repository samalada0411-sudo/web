from django.test import TestCase
from rest_framework.test import APIClient
from model_bakery import baker

from django.contrib.auth.models import User
from order.models import Restaurant, Dish, Order, OrderItem, Profile


class RestaurantViewsetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        restaurant = baker.make("order.Restaurant")

        r = self.client.get("/api/restaurants/")
        data = r.json()

        assert r.status_code == 200
        assert len(data) == 1
        assert restaurant.name == data[0]["name"]
        assert restaurant.id == data[0]["id"]

    def test_create_restaurant(self):
        r = self.client.post(
            "/api/restaurants/",
            {
                "name": "Суши Wok",
                "address": "ул. Ленина, 1",
                "phone": "88005553535",
                "rating": "4.5",
                "cuisine_type": "японская",
                "is_active": True,
            },
        )

        assert r.status_code == 201

        new_id = r.json()["id"]
        restaurants = Restaurant.objects.all()

        assert len(restaurants) == 1
        new_restaurant = Restaurant.objects.filter(id=new_id).first()
        assert new_restaurant.name == "Суши Wok"

    def test_update_restaurant(self):
        restaurants = baker.make("order.Restaurant", _quantity=3)
        restaurant: Restaurant = restaurants[0]

        r = self.client.get(f"/api/restaurants/{restaurant.id}/")
        data = r.json()
        assert data["name"] == restaurant.name

        r = self.client.put(
            f"/api/restaurants/{restaurant.id}/",
            {
                "name": "Новое имя",
                "address": restaurant.address,
                "phone": restaurant.phone,
                "rating": str(restaurant.rating),
                "cuisine_type": restaurant.cuisine_type,
                "is_active": restaurant.is_active,
            },
        )
        assert r.status_code == 200

        r = self.client.get(f"/api/restaurants/{restaurant.id}/")
        data = r.json()
        assert data["name"] == "Новое имя"

        restaurant.refresh_from_db()
        assert data["name"] == restaurant.name

    def test_delete_restaurant(self):
        restaurants = baker.make("order.Restaurant", _quantity=3)
        restaurant: Restaurant = restaurants[0]

        count_before = Restaurant.objects.count()
        assert count_before == 3

        r = self.client.delete(f"/api/restaurants/{restaurant.id}/")
        assert r.status_code == 204

        count_after = Restaurant.objects.count()
        assert count_after == 2

        r = self.client.get("/api/restaurants/")
        data = r.json()
        ids = [item["id"] for item in data]
        assert restaurant.id not in ids


class DishViewsetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        restaurant = baker.make("order.Restaurant")
        dish = baker.make("order.Dish", restaurant=restaurant)

        r = self.client.get("/api/dishes/")
        data = r.json()

        assert r.status_code == 200
        assert len(data) == 1
        assert dish.name == data[0]["name"]
        assert dish.id == data[0]["id"]

    def test_create_dish(self):
        restaurant = baker.make("order.Restaurant")

        r = self.client.post(
            "/api/dishes/",
            {
                "restaurant_id": restaurant.id,
                "name": "Филадельфия",
                "description": "Лосось, сливочный сыр",
                "price": "590.00",
                "cooking_time": 15,
                "is_available": True,
                "category": "Роллы",
            },
        )

        assert r.status_code == 201

        new_id = r.json()["id"]
        dishes = Dish.objects.all()

        assert len(dishes) == 1
        new_dish = Dish.objects.filter(id=new_id).first()
        assert new_dish.name == "Филадельфия"
        assert new_dish.restaurant == restaurant

    def test_update_dish(self):
        restaurant = baker.make("order.Restaurant")
        dishes = baker.make("order.Dish", restaurant=restaurant, _quantity=3)
        dish: Dish = dishes[0]

        r = self.client.get(f"/api/dishes/{dish.id}/")
        data = r.json()
        assert data["name"] == dish.name

        r = self.client.patch(
            f"/api/dishes/{dish.id}/",
            {
                "name": "Новое название блюда",
            },
        )
        assert r.status_code == 200

        r = self.client.get(f"/api/dishes/{dish.id}/")
        data = r.json()
        assert data["name"] == "Новое название блюда"

        dish.refresh_from_db()
        assert data["name"] == dish.name

    def test_delete_dish(self):
        restaurant = baker.make("order.Restaurant")
        dishes = baker.make("order.Dish", restaurant=restaurant, _quantity=3)
        dish: Dish = dishes[0]

        count_before = Dish.objects.count()
        assert count_before == 3

        r = self.client.delete(f"/api/dishes/{dish.id}/")
        assert r.status_code == 204

        count_after = Dish.objects.count()
        assert count_after == 2

        r = self.client.get("/api/dishes/")
        data = r.json()
        ids = [item["id"] for item in data]
        assert dish.id not in ids


class OrderViewsetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        restaurant = baker.make("order.Restaurant")
        customer = baker.make("auth.User")
        courier = baker.make("auth.User")

        order = baker.make(
            "order.Order",
            restaurant=restaurant,
            customer=customer,
            courier=courier,
        )

        r = self.client.get("/api/orders/")
        data = r.json()

        assert r.status_code == 200
        assert len(data) == 1
        assert order.id == data[0]["id"]

    def test_create_order(self):
        restaurant = baker.make("order.Restaurant")
        customer = baker.make("auth.User")
        courier = baker.make("auth.User")

        r = self.client.post(
            "/api/orders/",
            {
                "restaurant": restaurant.id,
                "customer": customer.id,
                "courier": courier.id,
                "delivery_address": "ул. Пушкина, 10",
                "status": "C",
                "total_amount": "1500.00",
                "delivery_fee": "200.00",
                "payment_method": "CASH",
            },
        )

        assert r.status_code == 201

        new_id = r.json()["id"]
        orders = Order.objects.all()

        assert len(orders) == 1
        new_order = Order.objects.filter(id=new_id).first()
        assert new_order.delivery_address == "ул. Пушкина, 10"

    def test_update_order(self):
        orders = baker.make(
            "order.Order",
            _quantity=3,
            restaurant=baker.make("order.Restaurant"),
            customer=baker.make("auth.User"),
            courier=baker.make("auth.User"),
        )
        order: Order = orders[0]

        r = self.client.patch(
            f"/api/orders/{order.id}/",
            {
                "status": "DELED",
            },
        )
        assert r.status_code == 200

        r = self.client.get(f"/api/orders/{order.id}/")
        data = r.json()
        assert data["status"] == "DELED"

        order.refresh_from_db()
        assert order.status == "DELED"

    def test_delete_order(self):
        orders = baker.make(
            "order.Order",
            _quantity=3,
            restaurant=baker.make("order.Restaurant"),
            customer=baker.make("auth.User"),
            courier=baker.make("auth.User"),
        )
        order: Order = orders[0]

        count_before = Order.objects.count()
        assert count_before == 3

        r = self.client.delete(f"/api/orders/{order.id}/")
        assert r.status_code == 204

        count_after = Order.objects.count()
        assert count_after == 2


class OrderItemViewsetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        restaurant = baker.make("order.Restaurant")
        dish = baker.make("order.Dish", restaurant=restaurant)
        order = baker.make(
            "order.Order",
            restaurant=restaurant,
            customer=baker.make("auth.User"),
        )
        item = baker.make("order.OrderItem", order=order, dish=dish)

        r = self.client.get("/api/order-items/")
        data = r.json()

        assert r.status_code == 200
        assert len(data) == 1
        assert item.id == data[0]["id"]

    def test_create_order_item(self):
        restaurant = baker.make("order.Restaurant")
        dish = baker.make("order.Dish", restaurant=restaurant)
        order = baker.make(
            "order.Order",
            restaurant=restaurant,
            customer=baker.make("auth.User"),
        )

        r = self.client.post(
            "/api/order-items/",
            {
                "order": order.id,
                "dish_id": dish.id,
                "quantity": 2,
                "price_at_order": "590.00",
            },
        )

        assert r.status_code == 201

        new_id = r.json()["id"]
        new_item = OrderItem.objects.filter(id=new_id).first()
        assert new_item.quantity == 2
        assert new_item.dish == dish

    def test_update_order_item(self):
        restaurant = baker.make("order.Restaurant")
        dish = baker.make("order.Dish", restaurant=restaurant)
        order = baker.make(
            "order.Order",
            restaurant=restaurant,
            customer=baker.make("auth.User"),
        )
        items = baker.make("order.OrderItem", order=order, dish=dish, _quantity=3)
        item: OrderItem = items[0]

        r = self.client.patch(
            f"/api/order-items/{item.id}/",
            {
                "quantity": 5,
            },
        )
        assert r.status_code == 200

        item.refresh_from_db()
        assert item.quantity == 5

    def test_delete_order_item(self):
        restaurant = baker.make("order.Restaurant")
        dish = baker.make("order.Dish", restaurant=restaurant)
        order = baker.make(
            "order.Order",
            restaurant=restaurant,
            customer=baker.make("auth.User"),
        )
        items = baker.make("order.OrderItem", order=order, dish=dish, _quantity=3)
        item: OrderItem = items[0]

        count_before = OrderItem.objects.count()
        assert count_before == 3

        r = self.client.delete(f"/api/order-items/{item.id}/")
        assert r.status_code == 204

        count_after = OrderItem.objects.count()
        assert count_after == 2


class ProfileViewsetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        user = baker.make("auth.User")
        profile = Profile.objects.get(user=user)

        r = self.client.get("/api/profiles/")
        data = r.json()

        assert r.status_code == 200
        assert len(data) == 1
        assert profile.id == data[0]["id"]

    def test_create_profile(self):
        user = baker.make("auth.User")
        # сигнал уже создал Profile для user.
        # Удалим его, чтобы проверить создание через API.
        Profile.objects.filter(user=user).delete()

        r = self.client.post(
            "/api/profiles/",
            {
                "user": user.id,
                "role": 2,  # 2 = COURIER
                "phone": "89991234567",
                "vehicle_type": "автомобиль",
                "rating": "4.5",
                "hired_at": "2025-01-15",
                "bonus_points": 0,
            },
        )

        assert r.status_code == 201

        new_id = r.json()["id"]
        new_profile = Profile.objects.filter(id=new_id).first()
        assert new_profile.role == 2
        assert new_profile.phone == "89991234567"

    def test_update_profile(self):
        user = baker.make("auth.User")
        profile = Profile.objects.get(user=user)

        r = self.client.patch(
            f"/api/profiles/{profile.id}/",
            {
                "role": 1,  # 1 = CLIENT
                "bonus_points": 500,
            },
        )
        assert r.status_code == 200

        profile.refresh_from_db()
        assert profile.role == 1
        assert profile.bonus_points == 500

    def test_delete_profile(self):
        users = baker.make("auth.User", _quantity=3)
        profiles = Profile.objects.all()
        assert profiles.count() == 3

        profile = profiles.first()

        r = self.client.delete(f"/api/profiles/{profile.id}/")
        assert r.status_code == 204

        assert Profile.objects.count() == 2
