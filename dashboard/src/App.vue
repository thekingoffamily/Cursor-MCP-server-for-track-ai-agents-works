<template>
  <div id="app">
    <NotificationToast
      v-for="n in notifications"
      :key="n.id"
      :message="n.message"
      :type="n.type"
      @close="removeNotification(n.id)"
    />
    <router-view />
  </div>
</template>

<script setup>
import { ref, provide, computed } from 'vue'
import NotificationToast from './components/NotificationToast.vue'
import { getLocale, setLocale, t as tRaw, LOCALES } from './i18n'

const locale = ref(getLocale())
const notifications = ref([])
let nextId = 0

provide('locale', locale)
provide('setLocale', (code) => {
  if (LOCALES[code]) {
    locale.value = code
    setLocale(code)
  }
})
provide('t', (key, params) => tRaw(locale.value, key, params))
provide('LOCALES', LOCALES)

function showNotification(message, type = 'info') {
  const id = ++nextId
  notifications.value.push({ id, message, type })
  setTimeout(() => removeNotification(id), type === 'testing' ? 10000 : 5000)
}

function removeNotification(id) {
  notifications.value = notifications.value.filter((n) => n.id !== id)
}

provide('showNotification', showNotification)
</script>

<style>
:root {
  --bg-base: #0c0c12;
  --bg-card: rgba(255, 255, 255, 0.03);
  --bg-elevated: rgba(255, 255, 255, 0.05);
  --border: rgba(255, 255, 255, 0.08);
  --text-primary: #f4f4f5;
  --text-secondary: #a1a1aa;
  --text-muted: #71717a;
  --accent: #6366f1;
  --accent-soft: #818cf8;
  --accent-bg: rgba(99, 102, 241, 0.15);
  --success: #22c55e;
  --warning: #eab308;
  --error: #ef4444;
  --radius: 12px;
  --radius-sm: 8px;
  --shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
  --ease-drift: cubic-bezier(0.45, 0.05, 0.55, 0.95);
  --ease-bounce: cubic-bezier(0.34, 1.56, 0.64, 1);
  --ease-float: cubic-bezier(0.37, 0, 0.21, 1);
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  scrollbar-width: none; /* Firefox — без полос прокрутки */
  -ms-overflow-style: none; /* IE/Edge */
}
*::-webkit-scrollbar {
  display: none; /* Chrome, Safari, Opera */
}

body {
  font-family: 'DM Sans', system-ui, sans-serif;
  background: var(--bg-base);
  color: var(--text-primary);
  min-height: 100vh;
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
}

/* Выпадающий список выбора языка: белый фон и тёмный текст (иначе наследуется светлый текст на белом) */
select option {
  background: #ffffff;
  color: #1a1a1a;
}

#app {
  min-height: 100vh;
  position: relative;
}

/* Animated gradient orbs — dreamy background */
#app::before {
  content: '';
  position: fixed;
  top: -30%;
  left: -20%;
  width: 60%;
  height: 60%;
  background: radial-gradient(ellipse at center, rgba(99, 102, 241, 0.08) 0%, transparent 70%);
  animation: orb-drift 18s ease-in-out infinite;
  pointer-events: none;
  z-index: 0;
}
#app::after {
  content: '';
  position: fixed;
  bottom: -20%;
  right: -15%;
  width: 50%;
  height: 50%;
  background: radial-gradient(ellipse at center, rgba(139, 92, 246, 0.06) 0%, transparent 70%);
  animation: orb-drift 22s ease-in-out infinite reverse;
  animation-delay: -5s;
  pointer-events: none;
  z-index: 0;
}

@keyframes orb-drift {
  0%, 100% { transform: translate(0, 0) scale(1); opacity: 1; }
  33% { transform: translate(8%, 5%) scale(1.05); opacity: 0.9; }
  66% { transform: translate(-5%, 8%) scale(0.98); opacity: 1; }
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-6px); }
}

@keyframes sway {
  0%, 100% { transform: rotate(0deg); }
  25% { transform: rotate(1deg); }
  75% { transform: rotate(-1deg); }
}

@keyframes breathe {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.95; transform: scale(1.02); }
}

@keyframes wobble-in {
  0% { transform: scale(0.9) rotate(-2deg); opacity: 0; }
  60% { transform: scale(1.02) rotate(1deg); opacity: 1; }
  100% { transform: scale(1) rotate(0); opacity: 1; }
}

@keyframes slide-up-soft {
  from { transform: translateY(20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

@keyframes glow-pulse {
  0%, 100% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.15); }
  50% { box-shadow: 0 0 40px rgba(99, 102, 241, 0.25); }
}
</style>
