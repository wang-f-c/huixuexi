import { describe, it, expect, vi, beforeEach } from 'vitest'
import { useActiveComponent } from '../useActiveComponent'

// Mock onUnmounted
const unmountCallbacks = []
vi.mock('vue', async () => {
  const actual = await vi.importActual('vue')
  return {
    ...actual,
    onUnmounted: (cb) => {
      unmountCallbacks.push(cb)
    }
  }
})

describe('useActiveComponent', () => {
  beforeEach(() => {
    unmountCallbacks.length = 0
  })

  it('初始状态：isActive 为 true，abortController 为 null', () => {
    const { isActive, abortController } = useActiveComponent()
    expect(isActive.value).toBe(true)
    expect(abortController.value).toBe(null)
  })

  it('createAbortController 创建新的 AbortController', () => {
    const { createAbortController, abortController } = useActiveComponent()
    const ac = createAbortController()
    expect(ac).toBeInstanceOf(AbortController)
    expect(abortController.value).toBe(ac)
  })

  it('abort 终止请求并清空 abortController', () => {
    const { createAbortController, abort, abortController } = useActiveComponent()
    createAbortController()
    const ac = abortController.value
    const spy = vi.spyOn(ac, 'abort')
    abort()
    expect(spy).toHaveBeenCalled()
    expect(abortController.value).toBe(null)
  })

  it('abort 在无请求时不报错', () => {
    const { abort } = useActiveComponent()
    expect(() => abort()).not.toThrow()
  })

  it('组件卸载时 isActive 设为 false 并 abort 请求', () => {
    const { isActive, createAbortController, abortController } = useActiveComponent()
    createAbortController()
    const ac = abortController.value
    const spy = vi.spyOn(ac, 'abort')

    // 模拟组件卸载
    unmountCallbacks.forEach(cb => cb())

    expect(isActive.value).toBe(false)
    expect(spy).toHaveBeenCalled()
    expect(abortController.value).toBe(null)
  })

  it('组件卸载时无请求也能正常处理', () => {
    const { isActive } = useActiveComponent()
    unmountCallbacks.forEach(cb => cb())
    expect(isActive.value).toBe(false)
  })
})
