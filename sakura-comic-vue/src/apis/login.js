// 导入axios实例
import httpRequest from '../request/index'
import axios from 'axios'

// 认证使用 FastAPI
const fastAPIClient = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 60000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 添加 token 到请求头
fastAPIClient.interceptors.request.use(
  function (config) {
    try {
      let token = localStorage.getItem('token')
      if (token) {
        if (typeof token === 'string' && !token.startsWith('Bearer ')) {
          token = 'Bearer ' + token
        }
        config.headers['Authorization'] = token
      }
    } catch (e) {}
    return config
  },
  function (error) {
    return Promise.reject(error)
  }
)

// 统一响应格式：FastAPI 常返回原始对象，前端某些位置期望 { code, data }
fastAPIClient.interceptors.response.use(
  function (response) {
    try {
      const body = response && response.data
      if (body && Object.prototype.hasOwnProperty.call(body, 'code')) {
        // 已是 {code, ...} 结构，保持不变
        return response
      }
      // 将 200 的原始对象包装成 { code:200, data: <payload> }
      if (response && response.status === 200) {
        response.data = { code: 200, data: body }
      }
    } catch (e) {}
    return response
  },
  function (error) {
    return Promise.reject(error)
  }
)

// 注册
export function register(data) {
	return fastAPIClient({
		url: '/admin/register',
		method: 'post',
		data: data,
	})
}

// 登录
export default function login(data) {
    return fastAPIClient({
		url: '/admin/login',
		method: 'post',
		data: {
			username: data.username,
			password: data.password
		},
	})
}

// 获取用户信息
export function getUserInfo() {
  return fastAPIClient({
    url: '/admin/user',
    method: 'get',
  })
}
