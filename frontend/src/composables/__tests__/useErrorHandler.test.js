import { describe, it, expect, vi, beforeEach } from 'vitest'
import { useErrorHandler } from '../useErrorHandler'

// Mock element-plus
vi.mock('element-plus', () => ({
  ElMessage: vi.fn(),
  ElNotification: vi.fn()
}))

import { ElMessage, ElNotification } from 'element-plus'

describe('useErrorHandler', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('应导出 handleError 和 ERROR_MESSAGES', () => {
    const { handleError, ERROR_MESSAGES } = useErrorHandler()
    expect(handleError).toBeTypeOf('function')
    expect(ERROR_MESSAGES).toBeTypeOf('object')
  })

  it('应处理 HTTP 错误响应，优先使用后端消息', () => {
    const { handleError } = useErrorHandler()
    const error = {
      response: {
        status: 400,
        data: { message: '后端自定义错误消息' }
      }
    }
    const message = handleError(error)
    expect(message).toBe('后端自定义错误消息')
    expect(ElMessage).toHaveBeenCalledWith({
      message: '后端自定义错误消息',
      type: 'error',
      duration: 3000
    })
  })

  it('应处理 HTTP 错误响应，使用预定义状态码消息', () => {
    const { handleError } = useErrorHandler()
    const error = {
      response: {
        status: 404,
        data: {}
      }
    }
    const message = handleError(error)
    expect(message).toBe('请求的资源不存在')
  })

  it('应处理 HTTP 错误响应，未知状态码使用默认消息', () => {
    const { handleError } = useErrorHandler()
    const error = {
      response: {
        status: 418,
        data: {}
      }
    }
    const message = handleError(error)
    expect(message).toBe('请求失败(418)')
  })

  it('应处理请求超时 (ECONNABORTED)', () => {
    const { handleError } = useErrorHandler()
    const error = { code: 'ECONNABORTED' }
    const message = handleError(error)
    expect(message).toBe('请求超时，请稍后重试')
  })

  it('应处理业务错误码 (1001-1005)', () => {
    const { handleError } = useErrorHandler()
    const error = { code: 1003 }
    const message = handleError(error)
    expect(message).toBe('认证失败')
  })

  it('应处理业务错误码 (2000-2002)', () => {
    const { handleError } = useErrorHandler()
    const error = { code: 2002 }
    const message = handleError(error)
    expect(message).toBe('Ollama服务未启动')
  })

  it('应处理业务错误码 (3000-3003)', () => {
    const { handleError } = useErrorHandler()
    const error = { code: 3001 }
    const message = handleError(error)
    expect(message).toBe('文件大小超限')
  })

  it('应处理业务错误码 (4000)', () => {
    const { handleError } = useErrorHandler()
    const error = { code: 4000 }
    const message = handleError(error)
    expect(message).toBe('数据库操作失败')
  })

  it('应处理业务错误码 (5000)', () => {
    const { handleError } = useErrorHandler()
    const error = { code: 5000 }
    const message = handleError(error)
    expect(message).toBe('课件生成超时')
  })

  it('应处理未知业务错误码，回退到 error.message', () => {
    const { handleError } = useErrorHandler()
    const error = { code: 9999, message: '自定义错误' }
    const message = handleError(error)
    expect(message).toBe('自定义错误')
  })

  it('应处理仅有 message 的错误', () => {
    const { handleError } = useErrorHandler()
    const error = { message: '普通错误消息' }
    const message = handleError(error)
    expect(message).toBe('普通错误消息')
  })

  it('应处理无信息的错误，返回网络错误默认消息', () => {
    const { handleError } = useErrorHandler()
    const message = handleError({})
    expect(message).toBe('网络连接失败，请检查网络')
  })

  it('silent 模式不应显示消息', () => {
    const { handleError } = useErrorHandler()
    const error = { message: '静默错误' }
    handleError(error, { silent: true })
    expect(ElMessage).not.toHaveBeenCalled()
    expect(ElNotification).not.toHaveBeenCalled()
  })

  it('有 title 时应使用 ElNotification', () => {
    const { handleError } = useErrorHandler()
    const error = { message: '带标题的错误' }
    handleError(error, { title: '操作失败' })
    expect(ElNotification).toHaveBeenCalledWith({
      title: '操作失败',
      message: '带标题的错误',
      type: 'error',
      duration: 3000
    })
    expect(ElMessage).not.toHaveBeenCalled()
  })

  it('无 title 时应使用 ElMessage', () => {
    const { handleError } = useErrorHandler()
    const error = { message: '普通错误' }
    handleError(error)
    expect(ElMessage).toHaveBeenCalledWith({
      message: '普通错误',
      type: 'error',
      duration: 3000
    })
    expect(ElNotification).not.toHaveBeenCalled()
  })

  it('应支持自定义 duration', () => {
    const { handleError } = useErrorHandler()
    const error = { message: '自定义时长' }
    handleError(error, { duration: 5000 })
    expect(ElMessage).toHaveBeenCalledWith({
      message: '自定义时长',
      type: 'error',
      duration: 5000
    })
  })

  it('ERROR_MESSAGES 应包含所有业务错误码', () => {
    const { ERROR_MESSAGES } = useErrorHandler()
    expect(ERROR_MESSAGES[1001]).toBe('参数错误')
    expect(ERROR_MESSAGES[1002]).toBe('资源已存在')
    expect(ERROR_MESSAGES[1003]).toBe('认证失败')
    expect(ERROR_MESSAGES[1004]).toBe('Token无效')
    expect(ERROR_MESSAGES[1005]).toBe('未登录')
    expect(ERROR_MESSAGES[2000]).toBe('模型调用失败')
    expect(ERROR_MESSAGES[2001]).toBe('千问API调用失败')
    expect(ERROR_MESSAGES[2002]).toBe('Ollama服务未启动')
    expect(ERROR_MESSAGES[3000]).toBe('文件解析失败')
    expect(ERROR_MESSAGES[3001]).toBe('文件大小超限')
    expect(ERROR_MESSAGES[3002]).toBe('文件格式不支持')
    expect(ERROR_MESSAGES[3003]).toBe('资源不存在')
    expect(ERROR_MESSAGES[4000]).toBe('数据库操作失败')
    expect(ERROR_MESSAGES[5000]).toBe('课件生成超时')
  })
})
