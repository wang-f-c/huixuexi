import request from './request'

export function getSystemStatus() {
  return request.get('/settings/status')
}

export function getModelConfig() {
  return request.get('/settings/model/config')
}

export function saveModelConfig(configs) {
  return request.post('/settings/model/config', { configs })
}

export function switchModel(model) {
  return request.post(`/settings/model/switch?model=${model}`)
}

export function testModelConnection(model) {
  return request.post('/settings/model/test', { model })
}
