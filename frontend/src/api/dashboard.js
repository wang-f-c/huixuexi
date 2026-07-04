import request from './request'

export function getDashboardOverview() {
  return request({ url: '/dashboard/overview', method: 'get' })
}

export function getProfileChanges() {
  return request({ url: '/dashboard/profile-changes', method: 'get' })
}
