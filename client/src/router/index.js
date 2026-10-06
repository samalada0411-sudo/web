import { createRouter, createWebHistory } from 'vue-router'

import RestaurantsView from '../views/RestaurantsView.vue'
import DishesView from '../views/DishesView.vue'
import OrdersView from '../views/OrdersView.vue'
import OrderItemsView from '../views/OrderItemsView.vue'
import ProfilesView from '../views/ProfilesView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/restaurants' },
    { path: '/restaurants', name: 'restaurants', component: RestaurantsView },
    { path: '/dishes', name: 'dishes', component: DishesView },
    { path: '/orders', name: 'orders', component: OrdersView },
    { path: '/order-items', name: 'order-items', component: OrderItemsView },
    { path: '/profiles', name: 'profiles', component: ProfilesView },
  ],
})

export default router