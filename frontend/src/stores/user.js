import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, register as registerApi, getUserInfo } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const username = computed(() => userInfo.value?.username || '')
  const nickname = computed(() => userInfo.value?.nickname || userInfo.value?.username || '用户')
  const userId = computed(() => userInfo.value?.user_id || '')

  async function login(username, password) {
    const res = await loginApi({ username, password })
    if (res.code === 1000) {
      token.value = res.data.token
      userInfo.value = res.data
      localStorage.setItem('token', res.data.token)
      localStorage.setItem('userInfo', JSON.stringify(res.data))
      return res
    }
    throw new Error(res.message || '登录失败')
  }

  async function register(username, password, nickname) {
    const res = await registerApi({ username, password, nickname })
    if (res.code === 1000) {
      token.value = res.data.token
      userInfo.value = res.data
      localStorage.setItem('token', res.data.token)
      localStorage.setItem('userInfo', JSON.stringify(res.data))
      return res
    }
    throw new Error(res.message || '注册失败')
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  async function fetchUserInfo() {
    if (!token.value) return
    try {
      const res = await getUserInfo()
      if (res.code === 1000) {
        userInfo.value = res.data
      }
    } catch {
      logout()
    }
  }

  function initFromStorage() {
    const saved = localStorage.getItem('userInfo')
    if (saved) {
      try {
        userInfo.value = JSON.parse(saved)
      } catch {
        userInfo.value = null
      }
    }
  }

  initFromStorage()

  return {
    token, userInfo, isLoggedIn, username, nickname, userId,
    login, register, logout, fetchUserInfo
  }
})
