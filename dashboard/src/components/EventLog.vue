<template>
  <div class="event-log" v-if="events.length">
    <h3>📜 {{ t('lastEvents') }}</h3>
    <div class="list">
      <div v-for="(ev, i) in events.slice(0, 10)" :key="i" class="event-item">
        <span class="type">{{ ev.type }}</span>
        <span class="data">{{ formatEvent(ev) }}</span>
        <span class="time">{{ ev.timestamp?.slice(11, 19) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from '../composables/useI18n'

const { t } = useI18n()

defineProps({
  events: { type: Array, default: () => [] },
})

function formatEvent(ev) {
  const d = ev.data || {}
  if (ev.type === 'task_created') return `#${d.task_id} "${d.title}"`
  if (ev.type === 'status_changed') return `#${d.task_id} ${d.old_status} → ${d.new_status}`
  if (ev.type === 'comment_added') return `#${d.task_id} ${d.author}`
  return JSON.stringify(d).slice(0, 60)
}
</script>

<style scoped>
.event-log {
  position: fixed;
  bottom: 24px;
  right: 24px;
  width: 320px;
  max-height: 220px;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px;
  overflow: hidden;
  box-shadow: var(--shadow);
  animation: slide-up-soft 0.5s var(--ease-bounce);
  transition: transform 0.35s var(--ease-drift);
}
.event-log:hover {
  transform: translateY(-4px) scale(1.02);
}

.event-log h3 {
  font-size: 0.9rem;
  font-weight: 600;
  margin-bottom: 12px;
}

.list {
  max-height: 180px;
  overflow-y: auto;
}

.event-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px 0;
  border-bottom: 1px solid var(--border);
  font-size: 0.8rem;
  animation: slide-up-soft 0.4s var(--ease-bounce) backwards;
}
.event-item:nth-child(1) { animation-delay: 0.02s; }
.event-item:nth-child(2) { animation-delay: 0.04s; }
.event-item:nth-child(3) { animation-delay: 0.06s; }
.event-item:nth-child(4) { animation-delay: 0.08s; }
.event-item:nth-child(5) { animation-delay: 0.1s; }
.event-item:nth-child(6) { animation-delay: 0.12s; }
.event-item:nth-child(n+7) { animation-delay: 0.14s; }

.event-item:last-child {
  border-bottom: none;
}

.type {
  color: var(--accent-soft);
  font-weight: 600;
}

.data {
  color: var(--text-secondary);
}

.time {
  color: var(--text-muted);
  font-size: 0.75rem;
}
</style>
