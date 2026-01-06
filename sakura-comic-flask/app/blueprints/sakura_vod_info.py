import os
import requests
from urllib.parse import urlparse

from flask import Blueprint, request, jsonify, Response, current_app
from sqlalchemy.sql import or_

from ..models.models import *
from ..extensions import db
from ..utils.auth_verify_util import get_current_user_from_request
from sqlalchemy import text
import datetime


vod_bp = Blueprint('vod_bp', __name__)

mov_type_dict = {
    1: [1, 6, 7, 8, 9, 10, 11, 12, 20, 21, 22, 34],
    2: [2, 13, 14, 15, 16, 23, 24, 25],
    3: [3, 26, 27, 28, 29],
    4: [4, 30, 31, 32, 33, 22],
    5: [5, 17, 18],
    0: [1, 2, 3, 4, 5]
}


@vod_bp.route('/vod_list', methods=['GET'])
def get_vod_list():
    '''
    通过查询条件返回数据
    :return: json
    '''
    page = int(request.args.get('page', 1))  # 查询的页数
    mov_type = int(request.args.get('movtype', 0))  # 视频的类型, 一级类型
    mov_type_list = mov_type_dict.get(mov_type)  # 通过一级类型查询到的视频二级类型
    vod_area = request.args.get('vod_area')  # 查询参数 视频地址
    type_name = request.args.get('vod_class')  # 查询参数 视频二级类型
    vod_year = request.args.get('vod_year')  # 查询参数 视频年份
    keyword = request.args.get('keyword')  # 关键词

    if type_name:
        movs = MovDetail.query.filter(MovDetail.type_name == type_name)
    else:
        # mov_type == 0 表示不按一级类型筛选，返回所有类型的数据
        if mov_type == 0:
            movs = MovDetail.query
        else:
            movs = MovDetail.query.filter(MovDetail.type_id.in_(mov_type_list))

    if vod_area:
        if vod_area != 'more':
            movs = movs.filter(MovDetail.vod_area == vod_area)
        else:
            movs = movs.filter(
                MovDetail.vod_area.notin_(["中国", "内地", "美国", "日本", "韩国", "英国", "法国", "香港", "泰国"]))

    if vod_year:
        if vod_year != 'more':
            movs = movs.filter(MovDetail.vod_year == vod_year)
        else:
            movs = movs.filter(
                MovDetail.vod_year.notin_(
                    ["2023", "2022", "2021", "2020", "2019", "2018", "2017",
                     "2016", "2015", "2014", "2013", "2012", "2011", "2010"]))

    if keyword:
        movs = movs.filter(or_(MovDetail.vod_name.like(f"%{keyword}%"),
                               MovDetail.vod_content.like(f"%{keyword}%"),
                               MovDetail.vod_director.like(f"%{keyword}%"),
                               MovDetail.vod_actor.like(f"%{keyword}%")))

    movs = movs.order_by(MovDetail.vod_time.desc()).paginate(page=page, per_page=12).items

    vod_list = []
    for mov in movs:
        vod_list.append(
            dict(vod_id=mov.id, vod_pic=mov.vod_pic,
                 vod_name=mov.vod_name, vod_remarks=mov.vod_remarks))
    return jsonify(dict(code=200, message="success", data=vod_list))


@vod_bp.route('/vod_detail', methods=['GET'])
def get_vod_detail():
    '''
    通过查询条件返回视频详情数据
    :return: json
    '''
    vod_id = request.args.get('vod_id', 0)
    mov = MovDetail.query.filter(MovDetail.id == vod_id).first()
    if mov:
        if mov.vod_content:
            mov.vod_content = mov.vod_content.replace('<p>', '') \
                .replace('</p>', '').replace('<span>', '').replace('</span>', '')
        if mov.vod_play_url:
            pay_url_dict = {}
            for play_url_set in mov.vod_play_url.split('#'):
                if '$' in play_url_set:
                    k, v = play_url_set.split('$', 1)
                    pay_url_dict[k] = v
            mov.vod_play_url = pay_url_dict
        
        # 构建兼容前端的数据格式
        result = {
            # 基础信息
            'id': mov.id,
            'title': mov.vod_name,
            'poster_url': mov.vod_pic,
            'area': mov.vod_area,
            'language': mov.vod_lang,
            'year': mov.vod_year,
            'remark': mov.vod_remarks,
            'director': mov.vod_director,
            'alias': mov.vod_en,
            'synopsis': mov.vod_blurb or mov.vod_content,
            
            # 数组字段
            'cast': [actor.strip() for actor in (mov.vod_actor or '').split(',') if actor.strip()],
            'tags': [tag.strip() for tag in (mov.vod_class or '').split(',') if tag.strip()],
            
            # 播放信息
            'vod_play_url': pay_url_dict if mov.vod_play_url else {},
            
            # 保留原始字段用于兼容
            'vod_time': mov.vod_time.strftime("%Y-%m-%d %H:%M:%S") if mov.vod_time else None,
        }
        
        return jsonify(dict(code=200, data=result, msg='success'))
    return jsonify(dict(code=400, msg='failed no this mov'))


@vod_bp.route('/imgs/<img>', methods=['GET'])
def get_img_info(img):
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    filepath = os.path.join(basedir, f"static/imgs/{img}")
    if not os.path.isfile(filepath):
        filepath = os.path.join(basedir, "static/imgs/12.jpg")
    with open(filepath, 'rb') as f:
        img = f.read()
    resp = Response(img, mimetype="image/jpeg")
    return resp


@vod_bp.route('/admin/vod', methods=['POST'])
def create_vod():
    """管理员：添加视频"""
    # 权限检查（避免在模块导入时产生循环依赖）
    user = get_current_user_from_request()
    if not user:
        return jsonify(dict(code=401, msg='Unauthorized')), 401
    if not getattr(user, 'is_admin', False):
        return jsonify(dict(code=403, msg='Forbidden, admin only')), 403

    json_data = request.json
    if not json_data:
        return jsonify(dict(code=400, msg='missing data'))
    try:
        mov = MovDetail()
        for k, v in json_data.items():
            if hasattr(MovDetail, k):
                setattr(mov, k, v)

        # Ensure vod_time exists
        if not getattr(mov, 'vod_time', None):
            mov.vod_time = datetime.datetime.now()

        # Compute next vod_id (server table uses composite PK id+vod_id without autoincrement)
        try:
            row = db.session.execute(text('SELECT COALESCE(MAX(vod_id), 0) + 1 FROM sakura_movdetail')).fetchone()
            next_vod_id = int(row[0]) if row and row[0] is not None else 1
        except Exception:
            next_vod_id = None

        # If we couldn't set vod_id on the ORM instance reliably (some SQLAlchemy configs
        # omit composite PK values on INSERT), use a safe raw INSERT with explicit vod_id.
        if next_vod_id is not None:
            # minimal insert: set vod_id, vod_name and vod_time; other columns are nullable in schema
            try:
                params = {
                    'vod_id': next_vod_id,
                    'vod_name': getattr(mov, 'vod_name', None),
                    'vod_time': getattr(mov, 'vod_time', None)
                }
                db.session.execute(text('INSERT INTO sakura_movdetail (vod_id, vod_name, vod_time) VALUES (:vod_id, :vod_name, :vod_time)'), params)
                db.session.commit()
                # fetch the newly inserted auto-increment id
                row = db.session.execute(text('SELECT id FROM sakura_movdetail WHERE vod_id = :vod_id ORDER BY id DESC LIMIT 1'), {'vod_id': next_vod_id}).fetchone()
                new_id = int(row[0]) if row and row[0] is not None else None
                return jsonify(dict(code=200, msg='created', data={'id': new_id, 'vod_id': next_vod_id}))
            except Exception as raw_e:
                # fallback to ORM path if raw insert fails
                db.session.rollback()
                current_app.logger.exception('raw insert failed, falling back to ORM')

        # Fallback: try ORM add (may still fail if vod_id missing)
        # ensure vod_id attribute present if possible
        if next_vod_id is not None and not getattr(mov, 'vod_id', None):
            try:
                setattr(mov, 'vod_id', next_vod_id)
            except Exception:
                pass

        db.session.add(mov)
        db.session.commit()
        return jsonify(dict(code=200, msg='created', data={'id': mov.id, 'vod_id': getattr(mov, 'vod_id', None)}))
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('create_vod failed')
        return jsonify(dict(code=500, msg='internal error', detail=str(e))), 500


@vod_bp.route('/admin/vod/<int:vod_id>', methods=['PUT'])
def update_vod(vod_id):
    """管理员：更新视频"""
    # 权限检查（避免在模块导入时产生循环依赖）
    user = get_current_user_from_request()
    if not user:
        return jsonify(dict(code=401, msg='Unauthorized')), 401
    if not getattr(user, 'is_admin', False):
        return jsonify(dict(code=403, msg='Forbidden, admin only')), 403

    mov = MovDetail.query.get(vod_id)
    if not mov:
        return jsonify(dict(code=400, msg='no such mov'))
    json_data = request.json
    try:
        for k, v in (json_data or {}).items():
            if hasattr(MovDetail, k):
                setattr(mov, k, v)
        db.session.commit()
        return jsonify(dict(code=200, msg='updated'))
    except Exception as e:
        db.session.rollback()
        raise e


@vod_bp.route('/admin/vod/<int:vod_id>', methods=['DELETE'])
def delete_vod(vod_id):
    """管理员：删除视频"""
    # 权限检查（避免在模块导入时产生循环依赖）
    user = get_current_user_from_request()
    if not user:
        return jsonify(dict(code=401, msg='Unauthorized')), 401
    if not getattr(user, 'is_admin', False):
        return jsonify(dict(code=403, msg='Forbidden, admin only')), 403

    mov = MovDetail.query.get(vod_id)
    if not mov:
        return jsonify(dict(code=400, msg='no such mov'))
    try:
        db.session.delete(mov)
        db.session.commit()
        return jsonify(dict(code=200, msg='deleted'))
    except Exception as e:
        db.session.rollback()
        raise e


@vod_bp.route('/admin/vods', methods=['GET'])
def admin_list_vods():
    """管理员：列出所有视频简要信息"""
    from flask import current_app
    # log Authorization header for debugging whether client sends token
    try:
        current_app.logger.info('admin_list_vods called, Authorization=%s', request.headers.get('Authorization'))
    except Exception:
        pass
    user = get_current_user_from_request()
    if not user:
        return jsonify(dict(code=401, msg='Unauthorized')), 401
    if not getattr(user, 'is_admin', False):
        return jsonify(dict(code=403, msg='Forbidden, admin only')), 403

    movs = MovDetail.query.order_by(MovDetail.vod_time.desc()).all()
    out = []
    for m in movs:
        out.append({'id': m.id, 'vod_name': m.vod_name, 'vod_time': m.vod_time.strftime('%Y-%m-%d %H:%M:%S') if m.vod_time else None})
    return jsonify(dict(code=200, msg='success', data=out))


@vod_bp.route('/proxy', methods=['GET'])
def proxy_url():
    """Simple, whitelist-based proxy to fetch external media (adds CORS headers).
    Use carefully. Frontend should call `/api/proxy?url=<encoded_url>`.
    """
    url = request.args.get('url')
    if not url:
        return jsonify(dict(code=400, msg='missing url')), 400

    # Whitelist domains to avoid an open proxy
    allowed_domains = [
        'm3u8.apiyhzy.com',
        'pic.jegms.com',
        'cdn.example.com'
    ]
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.split(':')[0]
    except Exception:
        return jsonify(dict(code=400, msg='invalid url')), 400

    if domain not in allowed_domains:
        return jsonify(dict(code=403, msg='domain not allowed')), 403

    try:
        upstream = requests.get(url, stream=True, timeout=15)
    except Exception as e:
        return jsonify(dict(code=502, msg='upstream fetch failed', detail=str(e))), 502

    # Build response streaming content and set CORS headers
    resp = Response(upstream.iter_content(chunk_size=4096), status=upstream.status_code)
    content_type = upstream.headers.get('Content-Type')
    if content_type:
        resp.headers['Content-Type'] = content_type
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
    resp.headers['Access-Control-Allow-Headers'] = 'Range,Accept,Content-Type'
    return resp
