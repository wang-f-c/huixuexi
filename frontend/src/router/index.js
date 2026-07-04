import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/pages/LoginPage.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    name: 'Home',
    component: () => import('@/pages/DashboardPage.vue'),
    meta: { title: '学习仪表盘', requiresAuth: true }
  },
  {
    path: '/chat',
    name: 'Chat',
    component: () => import('@/pages/HomePage.vue'),
    meta: { title: '智能辅导', requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/pages/ProfilePage.vue'),
    meta: { title: '学习画像', requiresAuth: true }
  },
  {
    path: '/resources',
    name: 'Resources',
    component: () => import('@/pages/ResourceCenterPage.vue'),
    meta: { title: '资源中心', requiresAuth: true }
  },
  {
    path: '/learning-path',
    name: 'LearningPath',
    component: () => import('@/pages/LearningPathPage.vue'),
    meta: { title: '学习路径', requiresAuth: true }
  },
  {
    path: '/knowledge',
    name: 'Knowledge',
    component: () => import('@/pages/KnowledgePage.vue'),
    meta: { title: '知识库管理', requiresAuth: true }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('@/pages/SettingsPage.vue'),
    meta: { title: '系统设置', requiresAuth: true }
  },
  {
    path: '/assessment',
    name: 'Assessment',
    component: () => import('@/pages/AssessmentPage.vue'),
    meta: { title: '学习报告', requiresAuth: true }
  },

  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/pages/NotFoundPage.vue'),
    meta: { title: '页面未找到', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 是否已验证过token
let tokenVerified = false

router.beforeEach(async (to, from, next) => {
  const title = to.meta.title ? `惠学习 - ${to.meta.title}` : '惠学习'
  document.title = title

  const token = localStorage.getItem('token')
  const requiresAuth = to.meta.requiresAuth !== false

  if (!requiresAuth) {
    // 访问登录页时清除可能存在的旧无效token，避免路由循环
    if (to.name === 'Login') {
      const oldToken = localStorage.getItem('token')
      if (oldToken) {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        tokenVerified = false
      }
    }
    next()
    return
  }

  if (!token) {
    next({ path: '/login', query: { redirect: to.fullPath } })
    return
  }

  // 首次进入或刷新页面时验证token有效性
  if (!tokenVerified) {
    try {
      const userStore = useUserStore()
      await userStore.fetchUserInfo()
      tokenVerified = true
    } catch {
      tokenVerified = false
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      next({ path: '/login', query: { redirect: to.fullPath } })
      return
    }
  }

  next()
})

export default router
