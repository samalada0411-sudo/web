<script setup>
import { ref, onBeforeMount } from 'vue'
import axios from 'axios'


const items = ref([])
const dishes = ref([])
const orders = ref([])
const itemToAdd = ref({})
const itemToEdit = ref({})

onBeforeMount(() => {
  
})

async function fetchItems() {
  const r = await axios.get('/api/order-items/')
  items.value = r.data
}
async function fetchDishes() {
  const r = await axios.get('/api/dishes/')
  dishes.value = r.data
}
async function fetchOrders() {
  const r = await axios.get('/api/orders/')
  orders.value = r.data
}

async function onItemAdd() {
  await axios.post('/api/order-items/', {
    order: itemToAdd.value.order,
    dish_id: itemToAdd.value.dish_id,
    quantity: Number(itemToAdd.value.quantity) || 1,
    price_at_order: itemToAdd.value.price_at_order,
  })
  await fetchItems()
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
  itemToEdit.value = {}
}

async function onRemoveClick(item) {
  await axios.delete(`/api/order-items/${item.id}/`)
  await fetchItems()
}

onBeforeMount(async () => {
  await fetchItems()
  await fetchDishes()
  await fetchOrders()
})
</script>

<template>
  <h1>Позиции заказов</h1>

  <form @submit.prevent.stop="onItemAdd" class="mb-4">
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
        <th>Заказ</th>
        <th>Блюдо</th>
        <th>Кол-во</th>
        <th>Цена</th>
        <th></th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="i in items" :key="i.id">
        <td>{{ i.id }}</td>
        <td>#{{ i.order }}</td>
        <td>{{ i.dish ? i.dish.name : '—' }}</td>
        <td>{{ i.quantity }}</td>
        <td>{{ i.price_at_order }}</td>
        <td>
          <button class="btn btn-sm btn-warning me-1"
                  data-bs-toggle="modal" data-bs-target="#editItemModal"
                  @click="onEditClick(i)">Изменить</button>
          <button class="btn btn-sm btn-danger" @click="onRemoveClick(i)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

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