<script setup>
import { ref, onBeforeMount, computed } from 'vue'
import axios from 'axios'
import { storeToRefs } from 'pinia'
import { Notyf } from 'notyf'
import useProfileStore from '@/stores/profileStore'
import useCartStore from '@/stores/cartStore'

const notyf = new Notyf()
const cartStore = useCartStore()
const loading = ref(true)
const profileStore = useProfileStore()
const { userRole, totpActivated } = storeToRefs(profileStore)

const dishes = ref([])
const restaurants = ref([])
const dishToAdd = ref({})
const dishToEdit = ref({})
const dishStats = ref({})

const pictureToAdd = ref(null)
const pictureToEdit = ref(null)
const addPreview = ref(null)
const editPreview = ref(null)

const page = ref(1)
const totalCount = ref(0)
const pageSize = 100

const pagesCount = computed(() => {
  return Math.ceil(totalCount.value / pageSize)
})

const filterNames = ref([])
const filterCategories = ref([])
const filterRestaurants = ref([])

const uniqueNames = computed(() => [...new Set(dishes.value.map(d => d.name))])

const uniqueCategories = computed(() => [...new Set(dishes.value.map(d => d.category))])

const filteredDishes = computed(() => {
  return dishes.value.filter(d => {
    const nameOk = filterNames.value.length === 0 || filterNames.value.includes(d.name)
    const catOk = filterCategories.value.length === 0 || filterCategories.value.includes(d.category)
    const restOk = filterRestaurants.value.length === 0 || filterRestaurants.value.includes(d.restaurant?.name)
    return nameOk && catOk && restOk
  })
})

function onAddToCart(dish) {
  cartStore.addToCart(dish)
  notyf.success({
    duration: 1000,
    message: `«${dish.name}» добавлено в корзину`,
    position: {
      x: 'right',
      y: 'top',
    },
  })
}

function toggleFilter(list, value) {
  const idx = list.indexOf(value)
  if (idx === -1) list.push(value)
  else list.splice(idx, 1)
}

const uniqueRestaurants = computed(() => {
  const names = dishes.value.map(d => d.restaurant?.name).filter(Boolean)
  return [...new Set(names)]
})

async function fetchDishes() {
  const r = await axios.get('/api/dishes/', {
    params: { page: page.value }
  })
  dishes.value = r.data
  totalCount.value = r.data.count 
}

async function fetchRestaurants() {
  const r = await axios.get('/api/restaurants/')
  restaurants.value = r.data || r.data
}

async function fetchDishStats() {
  const r = await axios.get('/api/dishes/stats/')
  dishStats.value = r.data
  loading.value = false
}

function onAddPictureChange() {
  const file = pictureToAdd.value.files[0]
  if (file) addPreview.value = URL.createObjectURL(file)
}

async function onDishAdd() {
  const formData = new FormData()
  formData.append('restaurant_id', dishToAdd.value.restaurant_id)
  formData.append('name', dishToAdd.value.name)
  formData.append('description', dishToAdd.value.description || '')
  formData.append('price', dishToAdd.value.price)
  formData.append('cooking_time', Number(dishToAdd.value.cooking_time) || 0)
  formData.append('is_available', 'true')
  formData.append('category', dishToAdd.value.category)
  
  if (pictureToAdd.value?.files[0]) {
    formData.append('image', pictureToAdd.value.files[0])
  }

  await axios.post('/api/dishes/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  await fetchDishes()
  await fetchDishStats()
  dishToAdd.value = {}
  addPreview.value = null
  if (pictureToAdd.value) pictureToAdd.value.value = ''
}

function onEditClick(dish) {
  dishToEdit.value = {
    ...dish,
    restaurant_id: dish.restaurant ? dish.restaurant.id : null,
  }
  editPreview.value = dish.image || null
}

function onEditPictureChange() {
  const file = pictureToEdit.value.files[0]
  if (file) editPreview.value = URL.createObjectURL(file)
}

async function onDishUpdate() {
  const id = dishToEdit.value.id
  const formData = new FormData()
  formData.append('restaurant_id', dishToEdit.value.restaurant_id)
  formData.append('name', dishToEdit.value.name)
  formData.append('description', dishToEdit.value.description || '')
  formData.append('price', dishToEdit.value.price)
  formData.append('cooking_time', Number(dishToEdit.value.cooking_time) || 0)
  formData.append('is_available', dishToEdit.value.is_available ? 'true' : 'false')
  formData.append('category', dishToEdit.value.category)
  
  if (pictureToEdit.value?.files[0]) {
    formData.append('image', pictureToEdit.value.files[0])
  }

  await axios.patch(`/api/dishes/${id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  await fetchDishes()
  await fetchDishStats()
  dishToEdit.value = {}
  editPreview.value = null
}

async function onRemoveClick(dish) {
  await axios.delete(`/api/dishes/${dish.id}/`)
  await fetchDishes()
  await fetchDishStats()
}

onBeforeMount(async () => {
  await fetchDishes()
  await fetchDishStats()
  await fetchRestaurants()
})
</script>

<template>
  <h1>Блюда</h1>
  
  <div class="card mb-3 bg-light" v-if="!loading">
    <div class="card-body">
      <h5 class="card-title">Статистика по блюдам</h5>
      <div class="row">
        <div class="col"><strong>Всего:</strong> {{ dishStats.total_count || 0 }}</div>
        <div class="col"><strong>Средняя цена:</strong> {{ dishStats.avg_price || 0 }} ₽</div>
        <div class="col"><strong>Макс. цена:</strong> {{ dishStats.max_price || 0 }} ₽</div>
        <div class="col"><strong>Мин. цена:</strong> {{ dishStats.min_price || 0 }} ₽</div>
        <div class="col"><strong>Ср. время:</strong> {{ dishStats.avg_cooking_time || 0 }} мин.</div>
      </div>
    </div>
  </div>

  <form v-if="userRole === 3 && totpActivated" @submit.prevent.stop="onDishAdd" class="mb-4">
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
      <div class="col">
        <input type="file" class="form-control" ref="pictureToAdd" @change="onAddPictureChange" />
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
        Название
        <div class="dropdown d-inline-block ms-1">
            <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
            <ul class="dropdown-menu">
            <li v-for="name in uniqueNames" :key="name" class="dropdown-item">
                <input type="checkbox" class="form-check-input me-1"
                    :checked="filterNames.includes(name)"
                    @change="toggleFilter(filterNames, name)" />
                {{ name }}
            </li>
            </ul>
        </div>
        </th>
        <th>Фото</th>
        <th>Цена</th>
        <th>Мин.</th>
        <th>
        Категория
        <div class="dropdown d-inline-block ms-1">
            <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
            <ul class="dropdown-menu">
            <li v-for="c in uniqueCategories" :key="c" class="dropdown-item">
                <input type="checkbox" class="form-check-input me-1"
                    :checked="filterCategories.includes(c)"
                    @change="toggleFilter(filterCategories, c)" />
                {{ c }}
            </li>
            </ul>
        </div>
        </th>
        <th></th>
    </tr>
    </thead>
    <tbody>
      <tr v-for="d in filteredDishes" :key="d.id">
        <td>{{ d.id }}</td>
        <td>{{ d.restaurant ? d.restaurant.name : '—' }}</td>
        <td>{{ d.name }}</td>
        <td>
            <img v-if="d.image" :src="d.image" style="max-height: 60px;" />
            <span v-else>—</span>
        </td>
        <td>{{ d.price }}</td>
        <td>{{ d.cooking_time }}</td>
        <td>{{ d.category }}</td>
        <td>
            <button v-if="userRole === 1" class="btn btn-sm btn-success"
                @click="onAddToCart(d)">
            В корзину
            </button>
        </td>
        <td>
          <button v-if="userRole === 3" class="btn btn-sm btn-warning me-1"
                  data-bs-toggle="modal" data-bs-target="#editDishModal"
                  @click="onEditClick(d)">
            Изменить
          </button>
          <button v-if="userRole === 3" class="btn btn-sm btn-danger" @click="onRemoveClick(d)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

  <nav v-if="pagesCount > 1">
    <ul class="pagination justify-content-center">
      <li class="page-item" :class="{ disabled: page === 1 }">
        <button class="page-link" @click="page--; fetchDishes()">Назад</button>
      </li>

      <li v-for="p in pagesCount" :key="p" class="page-item" :class="{ active: page === p }">
        <button class="page-link" @click="page = p; fetchDishes()">{{ p }}</button>
      </li>

      <li class="page-item" :class="{ disabled: page === pagesCount }">
        <button class="page-link" @click="page++; fetchDishes()">Вперед</button>
      </li>
    </ul>
  </nav>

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
        <div class="mb-2">
            <label>Картинка</label>
            <input type="file" class="form-control" ref="pictureToEdit" @change="onEditPictureChange" />
        </div>
        <div v-if="editPreview" class="mt-2">
             <img :src="editPreview" style="max-height: 120px;" />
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