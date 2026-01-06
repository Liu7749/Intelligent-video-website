import axios from 'axios'

// QA 使用 FastAPI
const fastAPIClient = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export function movieQA(movieId, question) {
  return fastAPIClient({
    url: `/movies/${movieId}/qa`,
    method: 'post',
    data: { question },
  })
}
