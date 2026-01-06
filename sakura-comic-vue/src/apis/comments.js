// 导入axios实例
import httpRequest from '../request/index'

// 发布评论
export function postComments(vod_id, data) {
    var url = '/movies/' + vod_id + '/comment'
	return httpRequest({
		url: url,
		method: 'post',
		data: data,
	})
}

export function showComments(vod_id) {
    var url = '/movies/' + vod_id + '/comments'
	return httpRequest({
		url: url,
		method: 'get',
	})
}

export function replyComment(comment_id, data) {
    var url = '/movies/0/' + comment_id + '/reply'
	return httpRequest({
		url: url,
		method: 'post',
        data: data
	})
}