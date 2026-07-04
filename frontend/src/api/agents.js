import request, { getAuthHeaders } from './request'
import { useUserStore } from '@/stores/user'

export function getAgentsList() {
  return request({ url: '/agents/list', method: 'get' })
}

export function generateResources(data) {
  return request({ url: '/agents/generate', method: 'post', data, timeout: 120000 })
}

export function generateSingleResource(data) {
  return request({ url: '/agents/generate-single', method: 'post', data, timeout: 300000 })
}

export function generateStream(data) {
  return fetch('/api/v1/agents/generate-stream', {
    method: 'POST',
    headers: getAuthHeaders(),
    body: JSON.stringify(data)
  })
}

export function getResources(params) {
  return request({ url: '/agents/resources', method: 'get', params })
}

export function getResourceDetail(id) {
  return request({ url: `/agents/resources/${id}`, method: 'get' })
}

export function deleteResource(id) {
  return request({ url: `/agents/resources/${id}`, method: 'delete' })
}

export function generateLearningPath(data) {
  return request({ url: '/agents/path/generate', method: 'post', data, timeout: 120000 })
}

export function getLearningPaths(userId = null) {
  const uid = userId || useUserStore().userId
  return request({ url: '/agents/path/list', method: 'get', params: { user_id: uid } })
}

export function getLearningPathDetail(pathId) {
  return request({ url: `/agents/path/${pathId}`, method: 'get' })
}

export function updateNodeStatus(data) {
  return request({ url: '/agents/path/node/status', method: 'put', data })
}

export function deletePath(pathId) {
  return request({ url: `/agents/path/${pathId}`, method: 'delete' })
}

export function updatePathStatus(data) {
  return request({ url: '/agents/path/status', method: 'put', data })
}

export function updateNodeInfo(data) {
  return request({ url: '/agents/path/node/info', method: 'put', data })
}

export function toggleFavorite(resourceId) {
  return request({ url: '/agents/resources/favorite/toggle', method: 'post', data: { resource_id: resourceId } })
}

export function getFavorites(params) {
  return request({ url: '/agents/resources/favorites', method: 'get', params })
}

export function getFavoriteIds() {
  return request({ url: '/agents/resources/favorite/ids', method: 'get' })
}

export function saveLearningRecord(data) {
  return request({ url: '/agents/record', method: 'post', data })
}

export function getLearningRecords(userId = null) {
  const uid = userId || useUserStore().userId
  return request({ url: '/agents/records', method: 'get', params: { user_id: uid } })
}

export function generateAsync(data) {
  return request({ url: '/agents/generate-async', method: 'post', data, timeout: 300000 })
}

export function getTaskStatus(taskId) {
  return request({ url: `/agents/task/${taskId}`, method: 'get' })
}

export function streamTaskProgress(taskId) {
  return new EventSource(`/api/v1/agents/task/${taskId}/stream`)
}

export function tutorAsk(data) {
  return request({ url: '/tutor/ask', method: 'post', data, timeout: 120000 })
}

export function tutorAskStream(data) {
  return fetch('/api/v1/tutor/ask/stream', {
    method: 'POST',
    headers: getAuthHeaders(),
    body: JSON.stringify(data)
  })
}

export function getMultimodalNotifications() {
  return request({ url: '/tutor/multimodal-notifications', method: 'get' })
}

export function executeCode(data) {
  return request({ url: '/agents/code/execute', method: 'post', data, timeout: 60000 })
}
