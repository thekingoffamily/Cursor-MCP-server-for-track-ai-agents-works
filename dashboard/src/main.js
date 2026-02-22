import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: () => import('./views/Login.vue'), meta: { guest: true } },
  { path: '/register', component: () => import('./views/Register.vue'), meta: { guest: true } },
  {
    path: '/',
    component: () => import('./layouts/AppLayout.vue'),
    meta: { auth: true },
    children: [
      { path: 'projects', component: () => import('./views/ProjectSelect.vue') },
      { path: 'board', component: () => import('./views/KanbanBoard.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('auth_token')
  if (to.meta.auth && !token) next('/login')
  else if (to.meta.guest && token) next('/projects')
  else if (to.path === '/board' && !to.query.project && !to.query.project_id) next('/projects')
  else next()
})

createApp(App).use(router).mount('#app')
