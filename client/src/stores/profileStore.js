import { defineStore } from "pinia";
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';
import Cookies from "js-cookie";

const useProfileStore = defineStore('profileStore', () => {
    const isAuthenticated = ref(false);
    const userName = ref(null);
    const userRole = ref(null);
    const totpActivated = ref(false)

    let totpTimer = null //для автоматического исчезновения кнопок(1)

    function startTotpTimer() { //(1)
        if (totpTimer) clearTimeout(totpTimer)
        totpTimer = setTimeout(() => {
            totpActivated.value = false
        }, 30000)
    }

    async function fetchMe() {
        const r = await axios.get("/api/profile/me/");
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
        isAuthenticated.value = r.data.is_authenticated;
        userName.value = r.data.is_authenticated ? r.data.username : null;
        userRole.value = r.data.is_authenticated ? r.data.role : null;
        totpActivated.value = r.data.is_authenticated ? r.data.totp_activated : false;
    }

    async function login(username, password) {
        const r = await axios.post('/api/profile/login/', {
            username: username,
            password: password,
        })
        await fetchMe();
    }

    async function logout() {
        await axios.post("/api/profile/logout/")
        await fetchMe();
    }

    onBeforeMount(() => {
        fetchMe();
    })

    return {
        isAuthenticated,
        userName,
        userRole,
        fetchMe,
        login,
        logout,
        totpActivated,
        startTotpTimer,//(1)
    }
})

export default useProfileStore;