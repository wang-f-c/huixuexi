import request, { getAuthHeaders } from './request'
import { useUserStore } from '@/stores/user'

// 获取画像维度定义
export function getProfileDimensions() {
  return request({ url: '/profile/dimensions', method: 'get' })
}

// 获取学生画像
export function getProfile(userId = null) {
  const uid = userId || useUserStore().userId
  return request({ url: '/profile/get', method: 'get', params: { user_id: uid } })
}

// 对话式画像构建
export function profileChat(data) {
  return request({ url: '/profile/chat', method: 'post', data })
}

// 流式画像对话
export function profileChatStream(data, signal) {
  return fetch('/api/v1/profile/chat/stream', {
    method: 'POST',
    headers: getAuthHeaders(),
    body: JSON.stringify(data),
    signal
  })
}

// 更新画像
export function updateProfile(data) {
  return request({ url: '/profile/update', method: 'put', data })
}

// 重置画像
export function deleteProfileApi(userId) {
  return request({ url: `/profile/${userId}`, method: 'delete' })
}
