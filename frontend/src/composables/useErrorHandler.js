import { ElMessage, ElNotification } from 'element-plus'

const ERROR_MESSAGES = {
  400: '请求参数错误',
  401: '登录已过期，请重新登录',
  403: '没有权限访问',
  404: '请求的资源不存在',
  500: '服务器内部错误',
  1001: '参数错误',
  1002: '资源已存在',
  1003: '认证失败',
  1004: 'Token无效',
  1005: '未登录',
  2000: '模型调用失败',
  2001: '千问API调用失败',
  2002: 'Ollama服务未启动',
  3000: '文件解析失败',
  3001: '文件大小超限',
  3002: '文件格式不支持',
  3003: '资源不存在',
  4000: '数据库操作失败',
  5000: '课件生成超时',
  NETWORK_ERROR: '网络连接失败，请检查网络',
  TIMEOUT: '请求超时，请稍后重试'
}

export function useErrorHandler() {
  const handleError = (error, options = {}) => {
    const { silent = false, duration = 3000, title = '' } = options

    let message = ERROR_MESSAGES.NETWORK_ERROR

    if (error?.response) {
      const status = error.response.status
      const data = error.response.data
      // 优先使用后端返回的错误消息
      message = data?.message || ERROR_MESSAGES[status] || `请求失败(${status})`
    } else if (error?.code === 'ECONNABORTED') {
      message = ERROR_MESSAGES.TIMEOUT
    } else if (error?.code) {
      // 业务错误码
      message = ERROR_MESSAGES[error.code] || error.message || ERROR_MESSAGES.NETWORK_ERROR
    } else if (error?.message) {
      message = error.message
    }

    if (!silent) {
      if (title) {
        ElNotification({ title, message, type: 'error', duration })
      } else {
        ElMessage({ message, type: 'error', duration })
      }
    }

    return message
  }

  return { handleError, ERROR_MESSAGES }
}
