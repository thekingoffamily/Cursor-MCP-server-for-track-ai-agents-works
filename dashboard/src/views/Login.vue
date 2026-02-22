<template>
  <div class="login-page">
    <select v-model="currentLocale" @change="onLocaleChange" class="lang-select-top">
      <option v-for="(opt, code) in LOCALES" :key="code" :value="code">{{ opt.flag }} {{ opt.name }}</option>
    </select>
    <div class="login-card">
      <div class="login-header">
        <span class="logo">📋</span>
        <h1>Task Tracker</h1>
        <p>{{ t('loginSubtitle') }}</p>
      </div>
      <form @submit.prevent="handleLogin" class="login-form">
        <input v-model="username" :placeholder="t('usernamePlaceholder')" required minlength="3" class="input" />
        <input v-model="password" type="password" :placeholder="t('passwordPlaceholder')" required minlength="6" class="input" />
        <p v-if="error" class="error">{{ error }}</p>
        <button type="submit" class="btn btn-primary" :disabled="loading">{{ t('signIn') }}</button>
      </form>
      <button class="btn-link" @click="$router.push('/register')">{{ t('register') }}</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'

const { t, locale, setLocale, LOCALES } = useI18n()
const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)
const router = useRouter()
const currentLocale = ref(locale.value)

function onLocaleChange() {
  setLocale(currentLocale.value)
}

onMounted(() => {
  currentLocale.value = locale.value
})

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    const r = await api('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username: username.value, password: password.value }),
    })
    const data = await r.json()
    if (!r.ok) throw new Error(data.detail || t('errorLogin'))
    localStorage.setItem('auth_token', data.token)
    localStorage.setItem('user', JSON.stringify(data.user))
    router.push('/projects')
  } catch (e) {
    error.value = e.message || t('errorLogin')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--bg-base) 0%, #13131a 40%, #0f0f18 100%);
  background-size: 200% 200%;
  animation: gradient-morph 12s ease infinite;
  position: relative;
  z-index: 1;
}

@keyframes gradient-morph {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

.login-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 40px;
  width: 100%;
  max-width: 400px;
  animation: wobble-in 0.7s var(--ease-bounce), float 6s var(--ease-float) 0.7s infinite;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(12px);
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.login-header .logo {
  font-size: 2.5rem;
  display: block;
  margin-bottom: 16px;
  animation: sway 3s ease-in-out infinite;
}

.login-header h1 {
  font-size: 1.4rem;
  font-weight: 700;
  margin-bottom: 8px;
}

.login-header p {
  color: var(--text-secondary);
  font-size: 0.95rem;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.input {
  padding: 14px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--bg-base);
  color: var(--text-primary);
  font-size: 1rem;
  font-family: inherit;
  transition: all 0.35s var(--ease-drift);
}

.input:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-bg);
  transform: scale(1.01);
}

.btn-primary {
  padding: 14px 24px;
  border-radius: var(--radius-sm);
  border: none;
  background: var(--accent);
  color: white;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-primary:hover:not(:disabled) {
  background: var(--accent-soft);
  transform: translateY(-3px) scale(1.02);
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35);
  transition: all 0.35s var(--ease-bounce);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-link {
  display: block;
  width: 100%;
  margin-top: 20px;
  padding: 12px;
  background: transparent;
  border: none;
  color: var(--accent-soft);
  font-size: 0.95rem;
  cursor: pointer;
  transition: color 0.2s ease;
}

.btn-link:hover {
  color: var(--accent);
}

.lang-select-top {
  position: absolute;
  top: 20px;
  right: 24px;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text-primary);
  font-size: 0.9rem;
  cursor: pointer;
}

.error {
  color: #f87171;
  font-size: 0.9rem;
}
</style>
