<template>
  <div class="kanban-board">
    <header class="board-header">
      <div class="board-title">
        <h1>{{ projectName }}</h1>
        <p class="board-subtitle">{{ t('boardSubtitle') }}</p>
      </div>
      <button type="button" class="btn btn-primary btn-add" @click="showAddTask = true">
        <span class="btn-icon">+</span>
        {{ t('addTask') }}
      </button>
    </header>

    <div v-if="showAddTask" class="modal" @click.self="showAddTask = false">
      <div class="modal-content" @click.stop>
        <h3>{{ t('newTask') }}</h3>
        <label class="label">{{ t('taskType') }}</label>
        <select v-model="newTask.task_type" class="input">
          <option value="TASK">{{ t('taskTypeTask') }}</option>
          <option value="BUG">{{ t('taskTypeBug') }}</option>
          <option value="IMPROVEMENT">{{ t('taskTypeImprovement') }}</option>
          <option value="REFACTOR">{{ t('taskTypeRefactor') }}</option>
          <option value="RESEARCH">{{ t('taskTypeResearch') }}</option>
        </select>
        <label class="label">{{ t('title') }}</label>
        <input v-model="newTask.title" :placeholder="t('title')" class="input" />
        <label class="label">{{ t('description') }}</label>
        <textarea v-model="newTask.description" :placeholder="t('description')" class="textarea" rows="3" />
        <div class="modal-actions">
          <button type="button" class="btn btn-ghost" @click="showAddTask = false">{{ t('cancel') }}</button>
          <button type="button" class="btn btn-primary" @click="addTask">{{ t('create') }}</button>
        </div>
      </div>
    </div>

    <Transition name="detail">
      <div v-if="showTaskDetail && detailTask" class="modal modal-detail" @click.self="closeTaskDetail">
        <div class="modal-content modal-detail-content" @click.stop>
          <div class="detail-header">
            <h2>{{ t('task') }} #{{ detailTask.id }}</h2>
            <button type="button" class="btn-close" @click="closeTaskDetail" :aria-label="t('close')">×</button>
          </div>
          <div class="detail-body">
            <label class="label">{{ t('taskType') }}</label>
            <select v-if="isSuperuser" v-model="detailTask.task_type" class="input">
              <option value="TASK">{{ t('taskTypeTask') }}</option>
              <option value="BUG">{{ t('taskTypeBug') }}</option>
              <option value="IMPROVEMENT">{{ t('taskTypeImprovement') }}</option>
              <option value="REFACTOR">{{ t('taskTypeRefactor') }}</option>
              <option value="RESEARCH">{{ t('taskTypeResearch') }}</option>
            </select>
            <p v-else class="detail-meta"><span class="detail-meta-label">{{ t('taskType') }}</span> {{ getTaskTypeLabel(detailTask.task_type) }}</p>
            <label class="label">{{ t('title') }}</label>
            <input
              v-model="detailTask.title"
              class="input"
              :readonly="!isSuperuser"
              :class="{ readonly: !isSuperuser }"
            />
            <label class="label">{{ t('description') }}</label>
            <textarea
              v-model="detailTask.description"
              class="textarea"
              rows="4"
              :readonly="!isSuperuser"
              :class="{ readonly: !isSuperuser }"
            />
            <template v-if="isSuperuser">
              <label class="label">{{ t('agent') }}</label>
              <select v-model="detailTask.assigned_agent" class="input">
                <option value="main">main</option>
                <option value="frontend-dev">frontend-dev</option>
                <option value="backend-dev">backend-dev</option>
                <option value="bug-fixer">bug-fixer</option>
                <option value="refactor-agent">refactor-agent</option>
                <option value="test-agent">test-agent</option>
              </select>
              <label class="label">{{ t('status') }}</label>
              <select v-model="detailTask.status" class="input">
                <option value="BACKLOG">{{ getStatusLabel('BACKLOG') }}</option>
                <option value="TODO">{{ getStatusLabel('TODO') }}</option>
                <option value="IN_PROGRESS">{{ getStatusLabel('IN_PROGRESS') }}</option>
                <option value="TESTING">{{ getStatusLabel('TESTING') }}</option>
                <option value="DONE">{{ getStatusLabel('DONE') }}</option>
              </select>
            </template>
            <template v-else>
              <p class="detail-meta"><span class="detail-meta-label">{{ t('status') }}</span> {{ getStatusLabel(detailTask.status) }}</p>
              <p v-if="detailTask.assigned_agent" class="detail-meta">
                <span class="detail-meta-label">{{ t('agent') }}</span> 🤖 {{ detailTask.assigned_agent }}
              </p>
            </template>
            <div v-if="taskHistory.length" class="detail-history">
              <label class="label">{{ t('history') }}</label>
              <ul class="history-list">
                <li v-for="h in taskHistory" :key="h.timestamp + (h.action || '')" class="history-item">
                  <span class="history-action">{{ formatHistoryAction(h) }}</span>
                  <span class="history-meta">
                    {{ h.changed_by ? t('changedBy', { user: h.changed_by }) : '' }}{{ h.changed_by ? ' · ' : '' }}{{ formatHistoryDate(h.timestamp) }}
                  </span>
                </li>
              </ul>
            </div>
            <div v-if="detailTask.status === 'IN_PROGRESS' || detailTask.status === 'TESTING'" class="status-actions">
              <button
                type="button"
                v-if="detailTask.status === 'IN_PROGRESS'"
                class="btn btn-testing"
                @click="changeStatusFromDetail('TESTING')"
              >
                🧪 {{ t('toReview') }}
              </button>
              <button
                type="button"
                v-if="detailTask.status === 'TESTING'"
                class="btn btn-done"
                @click="changeStatusFromDetail('DONE')"
              >
                ✅ {{ t('accept') }}
              </button>
              <button
                type="button"
                v-if="detailTask.status === 'TESTING'"
                class="btn btn-reject"
                @click="changeStatusFromDetail('IN_PROGRESS')"
              >
                ↩️ {{ t('rework') }}
              </button>
            </div>
          </div>
          <div class="detail-actions">
            <button type="button" class="btn btn-ghost" @click="closeTaskDetail">{{ t('close') }}</button>
            <template v-if="isSuperuser">
              <button type="button" class="btn btn-delete" @click="deleteFromDetail">🗑 {{ t('delete') }}</button>
              <button type="button" class="btn btn-primary" @click="saveDetailTask">{{ t('save') }}</button>
            </template>
          </div>
        </div>
      </div>
    </Transition>

    <div class="columns">
      <div
        v-for="status in statuses"
        :key="status"
        class="column"
        :class="[status.toLowerCase().replace('_', '-'), { 'drop-target': dragOverColumn === status }]"
      >
        <div class="column-header">
          <span class="column-badge">{{ getStatusLabel(status) }}</span>
          <span class="column-count">{{ getTasksByStatus(status).length }}</span>
        </div>
        <div
          class="tasks"
          :data-status="status"
          @dragover.prevent="dragOverColumn = status"
          @dragleave="dragOverColumn = null"
          @drop="onDrop($event, status)"
        >
          <TaskCard
            v-for="task in getTasksByStatus(status)"
            :key="task.id"
            :task="task"
            :is-superuser="isSuperuser"
            :dragging="draggingTaskId === task.id"
            @open="openTaskDetail"
            @status-change="updateStatus"
            @edit="openTaskDetail"
            @delete="confirmDeleteTask"
            @drag-start="onDragStart(task)"
            @drag-end="onDragEnd"
          />
        </div>
      </div>
    </div>

    <ConfirmModal
      :show="showConfirmDelete"
      :title="t('deleteTask')"
      :message="confirmDeleteMessage"
      :confirm-text="t('delete')"
      :cancel-text="t('cancel')"
      variant="danger"
      @confirm="executeDelete"
      @cancel="closeConfirmDelete"
    />

    <EventLog :events="recentEvents" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { inject } from 'vue'
import { api, wsConnect } from '../api'
import { useI18n } from '../composables/useI18n'

const { t } = useI18n()
import TaskCard from '../components/TaskCard.vue'
import EventLog from '../components/EventLog.vue'
import ConfirmModal from '../components/ConfirmModal.vue'

const route = useRoute()
const projectId = ref(route.query.project_id ? parseInt(route.query.project_id, 10) : 0)
const projectName = ref(decodeURIComponent(route.query.project || ''))
const tasks = ref([])
const recentEvents = ref([])
const statuses = ['BACKLOG', 'TODO', 'IN_PROGRESS', 'TESTING', 'DONE']
const showAddTask = ref(false)
const newTask = ref({ title: '', description: '', task_type: 'TASK' })
const isSuperuser = ref(false)
const showTaskDetail = ref(false)
const detailTask = ref(null)
const draggingTaskId = ref(null)
const dragOverColumn = ref(null)
const showConfirmDelete = ref(false)
const pendingDelete = ref(null)
const taskHistory = ref([])

const confirmDeleteMessage = computed(() => {
  if (!pendingDelete.value) return ''
  return t('deleteTaskConfirm', { id: pendingDelete.value.id, title: pendingDelete.value.title })
})
let ws = null
const showNotification = inject('showNotification')

onMounted(async () => {
  const me = await api('/api/auth/me')
  if (me.ok) {
    const data = await me.json()
    isSuperuser.value = data.is_superuser === true
  }
  loadTasks()
  connectWebSocket()
})

watch(() => route.query, (q) => {
  projectId.value = q.project_id ? parseInt(q.project_id, 10) : 0
  projectName.value = decodeURIComponent(q.project || '')
  loadTasks()
}, { immediate: false })

onUnmounted(() => {
  if (ws) ws.close()
})

async function loadTasks() {
  const q = projectId.value > 0 ? `project_id=${projectId.value}` : `project=${encodeURIComponent(projectName.value)}`
  const r = await api(`/api/tasks?${q}`)
  if (r.ok) tasks.value = await r.json()
}

function connectWebSocket() {
  ws = wsConnect()
  ws.onmessage = (e) => {
    try {
      const ev = JSON.parse(e.data)
      recentEvents.value.unshift(ev)
      playSound(ev.type)
      if (ev.type === 'task_created' || ev.type === 'status_changed' || ev.type === 'task_updated') loadTasks()
      if (ev.type === 'status_changed' && ev.data?.new_status === 'TESTING') {
        showNotification(`🔔 Задача #${ev.data.task_id} готова к проверке!`, 'testing')
      }
    } catch (_) {}
  }
  ws.onclose = () => setTimeout(connectWebSocket, 3000)
}

function playSound(type) {
  const map = { task_created: 'task-created', status_changed: 'status-changed', comment_added: 'comment-added' }
  const file = map[type]
  if (!file) return
  const extensions = ['mp3', 'm4a', 'ogg']
  function tryPlay(i) {
    if (i >= extensions.length) return
    const audio = new Audio(`/sounds/${file}.${extensions[i]}`)
    audio.currentTime = 0
    audio.play().catch(() => tryPlay(i + 1))
    audio.onerror = () => tryPlay(i + 1)
  }
  try {
    tryPlay(0)
  } catch (_) {}
}

const STATUS_I18N_KEYS = { BACKLOG: 'backlog', TODO: 'todo', IN_PROGRESS: 'inProgress', TESTING: 'testing', DONE: 'done' }
const TASK_TYPE_I18N_KEYS = { TASK: 'taskTypeTask', BUG: 'taskTypeBug', IMPROVEMENT: 'taskTypeImprovement', REFACTOR: 'taskTypeRefactor', RESEARCH: 'taskTypeResearch' }

function getStatusLabel(status) {
  return t(STATUS_I18N_KEYS[status] || status)
}

function getTaskTypeLabel(type) {
  return type ? t(TASK_TYPE_I18N_KEYS[type] || type) : ''
}

function getTasksByStatus(status) {
  return tasks.value.filter((t) => t.status === status)
}

async function updateStatus(taskId, newStatus) {
  const r = await api(`/api/tasks/${taskId}/status`, {
    method: 'PUT',
    body: JSON.stringify({ task_id: taskId, new_status: newStatus }),
  })
  if (r.ok) loadTasks()
}

async function addTask() {
  if (!newTask.value.title.trim()) return
  const payload = {
    title: newTask.value.title.trim(),
    description: newTask.value.description || '',
    task_type: newTask.value.task_type || 'TASK',
  }
  if (projectId.value > 0) {
    payload.project_id = projectId.value
  } else {
    payload.project_name = projectName.value
  }
  const r = await api('/api/tasks', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
  if (r.ok) {
    showAddTask.value = false
    newTask.value = { title: '', description: '', task_type: 'TASK' }
    loadTasks()
  }
}

function openTaskDetail(task) {
  detailTask.value = {
    id: task.id,
    title: task.title,
    description: task.description || '',
    assigned_agent: task.assigned_agent || 'main',
    status: task.status,
    task_type: task.task_type || 'TASK',
  }
  showTaskDetail.value = true
  loadTaskHistory()
}

async function loadTaskHistory() {
  if (!detailTask.value?.id) return
  const r = await api(`/api/tasks/${detailTask.value.id}/history`)
  taskHistory.value = r.ok ? await r.json() : []
}

function closeTaskDetail() {
  showTaskDetail.value = false
  detailTask.value = null
  taskHistory.value = []
}

function formatHistoryAction(h) {
  const a = h.action
  if (a === 'CREATED') return t('changeCreated') + ': ' + (h.new_value || '').slice(0, 50)
  if (a === 'STATUS_CHANGE') return (h.old_value || '') + ' → ' + (h.new_value || '')
  if (a === 'TASK_UPDATED') return t('taskUpdated') + ': ' + (h.new_value || '').slice(0, 60)
  if (a === 'COMMENT_ADDED') return t('changeComment') + ': ' + (h.new_value || '').slice(0, 40)
  return a + ': ' + (h.new_value || '')
}

function formatHistoryDate(ts) {
  if (!ts) return ''
  try {
    const d = new Date(ts)
    return d.toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' })
  } catch (_) { return ts }
}

async function saveDetailTask() {
  if (!detailTask.value?.id) return
  try {
    const r = await api(`/api/tasks/${detailTask.value.id}`, {
      method: 'PUT',
    body: JSON.stringify({
      title: detailTask.value.title,
      description: detailTask.value.description,
      assigned_agent: detailTask.value.assigned_agent,
      status: detailTask.value.status,
      task_type: detailTask.value.task_type,
    }),
    })
    if (r.ok) {
      await loadTasks()
      const updated = tasks.value.find(task => task.id === detailTask.value.id)
      if (updated) detailTask.value = { ...updated }
      loadTaskHistory()
      if (showNotification) showNotification(t('saveSuccess') || 'Сохранено', 'info')
      // Закрываем модалку через 0.6 с, чтобы было видно уведомление
      setTimeout(() => closeTaskDetail(), 600)
    } else {
      const data = await r.json().catch(() => ({}))
      if (showNotification) showNotification(data.detail || t('saveError') || 'Не удалось сохранить', 'error')
    }
  } catch (e) {
    if (showNotification) showNotification(t('saveError') || 'Ошибка при сохранении', 'error')
  }
}

async function changeStatusFromDetail(newStatus) {
  if (!detailTask.value?.id) return
  try {
    const r = await api(`/api/tasks/${detailTask.value.id}/status`, {
      method: 'PUT',
      body: JSON.stringify({ task_id: detailTask.value.id, new_status: newStatus }),
    })
    if (r.ok) {
      await loadTasks()
      const updated = tasks.value.find(task => task.id === detailTask.value.id)
      if (updated) detailTask.value = { ...updated }
      loadTaskHistory()
    } else {
      const data = await r.json().catch(() => ({}))
      showNotification(data.detail || t('saveError') || 'Ошибка', 'error')
    }
  } catch (e) {
    showNotification(t('saveError') || 'Ошибка', 'error')
  }
}

function deleteFromDetail() {
  if (!detailTask.value?.id) return
  pendingDelete.value = { id: detailTask.value.id, title: detailTask.value.title, fromDetail: true }
  showConfirmDelete.value = true
}

function confirmDeleteTask(task) {
  pendingDelete.value = { id: task.id, title: task.title, fromDetail: false }
  showConfirmDelete.value = true
}

function closeConfirmDelete() {
  showConfirmDelete.value = false
  pendingDelete.value = null
}

async function executeDelete() {
  if (!pendingDelete.value) return
  const { id, fromDetail } = pendingDelete.value
  const r = await api(`/api/tasks/${id}`, { method: 'DELETE' })
  if (r.ok) {
    showConfirmDelete.value = false
    pendingDelete.value = null
    if (fromDetail) closeTaskDetail()
    loadTasks()
  }
}

function onDragStart(task) {
  draggingTaskId.value = task.id
}

function onDragEnd() {
  draggingTaskId.value = null
  dragOverColumn.value = null
}

async function onDrop(e, newStatus) {
  dragOverColumn.value = null
  const raw = e.dataTransfer.getData('application/json')
  if (!raw) return
  let payload
  try {
    payload = JSON.parse(raw)
  } catch (_) {
    return
  }
  const taskId = payload.taskId
  if (!taskId) return
  const task = tasks.value.find((t) => t.id === taskId)
  if (!task || task.status === newStatus) return
  const oldStatus = task.status
  // Мгновенное обновление UI (оптимистичное)
  task.status = newStatus
  try {
    const r = await api(`/api/tasks/${taskId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ task_id: taskId, new_status: newStatus }),
    })
    if (!r.ok) {
      task.status = oldStatus
      const data = await r.json().catch(() => ({}))
      if (showNotification) showNotification(data.detail || t('saveError'), 'error')
    }
  } catch (_) {
    task.status = oldStatus
    if (showNotification) showNotification(t('saveError'), 'error')
  }
}
</script>

<style scoped>
.kanban-board {
  min-height: 100%;
  width: 100%;
  max-width: 1400px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}

.board-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 28px;
  animation: slide-up-soft 0.6s var(--ease-bounce);
}

.board-title h1 {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 4px;
  animation: float 5s var(--ease-float) infinite;
}

.board-subtitle {
  color: var(--text-secondary);
  font-size: 0.95rem;
}

.btn-add {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
  white-space: nowrap;
}

.btn-icon {
  font-size: 1.2rem;
  line-height: 1;
}

.btn-primary {
  background: var(--accent);
  color: white;
  padding: 12px 20px;
  border-radius: var(--radius-sm);
  border: none;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.35s var(--ease-bounce);
}

.btn-primary:hover {
  background: var(--accent-soft);
  transform: translateY(-3px) scale(1.03);
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.4);
}

.btn-ghost {
  background: transparent;
  color: var(--text-secondary);
  padding: 12px 20px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.35s var(--ease-drift);
}

.btn-ghost:hover {
  background: var(--bg-elevated);
  color: var(--text-primary);
  transform: translateY(-1px);
}

.columns {
  display: grid;
  grid-template-columns: repeat(5, minmax(200px, 1fr));
  gap: 20px;
  perspective: 1200px;
}

.column {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  min-height: 420px;
  max-height: calc(100vh - 140px);
  min-width: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  animation: slide-up-soft 0.6s var(--ease-bounce) backwards;
  transition: transform 0.4s var(--ease-drift), box-shadow 0.4s ease;
}
.column:nth-child(1) { animation-delay: 0.05s; }
.column:nth-child(2) { animation-delay: 0.1s; }
.column:nth-child(3) { animation-delay: 0.15s; }
.column:nth-child(4) { animation-delay: 0.2s; }
.column:nth-child(5) { animation-delay: 0.25s; }
.column:hover {
  transform: translateY(-4px) rotateY(1deg);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.25);
}
.column.drop-target .tasks {
  background: rgba(99, 102, 241, 0.08);
  border-radius: var(--radius-sm);
  border: 2px dashed rgba(99, 102, 241, 0.4);
  transition: background 0.2s ease, border 0.2s ease;
}

.column-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}

.column-badge {
  font-size: 0.9rem;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 8px;
}

.column-count {
  font-size: 0.85rem;
  color: var(--text-muted);
  background: var(--bg-elevated);
  padding: 4px 10px;
  border-radius: 6px;
}

.column.backlog .column-badge { background: rgba(113, 113, 122, 0.3); color: var(--text-secondary); }
.column.todo .column-badge { background: rgba(239, 68, 68, 0.2); color: #f87171; }
.column.in-progress .column-badge { background: rgba(99, 102, 241, 0.2); color: var(--accent-soft); }
.column.testing .column-badge { background: rgba(234, 179, 8, 0.2); color: var(--warning); }
.column.done .column-badge { background: rgba(34, 197, 94, 0.2); color: var(--success); }

.tasks {
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding-right: 4px;
}

.modal {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 28px;
  width: 100%;
  max-width: 420px;
  animation: wobble-in 0.5s var(--ease-bounce);
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.4), 0 0 60px rgba(99, 102, 241, 0.08);
}

/* Task detail modal */
.modal-detail .modal-detail-content {
  max-width: 520px;
  max-height: 90vh;
  overflow-y: auto;
}

.detail-enter-active,
.detail-leave-active {
  transition: opacity 0.3s var(--ease-drift);
}
.detail-enter-active .modal-detail-content,
.detail-leave-active .modal-detail-content {
  transition: transform 0.4s var(--ease-bounce);
}
.detail-enter-from,
.detail-leave-to {
  opacity: 0;
}
.detail-enter-from .modal-detail-content,
.detail-leave-to .modal-detail-content {
  transform: scale(0.92) translateY(24px);
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border);
}

.detail-header h2 {
  font-size: 1.3rem;
  font-weight: 700;
}

.btn-close {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--text-secondary);
  font-size: 1.5rem;
  line-height: 1;
  cursor: pointer;
  transition: all 0.3s var(--ease-drift);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.btn-close:hover {
  background: var(--bg-elevated);
  color: var(--text-primary);
  border-color: rgba(239, 68, 68, 0.4);
  transform: scale(1.05);
}

.detail-body {
  margin-bottom: 24px;
}

.detail-body .label {
  display: block;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 8px;
  margin-top: 16px;
}

.detail-body .label:first-child {
  margin-top: 0;
}

.detail-body .input.readonly,
.detail-body .textarea.readonly {
  background: var(--bg-card);
  cursor: default;
  border-color: transparent;
}

.detail-meta {
  font-size: 0.95rem;
  color: var(--text-secondary);
  margin-top: 12px;
}

.detail-meta-label {
  color: var(--text-muted);
  font-weight: 500;
  margin-right: 8px;
}

.detail-history {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.history-list {
  list-style: none;
  margin: 0;
  padding: 0;
  font-size: 0.9rem;
}

.history-item {
  padding: 8px 0;
  border-bottom: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-item:last-child {
  border-bottom: none;
}

.history-action {
  color: var(--text-primary);
}

.history-meta {
  font-size: 0.8rem;
  color: var(--text-muted);
}

.status-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.detail-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  flex-wrap: wrap;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.status-actions .btn-testing {
  background: rgba(234, 179, 8, 0.2);
  color: var(--warning);
  padding: 10px 16px;
  border: none;
  border-radius: var(--radius-sm);
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s var(--ease-bounce);
}
.status-actions .btn-testing:hover {
  background: rgba(234, 179, 8, 0.35);
  transform: translateY(-2px);
}

.status-actions .btn-done {
  background: rgba(34, 197, 94, 0.2);
  color: var(--success);
  padding: 10px 16px;
  border: none;
  border-radius: var(--radius-sm);
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s var(--ease-bounce);
}
.status-actions .btn-done:hover {
  background: rgba(34, 197, 94, 0.35);
  transform: translateY(-2px);
}

.status-actions .btn-reject {
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
  padding: 10px 16px;
  border: none;
  border-radius: var(--radius-sm);
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s var(--ease-bounce);
}
.status-actions .btn-reject:hover {
  background: rgba(239, 68, 68, 0.35);
  transform: translateY(-2px);
}

.detail-actions .btn-delete {
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
  padding: 10px 18px;
  border: 1px solid rgba(239, 68, 68, 0.4);
  border-radius: var(--radius-sm);
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s var(--ease-bounce);
}
.detail-actions .btn-delete:hover {
  background: rgba(239, 68, 68, 0.35);
  transform: translateY(-2px);
}

.modal-content h3 {
  margin-bottom: 20px;
  font-size: 1.2rem;
}

.modal-content .input,
.modal-content .textarea,
.modal-content select.input {
  width: 100%;
  padding: 12px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--bg-base);
  color: var(--text-primary);
  font-size: 1rem;
  font-family: inherit;
  margin-bottom: 16px;
  transition: all 0.3s var(--ease-drift);
}

.modal-content .input:focus,
.modal-content .textarea:focus,
.modal-content select.input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 2px var(--accent-bg);
  transform: scale(1.01);
}

.modal-content .textarea {
  resize: vertical;
  min-height: 80px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 20px;
}
</style>
