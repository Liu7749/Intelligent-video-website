// 导入axios实例
import httpRequest from '../request/index'
import { movieQA } from './qa'

// 获取影片详细信息（FastAPI /api/movies/vod_detail）
export default function apiGetMovDetail(movieId) {
	return httpRequest({
		url: `/movies/vod_detail?vod_id=${movieId}`,
		method: 'get',
	})
}

// 为了兼容性，导出movieQA
export { movieQA }
