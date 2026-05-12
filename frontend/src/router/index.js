import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  // ===== 移动端路由 =====
  {
    path: '/',
    component: () => import('../views/Home.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/record' },
      { path: '/record', name: 'Record', component: () => import('../views/Record.vue') },
      { path: '/other-work', name: 'OtherWork', component: () => import('../views/OtherWork.vue') },
      { path: '/my-stats', name: 'MyStats', component: () => import('../views/MyStats.vue') }
    ]
  },
  {
    path: '/admin',
    component: () => import('../views/admin/Layout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: 'users', name: 'AdminUsers', component: () => import('../views/admin/Users.vue') },
      { path: 'products', name: 'AdminProducts', component: () => import('../views/admin/Products.vue') },
      { path: 'stats', name: 'AdminStats', component: () => import('../views/admin/Stats.vue') }
    ]
  },
  // ===== PC 端路由 =====
  {
    path: '/pc',
    name: 'PcDashboard',
    component: () => import('../views/pc/Dashboard.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/pc/admin',
    component: () => import('../views/admin/Layout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: 'users', name: 'PcAdminUsers', component: () => import('../views/admin/Users.vue') },
      { path: 'products', name: 'PcAdminProducts', component: () => import('../views/admin/Products.vue') },
      { path: 'stats', name: 'PcAdminStats', component: () => import('../views/admin/Stats.vue') }
    ]
  },
  {
    path: '/pc/work-record',
    name: 'PcWorkRecord',
    component: () => import('../views/pc/WorkRecordTable.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/pc/stats',
    name: 'PcStats',
    component: () => import('../views/pc/Stats.vue'),
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/pc/admin',
    component: () => import('../views/admin/Layout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: 'users', name: 'PcAdminUsers', component: () => import('../views/admin/Users.vue') },
      { path: 'products', name: 'PcAdminProducts', component: () => import('../views/admin/Products.vue') },
      { path: 'stats', name: 'PcAdminStats', component: () => import('../views/admin/Stats.vue') }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else if (to.meta.requiresAdmin) {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    if (user.role !== 'admin') {
      next('/')
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router
