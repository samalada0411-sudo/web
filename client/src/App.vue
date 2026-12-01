<script setup>
</script>

<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
    <div class="container">

      <router-link class="navbar-brand" to="/">Доставка еды</router-link>

      <button class="navbar-toggler" type="button"
              data-bs-toggle="collapse" data-bs-target="#navbarDropdown"
              aria-controls="navbarDropdown" aria-expanded="false"
              aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse justify-content-between" id="navbarDropdown">

        <ul class="navbar-nav">
          <li class="nav-item">
            <router-link class="nav-link" to="/restaurants">Рестораны</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/dishes">Блюда</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/orders">Заказы</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/order-items">Позиции</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/profiles">Профили</router-link>
          </li>
        </ul>

        <ul class="navbar-nav">
          <li class="nav-item dropdown">
            <a class="nav-link dropdown-toggle" href="#" role="button"
               data-bs-toggle="dropdown" aria-expanded="false">
              Пользователь
            </a>
            <ul class="dropdown-menu dropdown-menu-end">
              <li>
                <a class="dropdown-item" href="/admin/" target="_blank">
                  Админка
                </a>
              </li>
            </ul>
          </li>
        </ul>

      </div>
    </div>
  </nav>

  <div class="container">
    <router-view />
  </div>
</template>

<style scoped>
</style>