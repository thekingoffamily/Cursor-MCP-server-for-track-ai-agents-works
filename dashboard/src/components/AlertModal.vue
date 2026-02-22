<template>
  <Transition name="modal">
    <div v-if="show" class="modal-overlay" @click.self="$emit('close')">
      <div class="modal-box" :class="type">
        <h3 class="modal-title">{{ title }}</h3>
        <p class="modal-message">{{ message }}</p>
        <div class="modal-actions">
          <button class="btn btn-ok" @click="$emit('close')">OK</button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
defineProps({
  show: Boolean,
  title: { type: String, default: 'Уведомление' },
  message: { type: String, default: '' },
  type: { type: String, default: 'info' }, // info | error | warning
})
defineEmits(['close'])
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1100;
}

.modal-box {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  width: 100%;
  max-width: 400px;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.4);
  animation: wobble-in 0.4s var(--ease-bounce);
}

.modal-box.error {
  border-color: rgba(239, 68, 68, 0.4);
}
.modal-box.error .modal-title {
  color: #f87171;
}

.modal-box.warning {
  border-color: rgba(234, 179, 8, 0.4);
}
.modal-box.warning .modal-title {
  color: var(--warning);
}

.modal-title {
  font-size: 1.15rem;
  font-weight: 700;
  margin-bottom: 12px;
}

.modal-message {
  color: var(--text-secondary);
  font-size: 0.95rem;
  line-height: 1.5;
  margin-bottom: 24px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
}

.btn-ok {
  padding: 10px 24px;
  border-radius: var(--radius-sm);
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s var(--ease-drift);
  border: none;
  background: var(--accent);
  color: white;
}

.btn-ok:hover {
  background: var(--accent-soft);
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(99, 102, 241, 0.35);
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.25s var(--ease-drift);
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
.modal-enter-active .modal-box,
.modal-leave-active .modal-box {
  transition: transform 0.3s var(--ease-bounce);
}
.modal-enter-from .modal-box,
.modal-leave-to .modal-box {
  transform: scale(0.95) translateY(10px);
}
</style>
