<template>
  <div class="toast" :class="type" @click="$emit('close')">
    <span>{{ message }}</span>
    <button class="close">✕</button>
  </div>
</template>

<script setup>
defineProps({
  message: String,
  type: { type: String, default: 'info' },
})
defineEmits(['close'])
</script>

<style scoped>
.toast {
  position: fixed;
  top: 80px;
  right: 24px;
  padding: 16px 24px;
  border-radius: var(--radius-sm);
  color: white;
  z-index: 9999;
  animation: toast-wobble-in 0.6s var(--ease-bounce);
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  border: 1px solid rgba(255,255,255,0.15);
  box-shadow: var(--shadow);
  transition: transform 0.3s var(--ease-drift);
}
.toast:hover {
  transform: scale(1.03) translateY(-2px);
}
.toast.info { background: var(--accent); }
.toast.success { background: var(--success); }
.toast.warning { background: var(--warning); color: #1a1a2e; }
.toast.testing {
  background: #f97316;
  animation: toast-wobble-in 0.6s var(--ease-bounce), pulse 1.5s 0.6s infinite;
}
.close { background: none; border: none; color: inherit; cursor: pointer; font-size: 18px; opacity: 0.8; }
@keyframes toast-wobble-in {
  0% { transform: translateX(120%) rotate(-5deg); opacity: 0; }
  60% { transform: translateX(-8px) rotate(2deg); opacity: 1; }
  100% { transform: translateX(0) rotate(0); opacity: 1; }
}
@keyframes pulse {
  0%, 100% { opacity: 1; box-shadow: var(--shadow); }
  50% { opacity: 0.9; box-shadow: 0 0 24px rgba(249,115,22,0.5); }
}
</style>
