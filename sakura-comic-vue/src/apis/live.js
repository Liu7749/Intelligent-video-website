import axios from 'axios'

// 直播相关统一走 FastAPI (8000)
const fastAPIClient = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
})

// 添加响应拦截器，统一数据结构
fastAPIClient.interceptors.response.use(
  function (response) {
    try {
      const body = response && response.data
      // 如果响应已是 {data: ...} 格式，保持不变
      if (body && Object.prototype.hasOwnProperty.call(body, 'data')) {
        return response
      }
      // 将直接返回的对象或数组包装成 {data: ...} 格式
      if (response && response.status === 200) {
        response.data = { data: body }
      }
    } catch (e) {}
    return response
  },
  function (error) {
    return Promise.reject(error)
  }
)

export function listLiveSessions() {
  return fastAPIClient({ url: '/live/', method: 'get' })
}

export function createLiveSession(payload) {
  return fastAPIClient({ url: '/live/', method: 'post', data: payload })
}

export function getLiveSession(id) {
  return fastAPIClient({ url: `/live/${id}`, method: 'get' })
}

export function updateLiveSession(id, payload) {
  return fastAPIClient({ url: `/live/${id}`, method: 'patch', data: payload })
}

export function listLiveProducts(id) {
  return fastAPIClient({ url: `/live/${id}/products`, method: 'get' })
}

export function deleteLiveSession(id) {
  return fastAPIClient({ url: `/live/${id}`, method: 'delete' })
}

export function createOrder(sessionId, payload) {
  return fastAPIClient({ url: `/live/${sessionId}/orders`, method: 'post', data: payload })
}
