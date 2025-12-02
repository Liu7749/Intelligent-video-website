import httpRequest from '../request/index'

export function getAdminUsers() {
  return httpRequest({ url: '/admin/users', method: 'get' })
}

export function updateUser(userId, data) {
  return httpRequest({ url: `/admin/users/${userId}`, method: 'put', data })
}

export function deleteUser(userId) {
  return httpRequest({ url: `/admin/users/${userId}`, method: 'delete' })
}

export function listVodsAdmin() {
  return httpRequest({ url: '/admin/vods', method: 'get' })
}

export function createVodApi(data) {
  return httpRequest({ url: '/admin/vod', method: 'post', data })
}

export function updateVodApi(vodId, data) {
  return httpRequest({ url: `/admin/vod/${vodId}`, method: 'put', data })
}

export function deleteVodApi(vodId) {
  return httpRequest({ url: `/admin/vod/${vodId}`, method: 'delete' })
}

export function listCommentsAdmin() {
  return httpRequest({ url: '/admin/comments', method: 'get' })
}

export function deleteCommentAdmin(commentId) {
  return httpRequest({ url: `/comment/${commentId}`, method: 'delete' })
}
