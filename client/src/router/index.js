import RestaurantsView from '@/views/RestaurantsView.vue'
import DishesView from '@/views/DishesView.vue'
import OrdersView from '@/views/OrdersView.vue'
import OrderItemsView from '@/views/OrderItemsView.vue'
import ProfilesView from '@/views/ProfilesView.vue'
import LoginView from '@/views/LoginView.vue'
import CartView from '@/views/CartView.vue'
import TOTPPage from '@/views/TOTPPage.vue'
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
    {
        path: "/",
        redirect: "/restaurants"
    },
    {
        path: "/restaurants",
        component: RestaurantsView
    },
    {
        path: "/dishes",
        component: DishesView
    },
    {
        path: "/orders",
        component: OrdersView,
        meta: { requiresAuth: true} 
    },
    {
        path: "/order-items",
        component: OrderItemsView,
        meta: { requiresAuth: true}
    },
    {
        path: "/profiles",
        component: ProfilesView,
        meta: { requiresAuth: true}
    },
    { 
        path: '/login',
        component: LoginView 
    },
    { 
        path: '/cart', 
        component: CartView 
    },
    { 
        path: '/totp', 
        component: TOTPPage 
    },
  ],
})

export default router