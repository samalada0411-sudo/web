<script setup>
import { ref, onBeforeMount, computed  } from 'vue'
import axios from 'axios'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const { userRole } = storeToRefs(profileStore)
const loading = ref(true)

const items = ref([])
const dishes = ref([])
const orders = ref([])
const itemToAdd = ref({})
const itemToEdit = ref({})
const itemStats = ref({})

const page = ref(1)
const totalCount = ref(0)
const pageSize = 100
const pagesCount = computed(() => Math.ceil(totalCount.value / pageSize))

const filterOrders = ref([])
const filterDishes = ref([])

const uniqueOrders = computed(() => [...new Set(items.value.map(i => i.order))])
const uniqueDishes = computed(() => [...new Set(items.value.map(i => i.dish?.name).filter(Boolean))])

function toggleFilter(list, value) {
  const idx = list.indexOf(value)
  if (idx === -1) list.push(value)
  else list.splice(idx, 1)
}

const filteredItems = computed(() => {
  return items.value.filter(i => {
    const orderOk = filterOrders.value.length === 0 || filterOrders.value.includes(i.order)
    const dishOk = filterDishes.value.length === 0 || (i.dish && filterDishes.value.includes(i.dish.name))
    return orderOk && dishOk
  })
})

async function fetchItems() {
  const r = await axios.get('/api/order-items/', {
    params: { page: page.value }
  })
  items.value = r.data.results
  totalCount.value = r.data.count
}

async function fetchDishes() {
  const r = await axios.get('/api/dishes/')
  const data = r.data.results || r.data
  dishes.value = data.filter(d => d !== null && d !== undefined) 
}

async function fetchOrders() {
  const r = await axios.get('/api/orders/')
  const data = r.data.results || r.data
  orders.value = data.filter(o => o !== null && o !== undefined)
}

async function fetchItemStats() {
  const r = await axios.get('/api/order-items/stats/')
  itemStats.value = r.data
  loading.value = false
}

async function onItemAdd() {
  await axios.post('/api/order-items/', {
    order: itemToAdd.value.order,
    dish_id: itemToAdd.value.dish_id,
    quantity: Number(itemToAdd.value.quantity) || 1,
    price_at_order: itemToAdd.value.price_at_order,
  })
  await fetchItems()
  await fetchItemStats()
  itemToAdd.value = {}
}

function onEditClick(item) {
  itemToEdit.value = {
    ...item,
    dish_id: item.dish ? item.dish.id : null,
  }
}

async function onItemUpdate() {
  const id = itemToEdit.value.id
  await axios.patch(`/api/order-items/${id}/`, {
    quantity: Number(itemToEdit.value.quantity) || 1,
  })
  await fetchItems()
  await fetchItemStats()
  itemToEdit.value = {}
}

async function onRemoveClick(item) {
  await axios.delete(`/api/order-items/${item.id}/`)
  await fetchItems()
  await fetchItemStats()
}

onBeforeMount(async () => {
  await fetchItems()
  await fetchDishes()
  await fetchOrders()
  await fetchItemStats()
})
</script>

<template>
  <h1>Позиции заказов</h1>

  <div class="card mb-3 bg-light" v-if="!loading">
    <div class="card-body">
      <h5 class="card-title">Статистика по позициям</h5>
      <div class="row">
        <div class="col"><strong>Всего позиций:</strong> {{ itemStats.total_count || 0 }}</div>
        <div class="col"><strong>Общее кол-во:</strong> {{ itemStats.total_quantity || 0 }}</div>
        <div class="col"><strong>Средняя цена:</strong> {{ itemStats.avg_price || 0 }} ₽</div>
        <div class="col"><strong>Макс. цена:</strong> {{ itemStats.max_price || 0 }} ₽</div>
        <div class="col"><strong>Мин. цена:</strong> {{ itemStats.min_price || 0 }} ₽</div>
      </div>
    </div>
  </div>
  
  <form v-if="userRole === 3" @submit.prevent.stop="onItemAdd" class="mb-4">
    <div class="row g-2">
      <div class="col">
        <select class="form-select" v-model="itemToAdd.order" required>
          <option disabled value="">Заказ</option>
          <option v-for="o in orders" :key="o.id" :value="o.id">Заказ #{{ o.id }}</option>
        </select>
      </div>
      <div class="col">
        <select class="form-select" v-model="itemToAdd.dish_id" required>
          <option disabled value="">Блюдо</option>
          <option v-for="d in dishes" :key="d.id" :value="d.id">{{ d.name }}</option>
        </select>
      </div>
      <div class="col">
        <input type="number" class="form-control" placeholder="Кол-во"
               v-model="itemToAdd.quantity" required />
      </div>
      <div class="col">
        <input type="number" step="0.01" class="form-control" placeholder="Цена"
               v-model="itemToAdd.price_at_order" required />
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
            Заказ
            <div class="dropdown d-inline-block ms-1">
                <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
                <ul class="dropdown-menu">
                <li v-for="o in uniqueOrders" :key="o" class="dropdown-item">
                    <input type="checkbox" class="form-check-input me-1"
                        :checked="filterOrders.includes(o)"
                        @change="toggleFilter(filterOrders, o)" />
                    Заказ #{{ o }}
                </li>
                </ul>
            </div>
            </th>
            <th>
            Блюдо
            <div class="dropdown d-inline-block ms-1">
                <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
                <ul class="dropdown-menu">
                <li v-for="d in uniqueDishes" :key="d" class="dropdown-item">
                    <input type="checkbox" class="form-check-input me-1"
                        :checked="filterDishes.includes(d)"
                        @change="toggleFilter(filterDishes, d)" />
                    {{ d }}
                </li>
                </ul>
            </div>
            </th>
            <th>Кол-во</th>
            <th>Цена</th>
            <th></th>
        </tr>
    </thead>
    <tbody>
      <tr v-for="i in filteredItems" :key="i.id">
        <td>{{ i.id }}</td>
        <td>#{{ i.order }}</td>
        <td>{{ i.dish ? i.dish.name : '—' }}</td>
        <td>{{ i.quantity }}</td>
        <td>{{ i.price_at_order }}</td>
        <td>
          <button v-if="userRole === 3" class="btn btn-sm btn-warning me-1"
                  data-bs-toggle="modal" data-bs-target="#editItemModal"
                  @click="onEditClick(i)">Изменить</button>
          <button v-if="userRole === 3" class="btn btn-sm btn-danger" @click="onRemoveClick(i)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

  <nav v-if="pagesCount > 1">
  <ul class="pagination justify-content-center">
    <li class="page-item" :class="{ disabled: page === 1 }">
      <button class="page-link" @click="page--; fetchItems()">Назад</button>
    </li>
    <li v-for="p in pagesCount" :key="p" class="page-item" :class="{ active: page === p }">
      <button class="page-link" @click="page = p; fetchItems()">{{ p }}</button>
    </li>
    <li class="page-item" :class="{ disabled: page === pagesCount }">
      <button class="page-link" @click="page++; fetchItems()">Вперед</button>
    </li>
  </ul>
</nav>

  <div class="modal fade" id="editItemModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактирование позиции</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="mb-2">
            <label>Количество</label>
            <input type="number" class="form-control" v-model="itemToEdit.quantity" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-primary" data-bs-dismiss="modal" @click="onItemUpdate">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>