import axios from 'axios'
import { localGet } from '../utils'

// 创建一个 axios 实例
// 优先使用 Vite 环境变量 VITE_API_BASE（在 .env 或 .env.local 中设置），
// 回退到本地开发服务器 http://127.0.0.1:5000
const API_BASE = (typeof import.meta !== 'undefined' && import.meta.env && import.meta.env.VITE_API_BASE) ? import.meta.env.VITE_API_BASE : 'http://127.0.0.1:5000'
const service = axios.create({
 	baseURL: API_BASE,
 	timeout: 60000,
 	withCredentials: true,
 	headers: {
 		'Content-Type': 'application/json',
 		'X-Requested-With': 'XMLHttpRequest',
 	},
})

// 添加请求拦截器
service.interceptors.request.use(
	function (config) {
		// 在发送请求之前动态注入最新 token
		try {
			let token = localGet('token') || window.localStorage.getItem('token')
			if (token) {
				// Ensure token has the expected prefix 'JWT '
				if (typeof token === 'string' && !token.startsWith('JWT ')) {
					token = 'JWT ' + token
				}
				config.headers['Authorization'] = token
			}
		} catch (e) {}
		return config
	},
	function (error) {
		// 对请求错误做些什么
		console.log(error)
		return Promise.reject(error)
	}
)

// 添加响应拦截器
service.interceptors.response.use(
	function (response) {
		// 规范化后端返回：
		// 许多后端接口使用 `jsonify(data={ ... })` 导致 axios `response.data` 为 { data: {...} }
		// 为保持现有前端代码对 `res.data.code` / `res.data.data` 的访问兼容，
		// 如果 response.data 包含外层 `data` 字段，则解包到 response.data
		try {
			const body = response && response.data
			// 计算统一的 meta 与 payload，附加到 response 上，方便组件使用
			let meta = { code: null, message: null }
			let payload = null

			if (body && Object.prototype.hasOwnProperty.call(body, 'code')) {
				// 形如 { code:..., message:..., data:... }
				meta.code = body.code
				meta.message = body.message || body.msg || null
				payload = body.data !== undefined ? body.data : null
			} else if (body && Object.prototype.hasOwnProperty.call(body, 'data')) {
				// 形如 { data: <payload> } 或 { data: { code:..., ... } }
				const inner = body.data
				if (inner && typeof inner === 'object' && Object.prototype.hasOwnProperty.call(inner, 'code')) {
					meta.code = inner.code
					meta.message = inner.message || inner.msg || null
					payload = inner.data !== undefined ? inner.data : null
				} else {
					// 常见直接返回 { data: [...] }
					payload = inner
				}
			} else {
				// body 本身就是 payload（数组或对象）
				payload = body
			}

			// 不破坏原始 response.data（兼容现有代码），但提供统一字段以供组件优先使用
			response._meta = meta
			response._payload = payload
			// 仍保留 response.data 的旧行为：如果是带 code 的对象则保留，否则保持原样
			if (body && Object.prototype.hasOwnProperty.call(body, 'code')) {
				response.data = body
			} else if (payload !== null) {
				response.data = payload
			} else {
				response.data = body
			}
		} catch (e) {
			// 不阻塞请求流程，保持原始 response
		}
		return response
	},
	function (error) {
		// 超出 2xx 范围的状态码都会触发该函数。
		// 对响应错误做点什么
		console.log(error)
		return Promise.reject(error)
	}
)

export default service

