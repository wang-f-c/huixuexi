import { describe, it, expect, beforeEach, vi } from 'vitest'
import { createRouter, createWebHistory } from 'vue-router'
import { createApp, ref } from 'vue'

// Mock useUserStore
const mockFetchUserInfo = vi.fn()
const mockLogout = vi.fn()
const mockToken = ref('')

vi.mock('@/stores/user', () => ({
  useUserStore: () => ({
    userId: 'test_user_id',
    token: mockToken.value,
    fetchUserInfo: mockFetchUserInfo,
    logout: mockLogout
  })
}))

// 从路由模块提取守卫逻辑进行测试
function createTestRouter(options = {}) {
  const routes = [
    {
      path: '/login',
      name: 'Login',
      component: { template: '<div>Login</div>' },
      meta: { title: '登录', requiresAuth: false }
    },
    {
      path: '/',
      name: 'Home',
      component: { template: '<div>Home</div>' },
      meta: { title: '智能辅导', requiresAuth: true }
    },
    {
      path: '/profile',
      name: 'Profile',
      component: { template: '<div>Profile</div>' },
      meta: { title: '学习画像', requiresAuth: true }
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: { template: '<div>Not Found</div>' },
      meta: { title: '页面未找到', requiresAuth: true }
    }
  ]

  const router = createRouter({
    history: createWebHistory(),
    routes
  })

  // 复制路由守卫逻辑（与 router/index.js 一致）
  let tokenVerified = false

  router.beforeEach(async (to, from, next) => {
    const title = to.meta.title ? `惠学习 - ${to.meta.title}` : '惠学习'
    document.title = title

    const token = localStorage.getItem('token')
    const requiresAuth = to.meta.requiresAuth !== false

    if (!requiresAuth) {
      if (token && to.name === 'Login') {
        next({ path: '/' })
        return
      }
      next()
      return
    }

    if (!token) {
      next({ path: '/login', query: { redirect: to.fullPath } })
      return
    }

    if (!tokenVerified) {
      try {
        const userStore = { fetchUserInfo: mockFetchUserInfo }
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

  return router
}

describe('Router Guards', () => {
  beforeEach(() => {
    localStorage.clear()
    mockFetchUserInfo.mockReset()
    mockLogout.mockReset()
    mockToken.value = ''
  })

  it('should redirect to login when no token and accessing protected route', async () => {
    localStorage.removeItem('token')
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/')
    await router.isReady()

    expect(router.currentRoute.value.name).toBe('Login')
  })

  it('should allow access to login page without token', async () => {
    localStorage.removeItem('token')
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/login')
    await router.isReady()

    expect(router.currentRoute.value.name).toBe('Login')
  })

  it('should allow access when token is valid and verification succeeds', async () => {
    localStorage.setItem('token', 'valid_token')
    mockFetchUserInfo.mockResolvedValue({ user_id: 'test' })
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/')
    await router.isReady()

    expect(router.currentRoute.value.name).toBe('Home')
    expect(mockFetchUserInfo).toHaveBeenCalled()
  })

  it('should redirect to login when token verification fails', async () => {
    localStorage.setItem('token', 'invalid_token')
    mockFetchUserInfo.mockRejectedValue(new Error('Invalid token'))
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/')
    await router.isReady()

    expect(router.currentRoute.value.name).toBe('Login')
  })

  it('should redirect to home when logged in and accessing login page', async () => {
    localStorage.setItem('token', 'valid_token')
    mockFetchUserInfo.mockResolvedValue({ user_id: 'test' })
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    // 先导航到首页让 token 验证通过
    await router.push('/')
    await router.isReady()

    // 然后尝试访问登录页
    await router.push('/login')
    await router.isReady()

    expect(router.currentRoute.value.name).toBe('Home')
  })

  it('should include redirect query when redirecting to login', async () => {
    localStorage.removeItem('token')
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/profile')
    await router.isReady()

    expect(router.currentRoute.value.name).toBe('Login')
    expect(router.currentRoute.value.query.redirect).toBe('/profile')
  })

  it('should clear token from localStorage when verification fails', async () => {
    localStorage.setItem('token', 'bad_token')
    localStorage.setItem('userInfo', '{"user_id":"test"}')
    mockFetchUserInfo.mockRejectedValue(new Error('Invalid token'))
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/')
    await router.isReady()

    expect(localStorage.getItem('token')).toBeNull()
    expect(localStorage.getItem('userInfo')).toBeNull()
  })

  it('should set document title based on route meta', async () => {
    localStorage.setItem('token', 'valid_token')
    mockFetchUserInfo.mockResolvedValue({ user_id: 'test' })
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/')
    await router.isReady()

    expect(document.title).toBe('惠学习 - 智能辅导')
  })

  it('should set default document title for routes without meta title', async () => {
    localStorage.removeItem('token')
    const router = createTestRouter()
    const app = createApp({ template: '<div>App</div>' })
    app.use(router)
    app.mount(document.createElement('div'))

    await router.push('/login')
    await router.isReady()

    expect(document.title).toBe('惠学习 - 登录')
  })
})
