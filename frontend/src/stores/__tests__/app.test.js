import { describe, it, expect, vi, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'

vi.mock('@/api/chat', () => ({
  getModelStatus: vi.fn().mockResolvedValue({ data: {} })
}))

import { useAppStore } from '@/stores/app'

describe('useAppStore - 主题色管理', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    document.documentElement.style.cssText = ''
  })

  it('默认主题色为 #409eff', () => {
    const store = useAppStore()
    expect(store.themeColor).toBe('#409eff')
  })

  it('从 localStorage 读取已保存的主题色', () => {
    localStorage.setItem('themeColor', '#67c23a')
    const store = useAppStore()
    expect(store.themeColor).toBe('#67c23a')
  })

  it('setThemeColor 更新主题色并写入 localStorage', () => {
    const store = useAppStore()
    store.setThemeColor('#f56c6c')
    expect(store.themeColor).toBe('#f56c6c')
    expect(localStorage.getItem('themeColor')).toBe('#f56c6c')
  })

  it('setThemeColor 设置 --el-color-primary CSS 变量', () => {
    const store = useAppStore()
    store.setThemeColor('#722ed1')
    const primary = document.documentElement.style.getPropertyValue('--el-color-primary')
    expect(primary).toBe('#722ed1')
  })

  it('setThemeColor 生成浅色变体 CSS 变量', () => {
    const store = useAppStore()
    store.setThemeColor('#409eff')
    const light3 = document.documentElement.style.getPropertyValue('--el-color-primary-light-3')
    const light9 = document.documentElement.style.getPropertyValue('--el-color-primary-light-9')
    expect(light3).toMatch(/^#/)
    expect(light9).toMatch(/^#/)
    expect(light3).not.toBe('')
    expect(light9).not.toBe('')
  })

  it('setThemeColor 生成深色变体 CSS 变量', () => {
    const store = useAppStore()
    store.setThemeColor('#409eff')
    const dark2 = document.documentElement.style.getPropertyValue('--el-color-primary-dark-2')
    expect(dark2).toMatch(/^#/)
    expect(dark2).not.toBe('')
  })

  it('store 初始化时自动应用当前主题色', () => {
    localStorage.setItem('themeColor', '#13c2c2')
    const store = useAppStore()
    const primary = document.documentElement.style.getPropertyValue('--el-color-primary')
    expect(primary).toBe('#13c2c2')
    expect(store.themeColor).toBe('#13c2c2')
  })
})

describe('useAppStore - 侧边栏折叠', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
  })

  it('默认未折叠 (false)', () => {
    const store = useAppStore()
    expect(store.sidebarCollapsed).toBe(false)
  })

  it('从 localStorage 读取已保存的折叠状态', () => {
    localStorage.setItem('sidebarCollapsed', 'true')
    const store = useAppStore()
    expect(store.sidebarCollapsed).toBe(true)
  })

  it('toggleSidebar 切换折叠状态并写入 localStorage', () => {
    const store = useAppStore()
    expect(store.sidebarCollapsed).toBe(false)
    store.toggleSidebar()
    expect(store.sidebarCollapsed).toBe(true)
    expect(localStorage.getItem('sidebarCollapsed')).toBe('true')
    store.toggleSidebar()
    expect(store.sidebarCollapsed).toBe(false)
    expect(localStorage.getItem('sidebarCollapsed')).toBe('false')
  })
})

describe('useAppStore - 暗黑模式管理', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    document.documentElement.classList.remove('dark-mode')
    document.documentElement.style.cssText = ''
  })

  it('默认为白天模式 (isDarkMode = false)', () => {
    const store = useAppStore()
    expect(store.isDarkMode).toBe(false)
  })

  it('从 localStorage 读取已保存的暗黑模式状态', () => {
    localStorage.setItem('darkMode', 'true')
    const store = useAppStore()
    expect(store.isDarkMode).toBe(true)
  })

  it('setDarkMode(true) 开启暗黑模式并写入 localStorage', () => {
    const store = useAppStore()
    expect(store.isDarkMode).toBe(false)
    store.setDarkMode(true)
    expect(store.isDarkMode).toBe(true)
    expect(localStorage.getItem('darkMode')).toBe('true')
  })

  it('setDarkMode(false) 关闭暗黑模式并写入 localStorage', () => {
    localStorage.setItem('darkMode', 'true')
    const store = useAppStore()
    expect(store.isDarkMode).toBe(true)
    store.setDarkMode(false)
    expect(store.isDarkMode).toBe(false)
    expect(localStorage.getItem('darkMode')).toBe('false')
  })

  it('setDarkMode(true) 为 documentElement 添加 dark-mode 类', () => {
    const store = useAppStore()
    expect(document.documentElement.classList.contains('dark-mode')).toBe(false)
    store.setDarkMode(true)
    expect(document.documentElement.classList.contains('dark-mode')).toBe(true)
  })

  it('setDarkMode(false) 移除 documentElement 的 dark-mode 类', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    expect(document.documentElement.classList.contains('dark-mode')).toBe(true)
    store.setDarkMode(false)
    expect(document.documentElement.classList.contains('dark-mode')).toBe(false)
  })

  it('开启暗黑模式时设置深色背景 CSS 变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    const bgPrimary = document.documentElement.style.getPropertyValue('--bg-primary')
    const bgSecondary = document.documentElement.style.getPropertyValue('--bg-secondary')
    expect(bgPrimary).toBe('#1e1e2e')
    expect(bgSecondary).toBe('#2a2a3c')
  })

  it('开启暗黑模式时设置浅色文字 CSS 变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    const textPrimary = document.documentElement.style.getPropertyValue('--text-primary')
    const textSecondary = document.documentElement.style.getPropertyValue('--text-secondary')
    expect(textPrimary).toBe('#e8e8ec')
    expect(textSecondary).toBe('#a8a8b8')
  })

  it('开启暗黑模式时设置边框 CSS 变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    const borderColor = document.documentElement.style.getPropertyValue('--border-color')
    const borderLight = document.documentElement.style.getPropertyValue('--border-light')
    const borderLighter = document.documentElement.style.getPropertyValue('--border-lighter')
    expect(borderColor).toBe('#3a3a4e')
    expect(borderLight).toBe('#383848')
    expect(borderLighter).toBe('#323240')
  })

  it('开启暗黑模式时覆盖 Element Plus 背景 CSS 变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    const elBgColor = document.documentElement.style.getPropertyValue('--el-bg-color')
    const elBgPage = document.documentElement.style.getPropertyValue('--el-bg-color-page')
    const elBgOverlay = document.documentElement.style.getPropertyValue('--el-bg-color-overlay')
    const elFillBlank = document.documentElement.style.getPropertyValue('--el-fill-color-blank')
    expect(elBgColor).toBe('#2a2a3c')
    expect(elBgPage).toBe('#1e1e2e')
    expect(elBgOverlay).toBe('#2a2a3c')
    expect(elFillBlank).toBe('#2a2a3c')
  })

  it('开启暗黑模式时覆盖 Element Plus 文字 CSS 变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    const elTextPrimary = document.documentElement.style.getPropertyValue('--el-text-color-primary')
    const elTextRegular = document.documentElement.style.getPropertyValue('--el-text-color-regular')
    const elTextSecondary = document.documentElement.style.getPropertyValue('--el-text-color-secondary')
    expect(elTextPrimary).toBe('#e8e8ec')
    expect(elTextRegular).toBe('#c8c8d4')
    expect(elTextSecondary).toBe('#a8a8b8')
  })

  it('开启暗黑模式时覆盖 Element Plus 边框 CSS 变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    const elBorder = document.documentElement.style.getPropertyValue('--el-border-color')
    const elBorderLight = document.documentElement.style.getPropertyValue('--el-border-color-light')
    const elBorderLighter = document.documentElement.style.getPropertyValue('--el-border-color-lighter')
    expect(elBorder).toBe('#3a3a4e')
    expect(elBorderLight).toBe('#383848')
    expect(elBorderLighter).toBe('#323240')
  })

  it('关闭暗黑模式时清除 Element Plus 暗黑模式变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    store.setDarkMode(false)
    const elBgColor = document.documentElement.style.getPropertyValue('--el-bg-color')
    const elTextPrimary = document.documentElement.style.getPropertyValue('--el-text-color-primary')
    const elBorder = document.documentElement.style.getPropertyValue('--el-border-color')
    expect(elBgColor).toBe('')
    expect(elTextPrimary).toBe('')
    expect(elBorder).toBe('')
  })

  it('关闭暗黑模式时恢复白天背景 CSS 变量', () => {
    const store = useAppStore()
    store.setDarkMode(true)
    store.setDarkMode(false)
    const bgPrimary = document.documentElement.style.getPropertyValue('--bg-primary')
    const textPrimary = document.documentElement.style.getPropertyValue('--text-primary')
    expect(bgPrimary).toBe('#f5f7fa')
    expect(textPrimary).toBe('#303133')
  })

  it('store 初始化时自动应用已保存的暗黑模式', () => {
    localStorage.setItem('darkMode', 'true')
    const store = useAppStore()
    expect(store.isDarkMode).toBe(true)
    expect(document.documentElement.classList.contains('dark-mode')).toBe(true)
  })
})

describe('useAppStore - 颜色工具函数', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    document.documentElement.style.cssText = ''
  })

  it('浅色变体颜色比原色更亮', () => {
    const store = useAppStore()
    store.setThemeColor('#000000')
    const light9 = document.documentElement.style.getPropertyValue('--el-color-primary-light-9')
    expect(light9).toBe('#e6e6e6')
  })

  it('深色变体颜色比原色更暗', () => {
    const store = useAppStore()
    store.setThemeColor('#ffffff')
    const dark2 = document.documentElement.style.getPropertyValue('--el-color-primary-dark-2')
    expect(dark2).toBe('#cccccc')
  })
})
