<template>
  <div class="app-layout">
    <nav class="navbar">
      <div class="nav-brand">
        <router-link to="/projects" class="logo">
          <span class="logo-icon">📋</span>
          <span class="logo-text">{{ t('appTitle') }}</span>
        </router-link>
      </div>
      <div class="nav-links">
        <router-link to="/projects" class="nav-link" :class="{ active: route.path === '/projects' }">
          <span class="nav-icon">📁</span>
          {{ t('projects') }}
        </router-link>
        <router-link v-if="isBoard" to="/projects" class="nav-link nav-back">
          <span class="nav-icon">←</span>
          {{ t('back') }}
        </router-link>
      </div>
      <div class="nav-user">
        <select v-model="currentLocale" @change="onLocaleChange" class="lang-select" title="Language">
          <option v-for="(opt, code) in LOCALES" :key="code" :value="code">
            {{ opt.flag }} {{ opt.name }}
          </option>
        </select>
        <span v-if="user" class="user-name">{{ user.username }}</span>
        <button class="btn-logout" @click="logout">
          <span>{{ t('logout') }}</span>
        </button>
      </div>
    </nav>
    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="dreamy" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from '../composables/useI18n'

const { t, locale, setLocale, LOCALES } = useI18n()
const route = useRoute()
const router = useRouter()
const user = ref(null)

const isBoard = computed(() => route.path === '/board')
const currentLocale = ref(locale.value)

function onLocaleChange() {
  setLocale(currentLocale.value)
}

onMounted(() => {
  currentLocale.value = locale.value
  try {
    const u = localStorage.getItem('user')
    if (u) user.value = JSON.parse(u)
  } catch (_) {}
})

function logout() {
  localStorage.removeItem('auth_token')
  localStorage.removeItem('user')
  router.push('/login')
}
</script>

<style scoped>
.app-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-base);
}

.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-brand .logo {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  color: var(--text-primary);
  font-weight: 700;
  font-size: 1.15rem;
  animation: float 4s var(--ease-float) infinite;
}

.logo-icon {
  font-size: 1.4rem;
}

.logo-text {
  background: linear-gradient(135deg, var(--accent) 0%, var(--accent-soft) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 10px;
  text-decoration: none;
  color: var(--text-secondary);
  font-size: 0.95rem;
  font-weight: 500;
  transition: all 0.35s var(--ease-drift);
}

.nav-link:hover {
  color: var(--text-primary);
  background: rgba(255, 255, 255, 0.05);
}

.nav-link.active {
  color: var(--accent);
  background: rgba(99, 102, 241, 0.12);
}

.nav-icon {
  font-size: 1rem;
}

.nav-back .nav-icon {
  font-size: 1.1rem;
}

.nav-user {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-name {
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.btn-logout {
  padding: 8px 16px;
  border-radius: 10px;
  border: 1px solid rgba(239, 68, 68, 0.4);
  background: transparent;
  color: #f87171;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.35s var(--ease-bounce);
}

.btn-logout:hover {
  background: rgba(239, 68, 68, 0.15);
  border-color: rgba(239, 68, 68, 0.6);
  transform: translateY(-2px) scale(1.02);
}

.lang-select {
  padding: 6px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text-primary);
  font-size: 0.85rem;
  cursor: pointer;
  min-width: 120px;
}
.lang-select:focus {
  outline: none;
  border-color: var(--accent);
}

.main-content {
  flex: 1;
  padding: 24px;
  width: 100%;
  overflow-x: hidden;
  position: relative;
  z-index: 1;
}

.dreamy-enter-active {
  transition: all 0.5s var(--ease-bounce);
}
.dreamy-leave-active {
  transition: all 0.35s var(--ease-drift);
}
.dreamy-enter-from {
  opacity: 0;
  transform: translateY(16px) scale(0.98);
}
.dreamy-leave-to {
  opacity: 0;
  transform: translateY(-8px) scale(1.01);
}
</style>
