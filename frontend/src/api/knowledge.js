import request from './request'

export function getKnowledgeList(category) {
  return request.get('/knowledge/list', { params: { category } })
}

export function uploadKnowledge(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/knowledge/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export function reloadKnowledge(force = false) {
  return request.post('/knowledge/reload', null, { params: { force } })
}

export function getPendingFilesCount() {
  return request.get('/knowledge/pending-count')
}

export function getKnowledgeStats() {
  return request.get('/knowledge/stats')
}

export function searchKnowledge(query, topK = 5) {
  return request.get('/knowledge/search', { params: { query, top_k: topK } })
}

export function getRawFiles() {
  return request.get('/knowledge/raw-files')
}

export function deleteKnowledgeFile(filename) {
  return request.delete(`/knowledge/file/${encodeURIComponent(filename)}`)
}

export function getKnowledgeFileContent(filename) {
  return request.get(`/knowledge/file/${encodeURIComponent(filename)}`)
}
