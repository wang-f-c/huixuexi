import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getModelStatus } from '@/api/chat'

function hexToRgb(hex) {
  const cleaned = hex.replace('#', '')
  const num = parseInt(cleaned, 16)
  return {
    r: (num >> 16) & 255,
    g: (num >> 8) & 255,
    b: num & 255
  }
}

function rgbToHex(r, g, b) {
  const toHex = (n) => Math.round(n).toString(16).padStart(2, '0')
  return `#${toHex(r)}${toHex(g)}${toHex(b)}`
}

function mixColor(color, target, weight) {
  const c = hexToRgb(color)
  const t = hexToRgb(target)
  return rgbToHex(
    c.r * (1 - weight) + t.r * weight,
    c.g * (1 - weight) + t.g * weight,
    c.b * (1 - weight) + t.b * weight
  )
}

export const useAppStore = defineStore('app', () => {
  const modelStatus = ref({
    qwen_available: false,
    doubao_available: false,
    deepseek_available: false,
    ollama_available: false,
    spark_available: false,
    current_model: 'qwen'
  })

  const loading = ref(false)

  const themeColor = ref(localStorage.getItem('themeColor') || '#409eff')

  const isDarkMode = ref(localStorage.getItem('darkMode') === 'true')

  const sidebarCollapsed = ref(localStorage.getItem('sidebarCollapsed') === 'true')

  function applyThemeColor(color) {
    document.documentElement.style.setProperty('--el-color-primary', color)
    document.documentElement.style.setProperty('--el-color-primary-light-3', mixColor(color, '#ffffff', 0.3))
    document.documentElement.style.setProperty('--el-color-primary-light-5', mixColor(color, '#ffffff', 0.5))
    document.documentElement.style.setProperty('--el-color-primary-light-7', mixColor(color, '#ffffff', 0.7))
    document.documentElement.style.setProperty('--el-color-primary-light-9', mixColor(color, '#ffffff', 0.9))
    document.documentElement.style.setProperty('--el-color-primary-dark-2', mixColor(color, '#000000', 0.2))
  }

  function setThemeColor(color) {
    themeColor.value = color
    localStorage.setItem('themeColor', color)
    applyThemeColor(color)
  }

  function applyDarkMode(dark) {
    if (dark) {
      document.documentElement.classList.add('dark-mode')
      // 暗黑模式CSS变量 - 柔和深灰蓝配色
      document.documentElement.style.setProperty('--bg-primary', '#1e1e2e')
      document.documentElement.style.setProperty('--bg-secondary', '#2a2a3c')
      document.documentElement.style.setProperty('--text-primary', '#e8e8ec')
      document.documentElement.style.setProperty('--text-secondary', '#a8a8b8')
      document.documentElement.style.setProperty('--text-regular', '#c8c8d4')
      document.documentElement.style.setProperty('--border-color', '#3a3a4e')
      document.documentElement.style.setProperty('--border-light', '#383848')
      document.documentElement.style.setProperty('--border-lighter', '#323240')
      // Element Plus 暗黑模式变量覆盖
      document.documentElement.style.setProperty('--el-bg-color', '#2a2a3c')
      document.documentElement.style.setProperty('--el-bg-color-page', '#1e1e2e')
      document.documentElement.style.setProperty('--el-bg-color-overlay', '#2a2a3c')
      document.documentElement.style.setProperty('--el-text-color-primary', '#e8e8ec')
      document.documentElement.style.setProperty('--el-text-color-regular', '#c8c8d4')
      document.documentElement.style.setProperty('--el-text-color-secondary', '#a8a8b8')
      document.documentElement.style.setProperty('--el-border-color', '#3a3a4e')
      document.documentElement.style.setProperty('--el-border-color-light', '#383848')
      document.documentElement.style.setProperty('--el-border-color-lighter', '#323240')
      document.documentElement.style.setProperty('--el-fill-color', '#2a2a3c')
      document.documentElement.style.setProperty('--el-fill-color-light', '#32324a')
      document.documentElement.style.setProperty('--el-fill-color-blank', '#2a2a3c')
    } else {
      document.documentElement.classList.remove('dark-mode')
      // 恢复白天模式CSS变量
      document.documentElement.style.setProperty('--bg-primary', '#f5f7fa')
      document.documentElement.style.setProperty('--bg-secondary', '#ffffff')
      document.documentElement.style.setProperty('--text-primary', '#303133')
      document.documentElement.style.setProperty('--text-secondary', '#909399')
      document.documentElement.style.setProperty('--text-regular', '#606266')
      document.documentElement.style.setProperty('--border-color', '#dcdfe6')
      document.documentElement.style.setProperty('--border-light', '#e4e7ed')
      document.documentElement.style.setProperty('--border-lighter', '#ebeef5')
      // 清除Element Plus暗黑模式变量
      document.documentElement.style.removeProperty('--el-bg-color')
      document.documentElement.style.removeProperty('--el-bg-color-page')
      document.documentElement.style.removeProperty('--el-bg-color-overlay')
      document.documentElement.style.removeProperty('--el-text-color-primary')
      document.documentElement.style.removeProperty('--el-text-color-regular')
      document.documentElement.style.removeProperty('--el-text-color-secondary')
      document.documentElement.style.removeProperty('--el-border-color')
      document.documentElement.style.removeProperty('--el-border-color-light')
      document.documentElement.style.removeProperty('--el-border-color-lighter')
      document.documentElement.style.removeProperty('--el-fill-color')
      document.documentElement.style.removeProperty('--el-fill-color-light')
      document.documentElement.style.removeProperty('--el-fill-color-blank')
    }
  }

  function setDarkMode(dark) {
    isDarkMode.value = dark
    localStorage.setItem('darkMode', dark)
    applyDarkMode(dark)
  }

  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
    localStorage.setItem('sidebarCollapsed', sidebarCollapsed.value)
  }

  applyThemeColor(themeColor.value)
  applyDarkMode(isDarkMode.value)

  async function fetchModelStatus() {
    try {
      const res = await getModelStatus()
      const data = res.data || res
      modelStatus.value = {
        qwen_available: !!data.qwen_available,
        doubao_available: !!data.doubao_available,
        deepseek_available: !!data.deepseek_available,
        ollama_available: !!data.ollama_available,
        spark_available: !!data.spark_available,
        current_model: data.current_model || 'qwen'
      }
    } catch (e) {
      console.error('获取模型状态失败', e)
    }
  }

  return {
    modelStatus,
    loading,
    fetchModelStatus,
    themeColor,
    setThemeColor,
    isDarkMode,
    setDarkMode,
    sidebarCollapsed,
    toggleSidebar
  }
})
