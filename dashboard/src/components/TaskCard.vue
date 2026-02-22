<template>
  <div
    class="task-card"
    :class="{ dragging }"
    draggable="true"
    @click="$emit('open', task)"
    @dragstart="onDragStart"
    @dragend="onDragEnd"
  >
    <div class="task-body" role="button" tabindex="0" @keydown.enter="$emit('open', task)">
      <div class="task-header">
        <span class="task-id">#{{ task.id }}</span>
        <span class="task-type-badge" :class="(task.task_type || 'TASK').toLowerCase()">{{ getTaskTypeLabel(task.task_type) }}</span>
        <span class="task-status">{{ getStatusLabel(task.status) }}</span>
      </div>
      <h4 class="task-title">{{ task.title }}</h4>
      <p v-if="task.description" class="task-desc">{{ task.description }}</p>
      <div v-if="task.assigned_agent" class="agent-badge">🤖 {{ task.assigned_agent }}</div>
    </div>
    <div v-if="hasActions || isSuperuser" class="actions" @click.stop>
      <template v-if="hasActions">
        <button
          v-if="task.status === 'IN_PROGRESS'"
          @click="$emit('status-change', task.id, 'TESTING')"
          class="btn btn-testing"
        >
          🧪 {{ t('toReview') }}
        </button>
        <button
          v-if="task.status === 'TESTING'"
          @click="$emit('status-change', task.id, 'DONE')"
          class="btn btn-done"
        >
          ✅ {{ t('accept') }}
        </button>
        <button
          v-if="task.status === 'TESTING'"
          @click="$emit('status-change', task.id, 'IN_PROGRESS')"
          class="btn btn-reject"
        >
          ↩️ {{ t('rework') }}
        </button>
      </template>
      <template v-if="isSuperuser">
        <button class="btn btn-edit" @click="$emit('edit', task)">✏️ {{ t('change') }}</button>
        <button class="btn btn-delete" @click="$emit('delete', task)">🗑 {{ t('delete') }}</button>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from '../composables/useI18n'

const { t } = useI18n()
const props = defineProps({ task: Object, isSuperuser: Boolean, dragging: Boolean })

const STATUS_KEYS = { BACKLOG: 'backlog', TODO: 'todo', IN_PROGRESS: 'inProgress', TESTING: 'testing', DONE: 'done' }
const TASK_TYPE_KEYS = { TASK: 'taskTypeTask', BUG: 'taskTypeBug', IMPROVEMENT: 'taskTypeImprovement', REFACTOR: 'taskTypeRefactor', RESEARCH: 'taskTypeResearch' }
function getStatusLabel(status) {
  return t(STATUS_KEYS[status] || status)
}
function getTaskTypeLabel(type) {
  return type ? t(TASK_TYPE_KEYS[type] || type) : t('taskTypeTask')
}
const emit = defineEmits(['status-change', 'edit', 'delete', 'open', 'drag-start', 'drag-end'])

function onDragStart(e) {
  e.dataTransfer.effectAllowed = 'move'
  e.dataTransfer.setData('application/json', JSON.stringify({ taskId: props.task.id }))
  e.dataTransfer.setData('text/plain', String(props.task.id))
  emit('drag-start', props.task)
}

function onDragEnd() {
  emit('drag-end')
}

const hasActions = computed(() => {
  const s = props.task?.status
  return s === 'IN_PROGRESS' || s === 'TESTING'
})
</script>

<style scoped>
.task-card {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 16px;
  transition: all 0.4s var(--ease-drift);
  min-width: 0;
  overflow: hidden;
  transform-style: preserve-3d;
  animation: slide-up-soft 0.5s var(--ease-bounce) backwards;
  cursor: pointer;
}

.task-body {
  outline: none;
}
.task-card:nth-child(1) { animation-delay: 0.02s; }
.task-card:nth-child(2) { animation-delay: 0.04s; }
.task-card:nth-child(3) { animation-delay: 0.06s; }
.task-card:nth-child(4) { animation-delay: 0.08s; }
.task-card:nth-child(5) { animation-delay: 0.1s; }
.task-card:nth-child(6) { animation-delay: 0.12s; }
.task-card:nth-child(n+7) { animation-delay: 0.14s; }

.task-card:hover {
  border-color: rgba(99, 102, 241, 0.4);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25), 0 0 30px rgba(99, 102, 241, 0.1);
  transform: translateY(-4px) rotateX(2deg) rotateY(-1deg) scale(1.02);
}

.task-card.dragging {
  opacity: 0.5;
  transform: scale(0.98);
  cursor: grabbing;
}

.task-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}

.task-id {
  color: var(--accent-soft);
  font-weight: 700;
  font-size: 0.85rem;
}

.task-type-badge {
  font-size: 0.7rem;
  padding: 2px 8px;
  border-radius: 6px;
  font-weight: 600;
  background: rgba(99, 102, 241, 0.2);
  color: var(--accent-soft);
}
.task-type-badge.bug { background: rgba(239, 68, 68, 0.2); color: #f87171; }
.task-type-badge.improvement { background: rgba(34, 197, 94, 0.2); color: var(--success); }
.task-type-badge.refactor { background: rgba(234, 179, 8, 0.2); color: var(--warning); }
.task-type-badge.research { background: rgba(139, 92, 246, 0.2); color: #a78bfa; }

.task-status {
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-left: auto;
}

.task-title {
  font-size: 0.95rem;
  font-weight: 600;
  margin-bottom: 8px;
  line-height: 1.4;
  word-break: break-word;
  overflow-wrap: break-word;
}

.task-desc {
  font-size: 0.85rem;
  color: var(--text-secondary);
  line-height: 1.4;
  margin-bottom: 10px;
  word-break: break-word;
  overflow-wrap: break-word;
}

.agent-badge {
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-bottom: 12px;
}

.actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn {
  padding: 8px 14px;
  border: none;
  border-radius: 8px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s var(--ease-bounce);
}

.btn:hover {
  transform: translateY(-2px) scale(1.05);
}

.btn-testing {
  background: rgba(234, 179, 8, 0.2);
  color: var(--warning);
}

.btn-testing:hover {
  background: rgba(234, 179, 8, 0.3);
}

.btn-done {
  background: rgba(34, 197, 94, 0.2);
  color: var(--success);
}

.btn-done:hover {
  background: rgba(34, 197, 94, 0.3);
}

.btn-reject {
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
}

.btn-reject:hover {
  background: rgba(239, 68, 68, 0.3);
}

.btn-edit {
  background: rgba(99, 102, 241, 0.2);
  color: var(--accent-soft);
}

.btn-edit:hover {
  background: rgba(99, 102, 241, 0.3);
}

.btn-delete {
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
}

.btn-delete:hover {
  background: rgba(239, 68, 68, 0.3);
}
</style>
