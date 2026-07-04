import request, { getAuthHeaders } from './request'

export function sendMessage(data) {
  return request({
    url: '/chat/message',
    method: 'post',
    data
  })
}

export function sendStreamMessage(data, signal) {
  return fetch('/api/v1/chat/stream', {
    method: 'POST',
    headers: getAuthHeaders(),
    body: JSON.stringify(data),
    signal
  })
}

export function createSession(title) {
  return request({
    url: '/chat/session',
    method: 'post',
    data: { title }
  })
}

export function getWelcome() {
  return request({
    url: '/chat/welcome',
    method: 'get'
  })
}

export function getSessions() {
  return request({
    url: '/chat/sessions',
    method: 'get'
  })
}

export function getLatestSession() {
  return request({
    url: '/chat/latest-session',
    method: 'get'
  })
}

export function deleteSession(sessionId) {
  return request({
    url: `/chat/session/${sessionId}`,
    method: 'delete'
  })
}

export function getHistory(sessionId) {
  return request({
    url: `/chat/history/${sessionId}`,
    method: 'get'
  })
}

export function clearChat(sessionId) {
  return request({
    url: '/chat/clear',
    method: 'post',
    params: { session_id: sessionId }
  })
}

export function getModelStatus() {
  return request({
    url: '/chat/model/status',
    method: 'get'
  })
}

export function uploadFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request({
    url: '/chat/upload',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function downloadFile(filename) {
  return `/api/chat/file/${filename}`
}

export function getSupportedFileTypes() {
  return request({
    url: '/chat/supported-files',
    method: 'get'
  })
}
