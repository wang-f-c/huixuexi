import { ref, onUnmounted } from 'vue'

/**
 * SSE流式请求组件存活管理 composable
 * 解决AI对话期间切换页面导致其他页面加载阻塞的问题
 *
 * 使用方式：
 *   const { isActive, abortController, abort } = useActiveComponent()
 *   // SSE读取循环中检查 isActive.value
 *   // 组件销毁时自动 abort 请求并标记为非活跃
 */
export function useActiveComponent() {
  const isActive = ref(true)
  const abortController = ref(null)

  const abort = () => {
    if (abortController.value) {
      abortController.value.abort()
      abortController.value = null
    }
  }

  const createAbortController = () => {
    abortController.value = new AbortController()
    return abortController.value
  }

  onUnmounted(() => {
    isActive.value = false
    abort()
  })

  return {
    isActive,
    abortController,
    abort,
    createAbortController
  }
}
