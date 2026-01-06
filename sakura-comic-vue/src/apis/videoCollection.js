// 导入axios实例
import httpRequest from '../request/index'


// 获取视频收藏信息
export  function showCollectVideo(param) {
    return httpRequest({
		url: '/movies/' + param.vod_id + '/collection',
		method: 'get',
		params: param,
	})
}


// 添加视频收藏
export  function addCollectVideo(param) {
    return httpRequest({
		url: '/movies/' + param.vod_id + '/collection/add',
		method: 'post',
		params: param,
	})
}

// 删除视频收藏
export  function removeCollectVideo(param) {
    return httpRequest({
		url: '/movies/' + param.vod_id + '/collection/remove',
		method: 'post',
		params: param,
	})
}


// 该视频是否已被收藏
export function isCollectVideo(param) {
    return httpRequest({
		url: '/movies/' + param.vod_id + '/collection',
		method: 'get',
		params: param,
	})
}