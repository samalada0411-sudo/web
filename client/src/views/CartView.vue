<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { Notyf } from 'notyf'
import { useRouter } from 'vue-router'
import useCartStore from '@/stores/cartStore'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const { totpActivated } = storeToRefs(profileStore)
const notyf = new Notyf()
const cartStore = useCartStore()
const router = useRouter()
const address = ref('')

async function onCheckout() {
  if (!address.value) {
    alert('Введите адрес')
    return
    
  }

  // Создаём заказ
  const orderData = {
    restaurant_id: cartStore.items[0].dish.restaurant?.id || null,
    delivery_address: address.value,
    status: 'C',
    total_amount: cartStore.totalAmount,
    delivery_fee: 0,
    payment_method: 'CASH',
  }

  const r = await axios.post('/api/orders/', orderData)
  const orderId = r.data.id

  // Создаём позиции заказа
  for (const item of cartStore.items) {
    await axios.post('/api/order-items/', {
      order: orderId,
      dish_id: item.dish.id,
      quantity: item.quantity,
      price_at_order: item.dish.price,
    })
  }

  cartStore.clearCart()
  router.push('/orders')

  notyf.success({
    duration: 1500,
    message: 'Заказ успешно оформлен!',
    position: {
      x: 'right',
      y: 'top',
    },
  })
}
</script>

<template>
  <h1>Корзина</h1>

  <div v-if="cartStore.items.length === 0">
    Корзина пуста
  </div>

  <div v-else>
    <table class="table">
      <thead>
        <tr>
          <th>Блюдо</th>
          <th>Цена</th>
          <th>Кол-во</th>
          <th>Сумма</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in cartStore.items" :key="item.dish.id">
          <td>{{ item.dish.name }}</td>
          <td>{{ item.dish.price }}</td>
          <td>
            <input type="number" min="1" class="form-control" style="width: 80px;"
                   v-model.number="item.quantity" />
          </td>
          <td>{{ (item.dish.price * item.quantity).toFixed(2) }}</td>
          <td>
            <button class="btn btn-sm btn-danger" @click="cartStore.removeFromCart(item.dish.id)">×</button>
          </td>
        </tr>
      </tbody>
    </table>

    <p><strong>Итого:</strong> {{ cartStore.totalAmount.toFixed(2) }} ₽</p>

    <div class="mb-2">
      <label>Адрес доставки</label>
      <input type="text" class="form-control" v-model="address" />
    </div>

    <button class="btn btn-primary" v-if="totpActivated" @click="onCheckout">Оформить заказ</button>
  </div>
</template>