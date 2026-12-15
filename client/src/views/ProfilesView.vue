<script setup>
import { ref, onBeforeMount, computed } from 'vue'
import axios from 'axios'
import { storeToRefs } from 'pinia'
import useProfileStore from '@/stores/profileStore'

const profileStore = useProfileStore()
const { userRole } = storeToRefs(profileStore)
const loading = ref(true)


const profile = ref([])
const profileToEdit = ref({})
const profileStats = ref({})

const roles = [
  { value: 0, label: 'Не определена' },
  { value: 1, label: 'Клиент' },
  { value: 2, label: 'Курьер' },
  { value: 3, label: 'Администратор' },
]

const page = ref(1)
const totalCount = ref(0)
const pageSize = 100
const pagesCount = computed(() => Math.ceil(totalCount.value / pageSize))

const filterRoles = ref([])
const filterPhones = ref([])

const uniqueRoles = computed(() => [...new Set(profile.value.map(p => p.role))])
const uniquePhones = computed(() => [...new Set(profile.value.map(p => p.phone).filter(Boolean))])

function toggleFilter(list, value) {
  const idx = list.indexOf(value)
  if (idx === -1) list.push(value)
  else list.splice(idx, 1)
}

const filteredProfiles = computed(() => {
  return profile.value.filter(p => {
    const roleOk = filterRoles.value.length === 0 || filterRoles.value.includes(p.role)
    const phoneOk = filterPhones.value.length === 0 || filterPhones.value.includes(p.phone)
    return roleOk && phoneOk
  })
})

async function fetchProfiles() {
  const r = await axios.get('/api/profile/', {
    params: { page: page.value }
  })
  profile.value = r.data.results
  totalCount.value = r.data.count
}

async function fetchProfileStats() {
  const r = await axios.get('/api/profile/stats/')
  profileStats.value = r.data
  loading.value = false
}

function onEditClick(profile) {
  profileToEdit.value = { ...profile }
}

async function onProfileUpdate() {
  const id = profileToEdit.value.id
  await axios.patch(`/api/profile/${id}/`, {
    role: Number(profileToEdit.value.role),
    phone: profileToEdit.value.phone,
    default_address: profileToEdit.value.default_address,
    vehicle_type: profileToEdit.value.vehicle_type,
    rating: profileToEdit.value.rating,
    bonus_points: Number(profileToEdit.value.bonus_points) || 0,
  })
  await fetchProfiles()
  await fetchProfileStats()
  profileToEdit.value = {}
}

async function onRemoveClick(profile) {
  await axios.delete(`/api/profile/${profile.id}/`)
  await fetchProfiles()
  await fetchProfileStats()
}

onBeforeMount(async () => {
  await fetchProfiles()
  await fetchProfileStats()
})
</script>

<template>
  <h1>Профили</h1>

  <div class="card mb-3 bg-light" v-if="!loading">
    <div class="card-body">
      <h5 class="card-title">Статистика по профилям</h5>
      <div class="row">
        <div class="col"><strong>Всего профилей:</strong> {{ profileStats.total_count || 0 }}</div>
        <div class="col"><strong>Средний рейтинг:</strong> {{ profileStats.avg_rating || 0 }}</div>
        <div class="col"><strong>Всего бонусов:</strong> {{ profileStats.total_bonus || 0 }}</div>
      </div>
    </div>
  </div>
  
  <table class="table table-striped">
    <thead>
        <tr>
            <th>ID</th>
            <th>Пользователь</th>
            <th>
            Роль
            <div class="dropdown d-inline-block ms-1">
                <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
                <ul class="dropdown-menu">
                <li v-for="r in uniqueRoles" :key="r" class="dropdown-item">
                    <input type="checkbox" class="form-check-input me-1"
                        :checked="filterRoles.includes(r)"
                        @change="toggleFilter(filterRoles, r)" />
                    {{ roles.find(x => x.value === r)?.label || r }}
                </li>
                </ul>
            </div>
            </th>
            <th>
            Телефон
            <div class="dropdown d-inline-block ms-1">
                <button class="btn btn-sm btn-link p-0" data-bs-toggle="dropdown">▼</button>
                <ul class="dropdown-menu">
                <li v-for="p in uniquePhones" :key="p" class="dropdown-item">
                    <input type="checkbox" class="form-check-input me-1"
                        :checked="filterPhones.includes(p)"
                        @change="toggleFilter(filterPhones, p)" />
                    {{ p }}
                </li>
                </ul>
            </div>
            </th>
            <th>Бонусы</th>
            <th></th>
        </tr>
    </thead>
    <tbody>
      <tr v-for="p in filteredProfiles" :key="p.id">
        <td>{{ p.id }}</td>
        <td>{{ p.user }}</td>
        <td>
          {{ roles.find(r => r.value === p.role)?.label || p.role }}
        </td>
        <td>{{ p.phone || '—' }}</td>
        <td>{{ p.bonus_points }}</td>
        <td>
          <button class="btn btn-sm btn-warning me-1"
                  data-bs-toggle="modal" data-bs-target="#editProfileModal"
                  @click="onEditClick(p)">Изменить</button>
          <button class="btn btn-sm btn-danger" @click="onRemoveClick(p)">Удалить</button>
        </td>
      </tr>
    </tbody>
  </table>

  <nav v-if="pagesCount > 1">
  <ul class="pagination justify-content-center">
    <li class="page-item" :class="{ disabled: page === 1 }">
      <button class="page-link" @click="page--; fetchProfiles()">Назад</button>
    </li>
    <li v-for="p in pagesCount" :key="p" class="page-item" :class="{ active: page === p }">
      <button class="page-link" @click="page = p; fetchProfiles()">{{ p }}</button>
    </li>
    <li class="page-item" :class="{ disabled: page === pagesCount }">
      <button class="page-link" @click="page++; fetchProfiles()">Вперед</button>
    </li>
  </ul>
</nav>

  <div class="modal fade" id="editProfileModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">Редактирование профиля</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="mb-2">
            <label>Роль</label>
            <select class="form-select" v-model.number="profileToEdit.role">
              <option v-for="r in roles" :key="r.value" :value="r.value">{{ r.label }}</option>
            </select>
          </div>
          <div class="mb-2">
            <label>Телефон</label>
            <input type="text" class="form-control" v-model="profileToEdit.phone" />
          </div>
          <div class="mb-2">
            <label>Адрес</label>
            <input type="text" class="form-control" v-model="profileToEdit.default_address" />
          </div>
          <div class="mb-2">
            <label>Транспорт (курьер)</label>
            <input type="text" class="form-control" v-model="profileToEdit.vehicle_type" />
          </div>
          <div class="mb-2">
            <label>Рейтинг</label>
            <input type="number" step="0.1" class="form-control" v-model="profileToEdit.rating" />
          </div>
          <div class="mb-2">
            <label>Бонусы</label>
            <input type="number" class="form-control" v-model.number="profileToEdit.bonus_points" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-primary" data-bs-dismiss="modal" @click="onProfileUpdate">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>