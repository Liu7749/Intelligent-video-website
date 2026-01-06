import axios from 'axios'

// AI 搜索使用 FastAPI
const fastAPIClient = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export function agentSearch(query, topK = 6) {
  return fastAPIClient({
    url: '/search/agent',
    method: 'post',
    data: { query, top_k: topK },
  })
}
