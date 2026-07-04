import request from './request'

export function evaluate(data) {
  return request({ url: '/assessment/evaluate', method: 'post', data })
}

export function getReport(params) {
  return request({ url: '/assessment/report', method: 'get', params })
}

export function getHistory(params) {
  return request({ url: '/assessment/history', method: 'get', params })
}

export function getTrend(params) {
  return request({ url: '/assessment/trend', method: 'get', params })
}
