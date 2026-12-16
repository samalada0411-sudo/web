<script setup>
import { ref, onBeforeMount, computed } from 'vue'
import axios from 'axios'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const { userRole } = storeToRefs(profileStore)
const loading = ref(true)

const orders = ref([])
const restaurants = ref([])
const orderToAdd = ref({})
const orderToEdit = ref({})
const orderStats = ref({})

const statuses = [
  { value: 'C', label: 'Создан' },
  { value: 'COOK', label: 'Готовится' },
  { value: 'DELING', label: 'Доставляется' },
  { value: 'DELED', label: 'Доставлен' },
  { value: 'CANCEL', label: 'Отменён' },
]
const paymentMethods = [
  { value: 'CASH', label: 'Наличные' },
  { value: 'CONLINE', label: 'Картой онлайн' },
  { value: 'CCOURIER', label: 'Картой курьеру' },
]

const filterStatuses = ref([])
const filterClients = ref([])
const filterRestaurants = ref([])

const uniqueStatuses = computed(() => [...new Set(orders.value.map(o => o.status))])
const uniqueClients = computed(() => [...new Set(orders.value.map(o => o.customer))])
const uniqueRestaurants = computed(() => [...new Set(orders.value.map(o => o.restaurant?.name).filter(Boolean))])

function toggleFilter(list, value) {
  const idx = list.indexOf(value)
  if (idx === -1) list.push(value)
  else list.splice(idx, 1)
}

const filteredOrders = computed(() => {
  return orders.value.filter(o => {
    const statusOk = filterStatuses.value.length === 0 || filterStatuses.value.includes(o.status)
    const clientOk = filterClients.value.length === 0 || filterClients.value.includes(o.customer)
    const restOk = filterRestaurants.value.length === 0 || filterRestaurants.value.includes(o.restaurant?.name)
    return statusOk && clientOk && restOk
  })
})

const page = ref(1)
const totalCount = ref(0)
const pageSize = 100
const pagesCount = computed(() => Math.ceil(totalCount.value / pageSize))

async function fetchOrders() {
  const r = await axios.get('/api/orders/', { params: { page: page.value } })
  const data = r.data.results || r.data
  orders.value = data.filter(o => o !== null && o !== undefined)
  totalCount.value = r.data.count
}

async function fetchRestaurants() {
  const r = await axios.get('/api/restaurants/')
  const data = r.data.results || r.data
  restaurants.value = data.filter(r => r !== null && r !== undefined)
}

async function fetchOrderStats() {
  const r = await axios.get('/api/orders/stats/')
  orderStats.value = r.data
  loading.value = false
}


async function onOrderAdd() {
  await axios.post('/api/orders/', {
    restaurant: orderToAdd.value.restaurant,
    customer: orderToAdd.value.customer,
    courier: orderToAdd.value.courier || null,
    delivery_address: orderToAdd.value.delivery_address,
    status: 'C',
    total_amount: orderToAdd.value.total_amount,
    delivery_fee: orderToAdd.value.delivery_fee,
    payment_method: orderToAdd.value.payment_method,
  })
  await fetchOrders()
  await fetchOrderStats()
  orderToAdd.value = {}
}

function onEditClick(order) {
  orderToEdit.value = {
    ...order,
    restaurant_id: order.restaurant ? order.restaurant.id : null,
  }
}

async function onOrderUpdate() {
  const id = orderToEdit.value.id

  const data = {
    status: orderToEdit.value.status,
  }

  if (userRole.value === 3) {
    data.restaurant_id = orderToEdit.value.restaurant_id
    data.customer = orderToEdit.value.customer
    data.courier = orderToEdit.value.courier
    data.delivery_address = orderToEdit.value.delivery_address
    data.total_amount = orderToEdit.value.total_amount
    data.delivery_fee = orderToEdit.value.delivery_fee
    data.payment_method = orderToEdit.value.payment_method
  }

  await axios.patch(`/api/orders/${id}/`, data)
  await fetchOrders()
  orderToEdit.value = {}
}

async function onRemoveClick(order) {
  await axios.delete(`/api/orders/${order.id}/`)
  await fetchOrders()
  await fetchOrderStats()
}

onBeforeMount(async () => {
  await fetchOrders()
  await fetchRestaurants()
  await fetchOrderStats()
})
</script>

<template>
  <h1>Заказы</h1>

  <div class="card mb-3 bg-light" v-if="!loading">
    <div class="card-body">
      <h5 class="card-title">Статистика по заказам</h5>
      <div class="row">
        <div class="col"><strong>Всего заказов:</strong> {{ orderStats.total_count || 0 }}</div>
        <div class="col"><strong>Общая выручка:</strong> {{ orderStats.total_revenue || 0 }} ₽</div>
        <div class="col"><strong>Средний чек:</strong> {{ orderStats.avg_amount || 0 }} ₽</div>
        <div class="col"><strong>Макс. заказ:</strong> {{ orderStats.max_amount || 0 }} ₽</div>
        <div class="col"><strong>Мин. заказ:</strong> {{ orderStats.min_amount || 0 }} ₽</div>
      </div>
    </div>
  </div>

  <a href="/api/orders/generate-word/">Скачать word</a>

  <form v-if="userRole === 3" @submit.prevent.stop="onOrderAdd" class="mb-4">
    <div class="row g-2">
      <div class="col">
        <select class="form-select" v-model="orderToAdd.restaurant" required>
          <option disabled value="">Ресторан</option>
          <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
        </select>
      </div>
      <div class="col">
        <input type="number" class="form-control" placeholder="ID клиента"
               v-model.number="orderToAdd.customer" required />
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Адрес доставки"
               v-model="orderToAdd.delivery_address" required />
      </div>
      <div class="col">
        <input type="number" step="0.01" class="form-control" placeholder="Сумма"
               v-model="orderToAdd.total_amount" required />
      </div>
      <div class="col">
        <input type="number" step="0.01" class="form-control" placeholder="Доставка"
               v-model="orderToAdd.delivery_fee" required />
      </div>
      <div class="col">
        <select class="form-select" v-model="orderToAdd.payment_method" required>
          <option disabled value="">Оплата</option>
          <option v-for="p in paymentMethods" :key="p.value" :value="p.value">{{ p.label }}</option>
        </select>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>

  <table class="table table-striped">
    <thead>
       <tr>
        <th>ID</th>
        <th>
            Ресторан
            <div class="dropdown d-inline-block ms-1">
            <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
            <ul class="dropdown-menu">
                <li v-for="r in uniqueRestaurants" :key="r" class="dropdown-item">
                <input type="checkbox" class="form-check-input me-1"
                        :checked="filterRestaurants.includes(r)"
                        @change="toggleFilter(filterRestaurants, r)" />
                {{ r }}
                </li>
            </ul>
            </div>
        </th>
        <th>
            Клиент
            <div class="dropdown d-inline-block ms-1">
            <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
            <ul class="dropdown-menu">
                <li v-for="c in uniqueClients" :key="c" class="dropdown-item">
                <input type="checkbox" class="form-check-input me-1"
                        :checked="filterClients.includes(c)"
                        @change="toggleFilter(filterClients, c)" />
                {{ c }}
                </li>
            </ul>
            </div>
        </th>
        <th>Адрес</th>
        <th>
            Статус
            <div class="dropdown d-inline-block ms-1">
            <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
            <ul class="dropdown-menu">
                <li v-for="s in uniqueStatuses" :key="s" class="dropdown-item">
                <input type="checkbox" class="form-check-input me-1"
                        :checked="filterStatuses.includes(s)"
                        @change="toggleFilter(filterStatuses, s)" />
                {{ s }}
                </li>
            </ul>
            </div>
        </th>
        <th>Сумма</th>
        <th></th>
        </tr>
    </thead>
    <tbody>
      <tr v-for="o in filteredOrders" :key="o.id">
        <td>{{ o.id }}</td>
        <td>{{ o.restaurant ? o.restaurant.name : '—' }}</td>
        <td>{{ o.customer }}</td>
        <td>{{ o.delivery_address }}</td>
        <td>{{ o.status }}</td>
        <td>{{ o.total_amount }}</td>
        <td>
            <button v-if="userRole === 3" class="btn btn-sm btn-warning me-1"
                    data-bs-toggle="modal" data-bs-target="#editOrderModal"
                    @click="onEditClick(o)">Изменить</button>
            <button v-if="userRole === 3" class="btn btn-sm btn-danger" @click="onRemoveClick(o)">Удалить</button>

            <button v-if="userRole === 2" class="btn btn-sm btn-primary"
                    data-bs-toggle="modal" data-bs-target="#editOrderModal"
                    @click="onEditClick(o)">Изменить статус</button>
        </td>
      </tr>
    </tbody>
  </table>

  <nav v-if="pagesCount > 1">
  <ul class="pagination justify-content-center">
    <li class="page-item" :class="{ disabled: page === 1 }">
      <button class="page-link" @click="page--; fetchOrders()">Назад</button>
    </li>
    <li v-for="p in pagesCount" :key="p" class="page-item" :class="{ active: page === p }">
      <button class="page-link" @click="page = p; fetchOrders()">{{ p }}</button>
    </li>
    <li class="page-item" :class="{ disabled: page === pagesCount }">
      <button class="page-link" @click="page++; fetchOrders()">Вперед</button>
    </li>
  </ul>
</nav>

  <div class="modal fade" id="editOrderModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">Редактирование заказа</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        <template v-if="userRole === 3">
          <div class="mb-2">
            <label>Ресторан</label>
            <select class="form-select" v-model="orderToEdit.restaurant_id">
              <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
            </select>
          </div>
          <div class="mb-2">
            <label>Клиент (ID)</label>
            <input type="number" class="form-control" v-model="orderToEdit.customer" />
          </div>
          <div class="mb-2">
            <label>Курьер (ID)</label>
            <input type="number" class="form-control" v-model="orderToEdit.courier" />
          </div>
          <div class="mb-2">
            <label>Адрес доставки</label>
            <input type="text" class="form-control" v-model="orderToEdit.delivery_address" />
          </div>
          <div class="mb-2">
            <label>Сумма заказа</label>
            <input type="number" step="0.01" class="form-control" v-model="orderToEdit.total_amount" />
          </div>
          <div class="mb-2">
            <label>Стоимость доставки</label>
            <input type="number" step="0.01" class="form-control" v-model="orderToEdit.delivery_fee" />
          </div>
          <div class="mb-2">
            <label>Способ оплаты</label>
            <select class="form-select" v-model="orderToEdit.payment_method">
              <option v-for="p in paymentMethods" :key="p.value" :value="p.value">{{ p.label }}</option>
            </select>
          </div>
        </template>

        <div class="mb-2">
          <label>Статус</label>
          <select class="form-select" v-model="orderToEdit.status">
            <option v-for="s in statuses" :key="s.value" :value="s.value">{{ s.label }}</option>
          </select>
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn btn-primary" data-bs-dismiss="modal" @click="onOrderUpdate">Сохранить</button>
      </div>
    </div>
  </div>
</div>
</template>

<style scoped>
</style>