<script setup>
import { ref, onBeforeMount, computed } from 'vue'
import axios from 'axios'


const restaurants = ref([])
const restaurantToAdd = ref({})
const restaurantToEdit = ref({})

// CSRF для POST/PUT/DELETE
onBeforeMount(() => {
  
})

// === READ ===
async function fetchRestaurants() {
  const r = await axios.get('/api/restaurants/')
  restaurants.value = r.data
}

// === CREATE ===
async function onRestaurantAdd() {
  await axios.post('/api/restaurants/', {
    ...restaurantToAdd.value,
    rating: Number(restaurantToAdd.value.rating) || 0,
    is_active: true,
  })
  await fetchRestaurants()
  restaurantToAdd.value = {}
}

// === UPDATE ===
function onEditClick(restaurant) {
  restaurantToEdit.value = { ...restaurant }
}

async function onRestaurantUpdate() {
  const id = restaurantToEdit.value.id
  await axios.put(`/api/restaurants/${id}/`, {
    ...restaurantToEdit.value,
    rating: Number(restaurantToEdit.value.rating) || 0,
  })
  await fetchRestaurants()
  restaurantToEdit.value = {}
}

// === DELETE ===
async function onRemoveClick(restaurant) {
  await axios.delete(`/api/restaurants/${restaurant.id}/`)
  await fetchRestaurants()
}

onBeforeMount(fetchRestaurants)
</script>

<template>
  <h1>Рестораны</h1>

  <!-- Форма добавления -->
  <form @submit.prevent.stop="onRestaurantAdd" class="mb-4">
    <div class="row g-2">
      <div class="col">
        <input type="text" class="form-control" placeholder="Название"
               v-model="restaurantToAdd.name" required />
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Адрес"
               v-model="restaurantToAdd.address" required />
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Телефон"
               v-model="restaurantToAdd.phone" required />
      </div>
      <div class="col">
        <input type="number" step="0.1" class="form-control" placeholder="Рейтинг"
               v-model="restaurantToAdd.rating" />
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Кухня"
               v-model="restaurantToAdd.cuisine_type" required />
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>

  <!-- Таблица -->
  <table class="table table-striped">
    <thead>
      <tr>
        <th>ID</th>
        <th>Название</th>
        <th>Адрес</th>
        <th>Телефон</th>
        <th>Рейтинг</th>
        <th>Кухня</th>
        <th></th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="r in restaurants" :key="r.id">
        <td>{{ r.id }}</td>
        <td>{{ r.name }}</td>
        <td>{{ r.address }}</td>
        <td>{{ r.phone }}</td>
        <td>{{ r.rating }}</td>
        <td>{{ r.cuisine_type }}</td>
        <td>
          <button class="btn btn-sm btn-warning me-1"
                  data-bs-toggle="modal" data-bs-target="#editModal"
                  @click="onEditClick(r)">
            Изменить
          </button>
          <button class="btn btn-sm btn-danger" @click="onRemoveClick(r)">
            Удалить
          </button>
        </td>
      </tr>
    </tbody>
  </table>

  <!-- Модалка редактирования -->
  <div class="modal fade" id="editModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактирование</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="mb-2">
            <label>Название</label>
            <input type="text" class="form-control" v-model="restaurantToEdit.name" />
          </div>
          <div class="mb-2">
            <label>Адрес</label>
            <input type="text" class="form-control" v-model="restaurantToEdit.address" />
          </div>
          <div class="mb-2">
            <label>Телефон</label>
            <input type="text" class="form-control" v-model="restaurantToEdit.phone" />
          </div>
          <div class="mb-2">
            <label>Рейтинг</label>
            <input type="number" step="0.1" class="form-control" v-model="restaurantToEdit.rating" />
          </div>
          <div class="mb-2">
            <label>Кухня</label>
            <input type="text" class="form-control" v-model="restaurantToEdit.cuisine_type" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-primary" data-bs-dismiss="modal" @click="onRestaurantUpdate">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>