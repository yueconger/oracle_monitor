import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import SQLList from '../views/SQLList.vue'
import SessionList from '../views/SessionList.vue'
import DataDict from '../views/DataDict.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', name: 'Dashboard', component: Dashboard },
  { path: '/sql', name: 'SQLList', component: SQLList },
  { path: '/sessions', name: 'SessionList', component: SessionList },
  { path: '/datadict', name: 'DataDict', component: DataDict },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
