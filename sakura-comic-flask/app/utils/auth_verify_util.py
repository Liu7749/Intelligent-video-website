import datetime

from flask import current_app, jsonify
from ..extensions import auth
from authlib.jose import jwt, JoseError
from functools import wraps
from flask import request
from ..models.models import User
from ..extensions import db


def generate_auth_token(user_id, name, effective_time=30, **kwargs):
    """生成用于登录认证的JWT（json web token）, effective_time 生成的token的有效时长"""
    # 签名算法
    header = {'alg': 'HS256'}
    # 用于签名的密钥
    key = current_app.config['SECRET_KEY']
    # 待签名的数据负载
    data = {'id': user_id, 'name': name,
            'dead_time': (datetime.datetime.now() + datetime.timedelta(days=effective_time)).strftime("%Y-%m-%d")}
    data.update(**kwargs)
    token = jwt.encode(header=header, payload=data, key=key)
    # authlib may return bytes or str depending on version; handle both
    if isinstance(token, bytes):
        return token.decode()
    return token


def parse_user_from_token(token: str) -> dict:
    '''
    用于从token中解析用户信息
    :param token:
    :return:
    '''
    key = current_app.config['SECRET_KEY']
    data = dict(jwt.decode(token, key))
    return data


def get_current_user_from_request():
    """从请求头解析 token 并返回 User 实例或 None"""
    auth_header = request.headers.get('Authorization', '')
    if not auth_header:
        return None
    token = auth_header.split(' ')[-1]
    try:
        data = parse_user_from_token(token)
    except Exception:
        return None
    user_id = data.get('id')
    if not user_id:
        return None
    return User.query.get(user_id)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user_from_request()
        if not user:
            return jsonify(data={'code': 401, 'message': 'Unauthorized'}), 401
        if not getattr(user, 'is_admin', False):
            return jsonify(data={'code': 403, 'message': 'Forbidden, admin only'}), 403
        return f(*args, **kwargs)
    return decorated


# 将验证token的函数加载到auth对象中
# 此后auth.login_required 方法每次都会调用此函数来验证token
@auth.verify_token
def validate_token(token):
    """用于验证用户注册和用户修改密码或邮箱的token, 并完成相应的确认操作"""
    key = current_app.config['SECRET_KEY']
    if not token:
        return False
    # support tokens that may include a prefix like "JWT <token>" or "Bearer <token>"
    token_value = token.split()[-1]
    try:
        data = jwt.decode(token_value, key)
        dead_time = data.get('dead_time')
        if dead_time and datetime.datetime.strptime(dead_time, "%Y-%m-%d") > datetime.datetime.now():
            return True
        return False
    except JoseError:
        return False
    except Exception:
        # Log unexpected errors and fail safely
        try:
            current_app.logger.exception('Unexpected error validating token')
        except Exception:
            pass
        return False


@auth.error_handler
def error_handler():
    return jsonify(dict(data={'code': 401, 'message': '401 Unauthorized Access'}))                                                                                                                                                          