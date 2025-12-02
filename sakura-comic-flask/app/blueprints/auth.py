from flask import Blueprint, request, jsonify, Response, url_for, current_app
from ..extensions import db, auth
from ..utils.auth_verify_util import generate_auth_token, parse_user_from_token, get_current_user_from_request
from sqlalchemy import text
from ..models.models import *
from sqlalchemy import inspect

auth_bp = Blueprint('auth_bp', __name__)


@auth_bp.route('/auth/login', methods=['POST'])
def login():
    try:
        json_data = request.json
        if not json_data:
            return jsonify({
                'code': 400,
                'message': '请输入账户和密码'
            })
        # accept either 'name' (current API) or 'username' (common client field)
        name = json_data.get('name') or json_data.get('username')
        password = json_data.get('password', None)
        if name and password:
            user = User.query.filter_by(name=name).first()  # 查找user表中第一个数据
            if user:
                # ensure we have latest values from DB (in case the DB was changed outside this session)
                try:
                    db.session.refresh(user)
                except Exception:
                    # refresh may fail if the object is expired or unchanged; ignore to keep login flow
                    pass
                if name == user.name and user.validate_password(password):
                    # include is_admin in token payload to let clients know role
                    # Re-query the user to ensure we have the freshest values from DB
                    try:
                        fresh_user = User.query.get(user.id)
                        if fresh_user is not None:
                            user = fresh_user
                    except Exception:
                        pass
                    # Log which DB URI the app is using (helps confirm we updated the same DB)
                    try:
                        current_app.logger.info('DB URI for login: %s', current_app.config.get('SQLALCHEMY_DATABASE_URI'))
                    except Exception:
                        pass

                    # Prefer attribute access, but if the attribute is missing (mapper mismatch)
                    # fall back to a raw SQL select to get authoritative is_admin from DB.
                    try:
                        is_admin_flag = bool(getattr(user, 'is_admin'))
                    except Exception:
                        try:
                            row = db.session.execute(text('SELECT is_admin FROM sakura_user WHERE id = :uid'), {'uid': user.id}).fetchone()
                            is_admin_flag = bool(row[0]) if row is not None else False
                        except Exception:
                            is_admin_flag = False
                    # Print to stderr and also log via current_app to ensure visibility in gunicorn logs
                    try:
                        print(f'login-debug: user id={user.id} name={user.name} is_admin={is_admin_flag}')
                        current_app.logger.info('login-debug: user id=%s name=%s is_admin=%s', user.id, user.name, is_admin_flag)
                    except Exception:
                        pass
                    # Append a short, guaranteed-to-write record to /tmp as a fallback (diagnostic)
                    try:
                        with open('/tmp/login-debug.log', 'a') as _lf:
                            _lf.write(f'login-debug: user id={user.id} name={user.name} is_admin={is_admin_flag}\n')
                    except Exception:
                        pass
                    token = generate_auth_token(user_id=user.id, name=name, effective_time=30, is_admin=is_admin_flag)
                    return jsonify({
                        'code': 200,
                        'message': 'Login successfully',
                        'token': 'JWT ' + token
                    })
        return jsonify({
                        'code': 400,
                        'message': '登录失败, 账户或密码不正确'
                    })
    except Exception as e:
        # Log full traceback to gunicorn error log so we can see the cause
        current_app.logger.exception('Unhandled exception in /auth/login')
        return jsonify(data={
            'code': 500,
            'message': 'Internal Server Error',
            'detail': str(e)
        }), 500


@auth_bp.route('/auth/register', methods=['POST'])
def register():
    json_data = request.json
    if not json_data:
        return jsonify({
            'code': 400,
            'message': '请输入账户和密码'
        })
    # accept either 'name' (current API) or 'username' (common client field)
    name = json_data.get('name') or json_data.get('username')
    password = json_data.get('password', None)
    if name and password:
        user = User.query.filter_by(name=name).first()  # 查找user表中是否有此用户名
        if user:
            return jsonify({
                'code': 400,
                'message': '注册失败, 当前用户名已被注册, 请更换用户名'
            })
        else:
            user = User(name=name)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            return jsonify({
                'code': 200,
                'message': '注册成功, 请重新登录'
            })
    return jsonify({
                'code': 400,
                'message': '注册失败, 账户或密码未填写'
            }
    )


@auth_bp.route('/auth/user', methods=['GET'])
@auth.login_required
def get_user():
    # Prefer reading fresh user info from DB (so is_admin and other fields are authoritative)
    user = get_current_user_from_request()
    if not user:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    user_dict = {'id': user.id, 'name': user.name, 'is_admin': bool(getattr(user, 'is_admin', False))}
    return jsonify({
                'code': 200,
                'message': '获取用户信息成功',
                'data': user_dict
            }
    )




@auth_bp.route('/api/check')
@auth.login_required
def check_token():
    print(request.headers)
    return jsonify({'message': 'scuess'})


@auth_bp.route('/admin/users', methods=['GET'])
@auth.login_required
def list_users():
    from flask import current_app
    try:
        current_app.logger.info('admin_list_users called, Authorization=%s', request.headers.get('Authorization'))
    except Exception:
        pass
    current = get_current_user_from_request()
    if not current:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if not getattr(current, 'is_admin', False):
        return jsonify({'code': 403, 'message': 'Forbidden, admin only'}), 403
    users = User.query.all()
    data = []
    for u in users:
        data.append({'id': u.id, 'name': u.name, 'is_admin': bool(getattr(u, 'is_admin', False))})
    return jsonify({'code': 200, 'message': 'users', 'data': data})


@auth_bp.route('/admin/users/<int:user_id>', methods=['GET'])
@auth.login_required
def get_user_info(user_id):
    current = get_current_user_from_request()
    if not current:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if current.id != user_id and not getattr(current, 'is_admin', False):
        return jsonify({'code': 403, 'message': '无权限查看该用户'}), 403
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 400, 'message': '用户不存在'})
    return jsonify({'code': 200, 'message': 'success', 'data': {'id': user.id, 'name': user.name, 'is_admin': bool(user.is_admin)}})


@auth_bp.route('/admin/users/<int:user_id>', methods=['PUT'])
@auth.login_required
def update_user(user_id):
    current = get_current_user_from_request()
    if not current:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if current.id != user_id and not getattr(current, 'is_admin', False):
        return jsonify({'code': 403, 'message': '无权限修改该用户'}), 403
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 400, 'message': '用户不存在'})
    json_data = request.json or {}
    name = json_data.get('name')
    password = json_data.get('password')
    is_admin = json_data.get('is_admin')
    try:
        if name:
            user.name = name
        if password:
            user.set_password(password)
        # 只有管理员可以修改 is_admin 字段
        if is_admin is not None and getattr(current, 'is_admin', False):
            user.is_admin = bool(is_admin)
        db.session.commit()
        return jsonify({'code': 200, 'message': '更新成功'})
    except Exception as e:
        db.session.rollback()
        raise e


@auth_bp.route('/admin/users/<int:user_id>', methods=['DELETE'])
@auth.login_required
def delete_user(user_id):
    current = get_current_user_from_request()
    if not current:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if not getattr(current, 'is_admin', False):
        return jsonify({'code': 403, 'message': 'Forbidden, admin only'}), 403
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 400, 'message': '用户不存在'})
    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({'code': 200, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        raise e


@auth_bp.route('/admin/users', methods=['POST'])
@auth.login_required
def create_user():
    """管理员：创建用户（仅管理员可设置 is_admin 字段）
    请求 JSON: { "name": "username", "password": "pwd", "is_admin": true/false (可选) }
    返回: { code:200, message:'created', data: { id: <new_id> } }
    """
    current = get_current_user_from_request()
    if not current:
        return jsonify({'code': 401, 'message': 'Unauthorized'}), 401
    if not getattr(current, 'is_admin', False):
        return jsonify({'code': 403, 'message': 'Forbidden, admin only'}), 403

    json_data = request.json or {}
    name = json_data.get('name')
    password = json_data.get('password')
    is_admin = json_data.get('is_admin', False)
    if not name or not password:
        return jsonify({'code': 400, 'message': 'name and password required'})

    # ensure username is unique
    if User.query.filter_by(name=name).first():
        return jsonify({'code': 400, 'message': 'username already exists'})
    try:
        user = User(name=name)
        user.set_password(password)
        # only an admin can set is_admin flag on creation
        user.is_admin = bool(is_admin)
        db.session.add(user)
        db.session.commit()
        return jsonify({'code': 200, 'message': 'created', 'data': {'id': user.id}})
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Failed to create user')
        return jsonify({'code': 500, 'message': 'internal error', 'detail': str(e)}), 500

@auth_bp.route('/debug/admin_status', methods=['GET'])
def debug_admin_status():
    """Temporary debug endpoint: returns DB URI, parsed token, ORM mapping and raw SQL is_admin for the token user.
    Call with `Authorization: JWT <token>` header. Remove this endpoint after debugging."""
    out = {'ok': True}
    try:
        out['db_uri'] = current_app.config.get('SQLALCHEMY_DATABASE_URI')
    except Exception as e:
        out['db_uri_error'] = str(e)

    auth_header = request.headers.get('Authorization', '')
    out['auth_header'] = auth_header
    token = auth_header.split()[-1] if auth_header else None
    if token:
        try:
            payload = parse_user_from_token(token)
            out['token_payload'] = payload
        except Exception as e:
            out['token_parse_error'] = str(e)
    else:
        out['token_payload'] = None

    # Inspect User model mapping
    try:
        mapper_info = {}
        insp = inspect(User)
        cols = [c.key for c in insp.columns]
        mapper_info['columns'] = cols
        out['user_mapper'] = mapper_info
    except Exception as e:
        out['user_mapper_error'] = str(e)

    # If token contained id, fetch raw SQL value
    try:
        user_id = None
        if isinstance(out.get('token_payload'), dict):
            user_id = out['token_payload'].get('id')
        if user_id:
            row = db.session.execute(text('SELECT id, name, is_admin FROM sakura_user WHERE id = :uid'), {'uid': user_id}).fetchone()
            out['raw_sql_user'] = dict(id=row[0], name=row[1], is_admin=bool(row[2])) if row is not None else None
        else:
            out['raw_sql_user'] = None
    except Exception as e:
        out['raw_sql_error'] = str(e)

    # Current user via get_current_user_from_request
    try:
        cu = get_current_user_from_request()
        if cu is None:
            out['current_user'] = None
        else:
            # don't expose password_hash
            ud = {k: getattr(cu, k) for k in ['id', 'name'] if hasattr(cu, k)}
            # try to include is_admin if available
            try:
                ud['is_admin'] = bool(getattr(cu, 'is_admin'))
            except Exception as e:
                ud['is_admin_error'] = str(e)
            out['current_user'] = ud
    except Exception as e:
        out['current_user_error'] = str(e)

    return jsonify(out)


@auth_bp.route('/debug/db_status', methods=['GET'])
def debug_db_status():
    """Return current DB URI and row counts for core tables to help debug missing data."""
    out = {}
    try:
        from flask import current_app
        out['db_uri'] = current_app.config.get('SQLALCHEMY_DATABASE_URI')
    except Exception as e:
        out['db_uri_error'] = str(e)

    tables = ['sakura_movtype', 'sakura_movinfo', 'sakura_movdetail', 'sakura_user']
    counts = {}
    try:
        for t in tables:
            try:
                row = db.session.execute(text(f"SELECT COUNT(*) FROM `{t}`")).fetchone()
                counts[t] = int(row[0]) if row is not None else 0
            except Exception as e:
                counts[t] = f'ERROR: {e}'
        out['counts'] = counts
    except Exception as e:
        out['counts_error'] = str(e)

    return jsonify(out)


@auth_bp.route('/debug/raw_users', methods=['GET'])
def debug_raw_users():
    """Temporary debug endpoint: return users without auth, shape matches /admin/users"""
    try:
        users = User.query.all()
        out = []
        for u in users:
            out.append({'id': u.id, 'name': u.name, 'is_admin': bool(getattr(u, 'is_admin', False))})
        return jsonify({'code': 200, 'message': 'users', 'data': out})
    except Exception as e:
        return jsonify({'code': 500, 'message': 'error', 'detail': str(e)})


@auth_bp.route('/debug/raw_vods', methods=['GET'])
def debug_raw_vods():
    """Temporary debug: return up to 50 rows from sakura_movdetail as raw JSON (no auth).
    Use this to confirm the database contains mov entries and their basic fields.
    """
    try:
        rows = db.session.execute(text('SELECT id, vod_name, vod_time FROM sakura_movdetail ORDER BY vod_time DESC LIMIT 50')).fetchall()
        out = []
        for r in rows:
            vid = int(r[0]) if r[0] is not None else None
            vname = r[1]
            vtime = r[2].strftime('%Y-%m-%d %H:%M:%S') if getattr(r[2], 'strftime', None) else (str(r[2]) if r[2] is not None else None)
            out.append({'id': vid, 'vod_name': vname, 'vod_time': vtime})
        return jsonify({'code': 200, 'message': 'raw_vods', 'data': out})
    except Exception as e:
        return jsonify({'code': 500, 'message': 'error', 'detail': str(e)})
