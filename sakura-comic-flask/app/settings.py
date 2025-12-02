import os
import yaml
from urllib.parse import quote_plus


def get_config(env='PRODUCTION'):
    with open('./config/config.yaml', 'r', encoding='utf-8') as f:
        configs = yaml.safe_load(f)
    if configs.get(env):
        config = configs[env]
    else:
        config = configs['COMMON']

    # 优先使用环境变量中指定的完整 URI
    env_uri = os.environ.get('SQLALCHEMY_DATABASE_URI')
    if env_uri:
        config['SQLALCHEMY_DATABASE_URI'] = env_uri
        return config

    # 或者通过分段环境变量构建连接字符串
    db_user = os.environ.get('DB_USER')
    db_pass = os.environ.get('DB_PASS')
    db_host = os.environ.get('DB_HOST')
    db_port = os.environ.get('DB_PORT')
    db_name = os.environ.get('DB_NAME')
    if db_user and db_pass and db_host and db_port and db_name:
        # 对密码做 URL 编码以防特殊字符
        safe_pass = quote_plus(db_pass)
        config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{db_user}:{safe_pass}@{db_host}:{db_port}/{db_name}"

    return config


def get_logging_config():
    with open('./config/logging.yaml', 'r', encoding='utf-8') as f:
        logging_config = yaml.safe_load(f)
    return logging_config


if __name__ == '__main__':
    print(get_logging_config())