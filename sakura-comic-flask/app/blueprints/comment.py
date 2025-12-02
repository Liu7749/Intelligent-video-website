from flask import Blueprint, request, jsonify, Response, url_for
from typing import List
from ..extensions import auth, db
from ..models.models import *
from ..utils.auth_verify_util import get_current_user_from_request


comment_bp = Blueprint('comment_bp', __name__)


@comment_bp.route('/show/comment/<int:vod_id>')
def show_comments(vod_id):
    '''
    展示评论信息
    :param vod_id:
    :return:
    '''
    def get_all_replies(reply_comments: List[Comment], result: List):
        for comment in reply_comments:
            reply = dict(user_name=comment.user.name, id=comment.id,
                         reply_user_name=comment.replied.user.name,
                         body=comment.body, time=comment.timestamp.strftime('%Y-%m-%d'))
            result.append(reply)
            if comment.replies:
                get_all_replies(comment.replies, result)

    comments = Comment.query.filter(Comment.movdetail_id == vod_id).order_by(Comment.timestamp.desc())
    comment_list = []
    for comment in comments:
        c = dict(user_name=comment.user.name, body=comment.body,
                 time=comment.timestamp.strftime('%Y-%m-%d'), id=comment.id)
        reply_list = []
        get_all_replies(comment.replies, reply_list)
        c['reply_list'] = reply_list
        comment_list.append(c)
    return jsonify({
        'code': 200,
        'data': comment_list,
        'message': '评论获取成功'
    })


@comment_bp.route('/publish/comment/<int:vod_id>', methods=['POST'])
@auth.login_required
def post_comments(vod_id):
    '''
    发表评论
    :param vod_id:
    :return:
    '''
    json_data = request.json
    if not json_data:
        return jsonify({
            'code': 400,
            'message': '请输入评论内容'
        })
    body = json_data.get('body', None)
    user_id = json_data.get('user_id', None)
    if body and user_id:
        try:
            comment = Comment(body=body, user_id=user_id, movdetail_id=vod_id)
            db.session.add(comment)
            db.session.commit()
            return jsonify({
                'code': 200,
                'message': '评论发布成功'
            })
        except Exception as e:
            db.session.rollback()
            raise e
    return jsonify({
        'code': 400,
        'message': '请输入评论内容'
    })


@comment_bp.route('/reply/comment/<int:comment_id>', methods=['POST'])
@auth.login_required
def reply_comment(comment_id):
    '''
    回复评论
    :param comment_id:
    :return:
    '''
    comment = Comment.query.get(comment_id)
    if comment:
        json_data = request.json
        body = json_data.get('body', None)
        user_id = json_data.get('user_id', None)
        try:
            r_comment = Comment(body=body, user_id=user_id, replied_id=comment_id)
            db.session.add(r_comment)
            db.session.commit()
            return jsonify({
                'code': 200,
                'message': '评论回复成功'
            })
        except Exception as e:
            db.session.rollback()
            raise e
    else:
        return jsonify({
            'code': 400,
            'message': '此评论已不存在'
        })


@comment_bp.route('/comment/<int:comment_id>', methods=['PUT'])
@auth.login_required
def edit_comment(comment_id):
    """编辑评论：只允许评论作者或管理员修改"""
    comment = Comment.query.get(comment_id)
    if not comment:
        return jsonify({'code': 400, 'message': '此评论已不存在'})
    user = get_current_user_from_request()
    if not user:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if comment.user_id != user.id and not getattr(user, 'is_admin', False):
        return jsonify({'code': 403, 'message': '无权限修改该评论'}), 403
    json_data = request.json
    body = json_data.get('body', None)
    if not body:
        return jsonify({'code': 400, 'message': '请输入评论内容'})
    try:
        comment.body = body
        db.session.commit()
        return jsonify({'code': 200, 'message': '评论修改成功'})
    except Exception as e:
        db.session.rollback()
        raise e


@comment_bp.route('/comment/<int:comment_id>', methods=['DELETE'])
@auth.login_required
def delete_comment(comment_id):
    """删除评论：作者或管理员可删除"""
    comment = Comment.query.get(comment_id)
    if not comment:
        return jsonify({'code': 400, 'message': '此评论已不存在'})
    user = get_current_user_from_request()
    if not user:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if comment.user_id != user.id and not getattr(user, 'is_admin', False):
        return jsonify({'code': 403, 'message': '无权限删除该评论'}), 403
    try:
        db.session.delete(comment)
        db.session.commit()
        return jsonify({'code': 200, 'message': '评论删除成功'})
    except Exception as e:
        db.session.rollback()
        raise e


@comment_bp.route('/admin/comments', methods=['GET'])
def admin_list_comments():
    """管理员：列出所有评论"""
    from flask import current_app
    try:
        current_app.logger.info('admin_list_comments called, Authorization=%s', request.headers.get('Authorization'))
    except Exception:
        pass
    user = get_current_user_from_request()
    if not user:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if not getattr(user, 'is_admin', False):
        return jsonify({'code': 403, 'message': 'Forbidden, admin only'}), 403

    comments = Comment.query.order_by(Comment.timestamp.desc()).all()
    out = []
    for c in comments:
        out.append({'id': c.id, 'user_name': c.user.name if c.user else None, 'body': c.body, 'time': c.timestamp.strftime('%Y-%m-%d %H:%M:%S')})
    return jsonify({'code': 200, 'message': 'success', 'data': out})


@comment_bp.route('/debug/raw_comments', methods=['GET'])
def debug_raw_comments():
    """Temporary debug endpoint: return comments without auth, shape matches /admin/comments"""
    try:
        comments = Comment.query.order_by(Comment.timestamp.desc()).limit(200).all()
        out = []
        for c in comments:
            out.append({'id': c.id, 'user_name': c.user.name if c.user else None, 'body': c.body, 'time': c.timestamp.strftime('%Y-%m-%d %H:%M:%S')})
        return jsonify({'code': 200, 'message': 'comments', 'data': out})
    except Exception as e:
        return jsonify({'code': 500, 'message': 'error', 'detail': str(e)})

