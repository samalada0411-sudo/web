<script setup>
import { ref, onBeforeMount } from 'vue'
import axios from 'axios'


const dishes = ref([])
const restaurants = ref([])
const dishToAdd = ref({})
const dishToEdit = ref({})

onBeforeMount(() => {
  
})

async function fetchDishes() {
  const r = await axios.get('/api/dishes/')
  dishes.value = r.data
}

async function fetchRestaurants() {
  const r = await axios.get('/api/restaurants/')
  restaurants.value = r.data
}

async function onDishAdd() {
  await axios.post('/api/dishes/', {
    restaurant_id: dishToAdd.value.restaurant_id,
    name: dishToAdd.value.name,
    description: dishToAdd.value.description || '',
    price: dishToAdd.value.price,
    cooking_time: Number(dishToAdd.value.cooking_time) || 0,
    is_available: true,
    category: dishToAdd.value.category,
  })
  await fetchDishes()
  dishToAdd.value = {}
}

function onEditClick(dish) {
  dishToEdit.value = {
    ...dish,
    restaurant_id: dish.restaurant ? dish.restaurant.id : null,
  }
}

async function onDishUpdate() {
  const id = dishToEdit.value.id
  await axios.put(`/api/dishes/${id}/`, {
    restaurant_id: dishToEdit.value.restaurant_id,
    name: dishToEdit.value.name,
    description: dishToEdit.value.description || '',
    price: dishToEdit.value.price,
    cooking_time: Number(dishToEdit.value.cooking_time) || 0,
    is_available: dishToEdit.value.is_available,
    category: dishToEdit.value.category,
  })
  await fetchDishes()
  dishToEdit.value = {}
}

async function onRemoveClick(dish) {
  await axios.delete(`/api/dishes/${dish.id}/`)
  await fetchDishes()
}

onBeforeMount(async () => {
  await fetchDishes()
  await fetchRestaurants()
})
</script>

<template>
  <h1>Блюда</h1>

  <form @submit.prevent.stop="onDishAdd" class="mb-4">
    <div class="row g-2">
      <div class="col">
        <select class="form-select" v-model="dishToAdd.restaurant_id" required>
          <option disabled value="">Ресторан</option>
          <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
        </select>
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Название"
               v-model="dishToAdd.name" required />
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Описание"
               v-model="dishToAdd.description" />
      </div>
      <div class="col">
        <input type="number" step="0.01" class="form-control" placeholder="Цена"
               v-model="dishToAdd.price" required />
      </div>
      <div class="col">
        <input type="number" class="form-control" placeholder="Мин."
               v-model="dishToAdd.cooking_time" />
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Категория"
               v-model="dishToAdd.category" required />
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
        <th>Ресторан</th>
        <th>Название</th>
        <th>Цена</th>
        <th>Мин.</th>
        <th>Категория</th>
        <th></th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="d in dishes" :key="d.id">
        <td>{{ d.id }}</td>
        <td>{{ d.restaurant ? d.restaurant.name : '—' }}</td>
        <td>{{ d.name }}</td>
        <td>{{ d.price }}</td>
        <td>{{ d.cooking_time }}</td>
        <td>{{ d.category }}</td>
        <td>
          <button class="btn btn-sm btn-warning me-1"
                  data-bs-toggle="modal" data-bs-target="#editDishModal"
                  @click="onEditClick(d)">
            Изменить
          </button>
          <button class="btn btn-sm btn-danger" @click="onRemoveClick(d)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

  <div class="modal fade" id="editDishModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактирование блюда</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="mb-2">
            <label>Ресторан</label>
            <select class="form-select" v-model="dishToEdit.restaurant_id">
              <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
            </select>
          </div>
          <div class="mb-2">
            <label>Название</label>
            <input type="text" class="form-control" v-model="dishToEdit.name" />
          </div>
          <div class="mb-2">
            <label>Описание</label>
            <input type="text" class="form-control" v-model="dishToEdit.description" />
          </div>
          <div class="mb-2">
            <label>Цена</label>
            <input type="number" step="0.01" class="form-control" v-model="dishToEdit.price" />
          </div>
          <div class="mb-2">
            <label>Время (мин.)</label>
            <input type="number" class="form-control" v-model="dishToEdit.cooking_time" />
          </div>
          <div class="mb-2">
            <label>Категория</label>
            <input type="text" class="form-control" v-model="dishToEdit.category" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-primary" data-bs-dismiss="modal" @click="onDishUpdate">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>