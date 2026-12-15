import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const useCartStore = defineStore('CartStore', () => {
  const items = ref([])

  // Общая сумма
  const totalAmount = computed(() => {
    return items.value.reduce((sum, i) => sum + Number(i.dish.price) * i.quantity, 0)
  })

  // Добавить блюдо в корзину
  function addToCart(dish) {
    const existing = items.value.find(i => i.dish.id === dish.id)
    if (existing) {
      existing.quantity++
    } else {
      items.value.push({ dish, quantity: 1 })
    }
  }

  // Удалить позицию
  function removeFromCart(dishId) {
    items.value = items.value.filter(i => i.dish.id !== dishId)
  }

  // Очистить корзину
  function clearCart() {
    items.value = []
  }

  return { items, totalAmount, addToCart, removeFromCart, clearCart }
})

export default useCartStore