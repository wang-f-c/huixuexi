import { ref } from 'vue'

const globalLoading = ref(false)
const loadingText = ref('')

export function usePageLoading() {
  const startLoading = (text = '加载中...') => {
    globalLoading.value = true
    loadingText.value = text
  }

  const stopLoading = () => {
    globalLoading.value = false
    loadingText.value = ''
  }

  const withLoading = async (fn, text = '加载中...') => {
    startLoading(text)
    try {
      return await fn()
    } finally {
      stopLoading()
    }
  }

  return {
    globalLoading,
    loadingText,
    startLoading,
    stopLoading,
    withLoading
  }
}
