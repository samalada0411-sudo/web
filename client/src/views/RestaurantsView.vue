<script setup>
import { ref, onBeforeMount, computed } from 'vue'
import axios from 'axios'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const { userRole } = storeToRefs(profileStore)
const loading = ref(true)

const restaurants = ref([])
const restaurantToAdd = ref({})
const restaurantToEdit = ref({})
const pictureToAdd = ref(null)
const pictureToEdit = ref(null)
const restaurantStats = ref({})
const addPreview = ref(null)
const editPreview = ref(null)
const modalImage = ref(null)

// Фильтры
const filterNames = ref([])
const filterCuisines = ref([])

// Уникальные значения для списков
const uniqueNames = computed(() => [...new Set(restaurants.value.map(r => r.name))])
const uniqueCuisines = computed(() => [...new Set(restaurants.value.map(r => r.cuisine_type))])

const galleryRestaurant = ref(null)
const galleryFile = ref(null)
const galleryPreview = ref(null)

const page = ref(1)
const totalCount = ref(0)
const pageSize = 100
const pagesCount = computed(() => Math.ceil(totalCount.value / pageSize))

async function fetchRestaurants() {
  const r = await axios.get('/api/restaurants/', {
    params: { page: page.value }
  })
  restaurants.value = r.data.results
  totalCount.value = r.data.count
}

async function fetchRestaurantStats() {
  const r = await axios.get('/api/restaurants/stats/')
  restaurantStats.value = r.data
  loading.value = false
}

function onAddPictureChange() {
  const file = pictureToAdd.value.files[0]
  if (file) addPreview.value = URL.createObjectURL(file)
}

async function onRestaurantAdd() {
  const formData = new FormData()
  formData.append('name', restaurantToAdd.value.name)
  formData.append('address', restaurantToAdd.value.address)
  formData.append('phone', restaurantToAdd.value.phone)
  formData.append('rating', restaurantToAdd.value.rating || '0')
  formData.append('cuisine_type', restaurantToAdd.value.cuisine_type)
  formData.append('is_active', 'true')
  if (pictureToAdd.value?.files[0]) {
    formData.append('image', pictureToAdd.value.files[0])
  }

  await axios.post('/api/restaurants/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  await fetchRestaurants()
  await fetchRestaurantStats()
  restaurantToAdd.value = {}
  addPreview.value = null
  if (pictureToAdd.value) pictureToAdd.value.value = ''
}

function onEditClick(restaurant) {
  restaurantToEdit.value = { ...restaurant }
  editPreview.value = restaurant.image || null
}

function onEditPictureChange() {
  const file = pictureToEdit.value.files[0]
  if (file) editPreview.value = URL.createObjectURL(file)
}

async function onRestaurantUpdate() {
  const id = restaurantToEdit.value.id
  const formData = new FormData()
  formData.append('name', restaurantToEdit.value.name)
  formData.append('address', restaurantToEdit.value.address)
  formData.append('phone', restaurantToEdit.value.phone)
  formData.append('rating', restaurantToEdit.value.rating || '0')
  formData.append('cuisine_type', restaurantToEdit.value.cuisine_type)
  formData.append('is_active', restaurantToEdit.value.is_active ? 'true' : 'false')
  if (pictureToEdit.value?.files[0]) {
    formData.append('image', pictureToEdit.value.files[0])
  }

  await axios.patch(`/api/restaurants/${id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  await fetchRestaurants()
  await fetchRestaurantStats()
  restaurantToEdit.value = {}
  editPreview.value = null
}

async function onRemoveClick(restaurant) {
  await axios.delete(`/api/restaurants/${restaurant.id}/`)
  await fetchRestaurants()
  await fetchRestaurantStats()
}

function openGallery(restaurant) {
  galleryRestaurant.value = restaurant
  galleryFile.value = null
  galleryPreview.value = null
}

function onGalleryFileChange() {
  const file = galleryFile.value.files[0]
  if (file) galleryPreview.value = URL.createObjectURL(file)
}

async function uploadGalleryImage() {
  if (!galleryFile.value?.files[0]) return
  if (!galleryRestaurant.value) return 

  const formData = new FormData()
  formData.append('image', galleryFile.value.files[0])

  

  const r = await axios.post('/api/pictures/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  const newPictureId = r.data.id

  
  const currentIds = (galleryRestaurant.value.images || []).map(i => i.id)
  const newIds = [...currentIds, newPictureId]

  await axios.patch(`/api/restaurants/${galleryRestaurant.value.id}/`, {
    images_ids: newIds,
  })

  await fetchRestaurants()
  await fetchRestaurantStats()
  const updated = restaurants.value.find(r => r.id === galleryRestaurant.value.id)
  if (updated) galleryRestaurant.value = updated
  else galleryRestaurant.value = null
  galleryFile.value.value = ''
  galleryPreview.value = null
}

async function removeFromGallery(imageId) {
    if (!galleryRestaurant.value) return 
    
    const newIds = (galleryRestaurant.value.images || [])
    .map(i => i.id)
    .filter(id => id !== imageId)

  await axios.patch(`/api/restaurants/${galleryRestaurant.value.id}/`, {
    images_ids: newIds,
  })
  await fetchRestaurants()
  await fetchRestaurantStats()
  const updated = restaurants.value.find(r => r.id === galleryRestaurant.value.id)
  if (updated) galleryRestaurant.value = updated
  else galleryRestaurant.value = null
}

function openImageModal(url) {
  modalImage.value = url
}

// Функция переключения галочки
function toggleFilter(list, value) {
  const idx = list.indexOf(value)
  if (idx === -1) list.push(value)
  else list.splice(idx, 1)
}

// Отфильтрованный список
const filteredRestaurants = computed(() => {
  return restaurants.value.filter(r => {
    const nameOk = filterNames.value.length === 0 || filterNames.value.includes(r.name)
    const cuisineOk = filterCuisines.value.length === 0 || filterCuisines.value.includes(r.cuisine_type)
    return nameOk && cuisineOk
  })
})

onBeforeMount(async () => {
  await fetchRestaurants()
  await fetchRestaurantStats()
})
</script>

<template>
  <h1>Рестораны</h1>

  <div class="card mb-3 bg-light" v-if="!loading">
    <div class="card-body">
      <h5 class="card-title">Статистика по ресторанам</h5>
      <div class="row">
        <div class="col"><strong>Всего:</strong> {{ restaurantStats.total_count || 0 }}</div>
        <div class="col"><strong>Средний рейтинг:</strong> {{ restaurantStats.avg_rating || 0 }}</div>
        <div class="col"><strong>Макс. рейтинг:</strong> {{ restaurantStats.max_rating || 0 }}</div>
        <div class="col"><strong>Мин. рейтинг:</strong> {{ restaurantStats.min_rating || 0 }}</div>
      </div>
    </div>
  </div>
 
  <form v-if="userRole === 3" @submit.prevent.stop="onRestaurantAdd" class="mb-4">
    <div class="row g-2">
      <div class="col"><input type="text" class="form-control" placeholder="Название" v-model="restaurantToAdd.name" required /></div>
      <div class="col"><input type="text" class="form-control" placeholder="Адрес" v-model="restaurantToAdd.address" required /></div>
      <div class="col"><input type="text" class="form-control" placeholder="Телефон" v-model="restaurantToAdd.phone" required /></div>
      <div class="col"><input type="number" step="0.1" class="form-control" placeholder="Рейтинг" v-model="restaurantToAdd.rating" /></div>
      <div class="col"><input type="text" class="form-control" placeholder="Кухня" v-model="restaurantToAdd.cuisine_type" required /></div>
      <div class="col"><input type="file" class="form-control" ref="pictureToAdd" @change="onAddPictureChange" /></div>
      <div class="col-auto"><button class="btn btn-primary">Добавить</button></div>
    </div>
    <div v-if="addPreview" class="mt-2">
      <img :src="addPreview" style="max-height: 80px;" />
    </div>
  </form>

  <!-- Таблица -->
  <table class="table table-striped align-middle">
   <thead>
    <tr>
        <th>ID</th>
        <th>Главное фото</th>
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
        <th>Адрес</th>
        <th>
        Кухня
        <div class="dropdown d-inline-block ms-1">
            <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
            <ul class="dropdown-menu">
            <li v-for="c in uniqueCuisines" :key="c" class="dropdown-item">
                <input type="checkbox" class="form-check-input me-1"
                    :checked="filterCuisines.includes(c)"
                    @change="toggleFilter(filterCuisines, c)" />
                {{ c }}
            </li>
            </ul>
        </div>
        </th>
        <th>Альбом</th>
        <th> </th>
    </tr>
    </thead>
    <tbody>
    <tr v-for="r in filteredRestaurants" :key="r.id">
        <td>{{ r.id }}</td>
        <td>
        <img v-if="r.image" :src="r.image" style="max-height: 60px; cursor: pointer;"
            @click="openImageModal(r.image)" />
        <span v-else>—</span>
        </td>
        <td>{{ r.name }}</td>
        <td>{{ r.address }}</td>
        <td>{{ r.cuisine_type }}</td>
        <td>
        <button class="btn btn-sm btn-info"
                data-bs-toggle="modal" data-bs-target="#galleryModal"
                @click="openGallery(r)">
            Альбом ({{ r.images?.length || 0 }})
        </button>
        </td>
        <td>
        <button v-if="userRole === 3" class="btn btn-sm btn-warning me-1"
                data-bs-toggle="modal" data-bs-target="#editModal"
                @click="onEditClick(r)">Изменить</button>
        <button v-if="userRole === 3" class="btn btn-sm btn-danger" @click="onRemoveClick(r)">Удалить</button>
        </td>
    </tr>
    </tbody>
  </table>

  <nav v-if="pagesCount > 1">
  <ul class="pagination justify-content-center">
    <li class="page-item" :class="{ disabled: page === 1 }">
      <button class="page-link" @click="page--; fetchRestaurants()">Назад</button>
    </li>
    <li v-for="p in pagesCount" :key="p" class="page-item" :class="{ active: page === p }">
      <button class="page-link" @click="page = p; fetchRestaurants()">{{ p }}</button>
    </li>
    <li class="page-item" :class="{ disabled: page === pagesCount }">
      <button class="page-link" @click="page++; fetchRestaurants()">Вперед</button>
    </li>
  </ul>
</nav>

  <div class="modal fade" id="editModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактирование</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="mb-2"><label>Название</label><input type="text" class="form-control" v-model="restaurantToEdit.name" /></div>
          <div class="mb-2"><label>Адрес</label><input type="text" class="form-control" v-model="restaurantToEdit.address" /></div>
          <div class="mb-2"><label>Телефон</label><input type="text" class="form-control" v-model="restaurantToEdit.phone" /></div>
          <div class="mb-2"><label>Рейтинг</label><input type="number" step="0.1" class="form-control" v-model="restaurantToEdit.rating" /></div>
          <div class="mb-2"><label>Кухня</label><input type="text" class="form-control" v-model="restaurantToEdit.cuisine_type" /></div>
          <div class="mb-2"><label>Главная картинка</label><input type="file" class="form-control" ref="pictureToEdit" @change="onEditPictureChange" /></div>
          <div v-if="editPreview" class="mt-2"><img :src="editPreview" style="max-height: 120px;" /></div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-primary" data-bs-dismiss="modal" @click="onRestaurantUpdate">Сохранить</button>
        </div>
      </div>
    </div>
  </div>

  <!-- aльбом -->
  <div class="modal fade" id="galleryModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Альбом: {{ galleryRestaurant?.name }}</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">

          <!-- Список фото -->
          <div class="d-flex flex-wrap gap-2 mb-3">
            <div v-for="img in galleryRestaurant?.images || []" :key="img.id"
                 class="position-relative">
              <img :src="img.image" style="height: 120px; cursor: pointer;"
                   @click="openImageModal(img.image)" />
              <button v-if="userRole === 3" class="btn btn-sm btn-danger position-absolute top-0 end-0"
                      @click="removeFromGallery(img.id)">×</button>
            </div>
            <div v-if="!galleryRestaurant?.images?.length" class="text-muted">
              Фотографий пока нет
            </div>
          </div>

          <!-- Загрузка -->
          <div v-if="userRole === 3" class="mb-2">
            <input type="file" class="form-control" ref="galleryFile"
                   @change="onGalleryFileChange" />
          </div>
          <div v-if="galleryPreview" class="mb-2">
            <img :src="galleryPreview" style="max-height: 120px;" />
          </div>
          <button v-if="userRole === 3"class="btn btn-primary" @click="uploadGalleryImage">
            Загрузить в альбом
          </button>

        </div>
      </div>
    </div>
  </div>

  <!-- просмотр картинки -->
  <div v-if="modalImage" class="modal fade show d-block" tabindex="-1"
       style="background: rgba(0,0,0,0.8);"
       @click="modalImage = null">
    <div class="modal-dialog modal-dialog-centered modal-lg">
      <img :src="modalImage" class="img-fluid" />
    </div>
  </div>
</template>

<style scoped>
</style>