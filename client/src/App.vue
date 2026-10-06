<script setup>
import { onBeforeMount } from 'vue';
import axios from 'axios';

</script>

<template>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
    <div class="container">
      <router-link class="navbar-brand" to="/">Доставка еды</router-link>
      <div class="navbar-nav">
        <router-link class="nav-link" to="/restaurants">Рестораны</router-link>
        <router-link class="nav-link" to="/dishes">Блюда</router-link>
        <router-link class="nav-link" to="/orders">Заказы</router-link>
        <router-link class="nav-link" to="/order-items">Позиции</router-link>
        <router-link class="nav-link" to="/profiles">Профили</router-link>
      </div>
    </div>
  </nav>

  <div class="container">
    <router-view />
  </div>
</template>

<style scoped>

</style>
