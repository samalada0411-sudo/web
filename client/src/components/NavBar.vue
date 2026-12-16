<script setup>
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';
import { useRouter } from 'vue-router';

const profileStore = useProfileStore();

const { isAuthenticated, 
    userName, userRole 

} = storeToRefs(profileStore);

const router = useRouter();

async function onLogoutButtonClick() {
    await profileStore.logout();
    router.push('/login');
}
</script>

<template>
    <nav class="navbar navbar-expand-sm bg-body-tertiary mb-4">
        <div class="container-fluid">
            <a class="navbar-brand" href="#">Доставка еды</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse w-100 justify-content-between" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <router-link class="nav-link" to="/restaurants">Рестораны</router-link>
                    </li>
                    <li class="nav-item">
                        <router-link class="nav-link" to="/dishes">Блюда</router-link>
                    </li>

                    <li class="nav-item" v-if="userRole === 1">
                        <router-link class="nav-link" to="/cart">Корзина</router-link>
                    </li>

                    <li class="nav-item" v-if="userRole === 1 || userRole === 3">
                        <router-link class="nav-link" to="/orders">Мои заказы</router-link>
                    </li>

                    <li class="nav-item" v-if="userRole === 2 || userRole === 3">
                        <router-link class="nav-link" to="/orders">Доставка</router-link>
                    </li>

                    <li class="nav-item" v-if="userRole === 3">
                        <router-link class="nav-link" to="/order-items">Позиции</router-link>
                    </li>
                    <li class="nav-item" v-if="userRole === 3">
                        <router-link class="nav-link" to="/profiles">Профили</router-link>
                    </li>
                    <li class="nav-item">
                        <router-link class="nav-link" to="/totp">TOTP</router-link>
                    </li>
                    <li class="nav-item" v-if="userRole === 3">
                        <a class="nav-link" href="/admin/" target="_blank">Админка</a>
                    </li>
                </ul>

                <div role="search">
                    Авторизован: {{ userName || 'Гость' }}
                    <button v-if="isAuthenticated" class="btn btn-outline-danger" @click="onLogoutButtonClick">
                        Выйти
                    </button>
                    <router-link v-else class="btn btn-outline-success" to="/login">
                        Войти
                    </router-link>
                </div>
            </div>
        </div>
    </nav>
</template>