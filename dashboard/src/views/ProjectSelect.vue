<template>
  <div class="project-select">
    <AlertModal
      :show="showAlert"
      :title="t('error')"
      :message="alertMessage"
      type="error"
      @close="showAlert = false"
    />
    <div class="page-header">
      <h1>{{ t('projects') }}</h1>
      <p class="subtitle">{{ t('selectProjectSubtitle') }}</p>
    </div>
    <div class="card projects-card">
      <label class="label">{{ t('selectProject') }}</label>
      <select v-model="selectedProject" @change="goToBoard" class="select">
        <option value="">{{ t('selectProjectPlaceholder') }}</option>
        <option v-for="p in projects" :key="p.id" :value="p.owner ? `${p.id}` : p.name">
          {{ p.name }}{{ p.owner ? ` (${p.owner})` : '' }}
        </option>
      </select>
    </div>
    <div class="card create-card">
      <label class="label">{{ t('createNewProject') }}</label>
      <div class="create-row">
        <input v-model="newProjectName" :placeholder="t('projectName')" class="input" />
        <button class="btn btn-primary" @click="createProject">{{ t('create') }}</button>
      </div>
    </div>
    <div class="card changes-card">
      <label class="label">{{ t('lastChanges') }}</label>
      <div class="changes-list">
        <div v-if="recentChanges.length === 0" class="changes-empty">{{ t('noChanges') }}</div>
        <div
          v-for="(item, i) in recentChanges"
          :key="item.id"
          class="changes-item"
        >
          <span class="changes-type">{{ formatChangeType(item.action) }}</span>
          <span class="changes-data">{{ formatChange(item) }}</span>
          <span class="changes-project">{{ item.project_name }}</span>
          <span class="changes-time">{{ formatTime(item.timestamp) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import AlertModal from '../components/AlertModal.vue'
import { useI18n } from '../composables/useI18n'

const { t } = useI18n()

const projects = ref([])
const showAlert = ref(false)
const alertMessage = ref('')
const selectedProject = ref('')
const newProjectName = ref('')
const recentChanges = ref([])
const router = useRouter()

onMounted(async () => {
  await loadProjects()
  await loadRecentChanges()
})

async function loadProjects() {
  const r = await api('/api/projects')
  if (r.ok) projects.value = await r.json()
}

async function loadRecentChanges() {
  const r = await api('/api/recent-changes?limit=10')
  if (r.ok) recentChanges.value = await r.json()
}

function formatChangeType(action) {
  const map = { CREATED: t('changeCreated'), STATUS_CHANGE: t('changeStatus'), COMMENT_ADDED: t('changeComment') }
  return map[action] || action
}

function formatChange(item) {
  if (item.action === 'CREATED') return `#${item.task_id} "${item.title}"`
  if (item.action === 'STATUS_CHANGE') return `#${item.task_id} ${item.old_value} → ${item.new_value}`
  if (item.action === 'COMMENT_ADDED') return `#${item.task_id} ${(item.new_value || '').slice(0, 40)}`
  return `#${item.task_id}`
}

function formatTime(ts) {
  if (!ts) return ''
  const s = String(ts)
  return s.length >= 19 ? s.slice(11, 19) : s
}

async function createProject() {
  if (!newProjectName.value.trim()) return
  const r = await api('/api/projects', {
    method: 'POST',
    body: JSON.stringify({ name: newProjectName.value.trim() }),
  })
  const data = await r.json()
  if (!r.ok) {
    alertMessage.value = data.detail || t('error')
    showAlert.value = true
  } else {
    await loadProjects()
    await loadRecentChanges()
    newProjectName.value = ''
  }
}

function goToBoard() {
  if (!selectedProject.value) return
  const p = projects.value.find(pr => (pr.owner ? `${pr.id}` : pr.name) === selectedProject.value)
  if (p?.owner) {
    router.push(`/board?project_id=${p.id}&project=${encodeURIComponent(p.name + ' (' + p.owner + ')')}`)
  } else {
    router.push(`/board?project=${encodeURIComponent(selectedProject.value)}`)
  }
}
</script>

<style scoped>
.project-select {
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}

.page-header {
  margin-bottom: 32px;
  text-align: center;
  animation: slide-up-soft 0.5s var(--ease-bounce);
}

.page-header h1 {
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 8px;
}

.subtitle {
  color: var(--text-secondary);
  font-size: 1rem;
}

.card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  margin-bottom: 20px;
  animation: slide-up-soft 0.6s var(--ease-bounce) backwards;
  transition: all 0.4s var(--ease-drift);
}
.projects-card { animation-delay: 0.08s; }
.create-card { animation-delay: 0.16s; }
.changes-card { animation-delay: 0.24s; }
.card:hover {
  transform: translateY(-4px) rotate(0.5deg);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.2);
  border-color: rgba(99, 102, 241, 0.2);
}

.projects-card .select {
  width: 100%;
  padding: 14px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--bg-base);
  color: var(--text-primary);
  font-size: 1rem;
  font-family: inherit;
}

.projects-card .select:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-bg);
}

.label {
  display: block;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.create-row {
  display: flex;
  gap: 12px;
}

.create-row .input {
  flex: 1;
  padding: 14px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--bg-base);
  color: var(--text-primary);
  font-size: 1rem;
  font-family: inherit;
}

.create-row .input:focus {
  outline: none;
  border-color: var(--accent);
}

.btn {
  padding: 14px 24px;
  border-radius: var(--radius-sm);
  border: none;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-primary {
  background: var(--accent);
  color: white;
}

.btn-primary:hover {
  background: var(--accent-soft);
  transform: translateY(-3px) scale(1.03);
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35);
  transition: all 0.35s var(--ease-bounce);
}

.changes-list {
  max-height: 320px;
  overflow-y: auto;
}

.changes-empty {
  color: var(--text-muted);
  font-size: 0.9rem;
  padding: 16px 0;
}

.changes-item {
  display: grid;
  grid-template-columns: auto 1fr auto auto;
  gap: 12px;
  align-items: baseline;
  padding: 10px 0;
  border-bottom: 1px solid var(--border);
  font-size: 0.85rem;
}
.changes-item:last-child {
  border-bottom: none;
}

.changes-type {
  color: var(--accent-soft);
  font-weight: 600;
  white-space: nowrap;
}

.changes-data {
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.changes-project {
  color: var(--text-muted);
  font-size: 0.8rem;
  white-space: nowrap;
}

.changes-time {
  color: var(--text-muted);
  font-size: 0.75rem;
}
</style>
