import atexit
import click
import logging
import logging.config
import os
import platform
from typing import Union

from flask import Flask

from app.settings import get_config, get_logging_config
from app.utils.avalon_logger import logger
from app.extensions import db, cors, scheduler
from app.blueprints.sakura_vod_info import vod_bp
from app.blueprints.comment import comment_bp
from app.blueprints.auth import auth_bp
from app.blueprints.video_collection import vd_col_bp
from app.blueprints.ai_search import ai_search_bp
from app.task.tasks import SakuarDataSchedule


def create_app(env: Union[str, None] = None) -> Flask:
    app = Flask(__name__)
    config = get_config(env)
    app.config.update(config)
    if not os.path.exists(app.config['LOGGING_PATH']):
        # 日志文件目录
        os.mkdir(app.config['LOGGING_PATH'])
    logging.config.dictConfig(get_logging_config())  # 载入日志配置
    db.init_app(app)
    # Ensure core user-related tables exist in development environments to avoid registration failures
    try:
        from sqlalchemy import text
        with app.app_context():
            essential_tables = {
                'sakura_user': '''CREATE TABLE `sakura_user` (
    `id` INT(11) NOT NULL AUTO_INCREMENT,
    `name` VARCHAR(30) NULL DEFAULT NULL COLLATE 'utf8mb4_bin',
    `password_hash` VARCHAR(128) NULL DEFAULT NULL COLLATE 'utf8mb4_bin',
    PRIMARY KEY (`id`) USING BTREE
) 
COLLATE='utf8mb4_bin'
ENGINE=InnoDB
AUTO_INCREMENT=42;''',
                'sakura_user_collection': '''CREATE TABLE `sakura_user_collection` (
    `id` INT(11) NOT NULL AUTO_INCREMENT,
    `user_id` INT(11) NULL DEFAULT NULL,
    `movdetail_id_list` LONGTEXT NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
    PRIMARY KEY (`id`) USING BTREE,
    INDEX `user_id` (`user_id`) USING BTREE
) 
COLLATE='utf8mb4_general_ci'
ENGINE=InnoDB
AUTO_INCREMENT=11;''',
                'sakura_comment': '''CREATE TABLE `sakura_comment` (
    `id` INT(11) NOT NULL AUTO_INCREMENT,
    `body` TEXT NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
    `reviewed` TINYINT(1) NULL DEFAULT NULL,
    `timestamp` DATETIME NULL DEFAULT NULL,
    `user_id` INT(11) NULL DEFAULT NULL,
    `replied_id` INT(11) NULL DEFAULT NULL,
    `movdetail_id` INT(11) NULL DEFAULT NULL,
    PRIMARY KEY (`id`) USING BTREE,
    INDEX `user_id` (`user_id`) USING BTREE,
    INDEX `replied_id` (`replied_id`) USING BTREE,
    INDEX `movdetail_id` (`movdetail_id`) USING BTREE,
    INDEX `ix_sakura_comment_timestamp` (`timestamp`) USING BTREE
)
COLLATE='utf8mb4_general_ci'
ENGINE=InnoDB;'''
            }
            for name, stmt in essential_tables.items():
                exists = db.session.execute(
                    text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = :t"),
                    {"t": name}
                ).scalar()
                if not exists:
                    try:
                        db.session.execute(text(stmt))
                        db.session.commit()
                        app.logger.info(f'Created missing table: {name}')
                    except Exception as e:
                        app.logger.warning(f'Failed to create table {name}: {e}')
                        db.session.rollback()
            # Ensure sakura_user has is_admin column (some older/partial schemas lack it)
            try:
                col_exists = db.session.execute(
                    text("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'sakura_user' AND column_name = 'is_admin'")
                ).scalar()
                if not col_exists:
                    app.logger.info('Adding missing column sakura_user.is_admin')
                    db.session.execute(text("ALTER TABLE sakura_user ADD COLUMN is_admin TINYINT(1) DEFAULT 0"))
                    db.session.commit()
            except Exception as e:
                app.logger.warning(f'Failed to ensure is_admin column: {e}')
            # Ensure password_hash column is large enough for modern hash formats
            try:
                row = db.session.execute(
                    text("SELECT CHARACTER_MAXIMUM_LENGTH FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'sakura_user' AND column_name = 'password_hash'")
                ).fetchone()
                if row is None or (row[0] is not None and int(row[0]) < 256):
                    app.logger.info('Altering sakura_user.password_hash to VARCHAR(512)')
                    try:
                        db.session.execute(text("ALTER TABLE sakura_user MODIFY COLUMN password_hash VARCHAR(512) NULL DEFAULT NULL COLLATE 'utf8mb4_bin'"))
                        db.session.commit()
                    except Exception as e:
                        app.logger.warning(f'Failed to alter password_hash column: {e}')
                        db.session.rollback()
            except Exception as e:
                app.logger.warning(f'Failed checking password_hash column: {e}')
    except Exception:
        # Avoid breaking app creation if table creation logic fails
        pass
    # csrf.init_app(app)
    # Enable CORS with support for credentials so frontends using withCredentials can authenticate
    cors.init_app(app, supports_credentials=True)
    __scheduler_init(app, scheduler)  # 初始化scheduler 加文件锁 防止多进程下任务重复启动
    app.register_blueprint(vod_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(comment_bp, url_prefix='/api')
    app.register_blueprint(vd_col_bp, url_prefix='/api')
    app.register_blueprint(ai_search_bp, url_prefix='/api')
    register_commands(app)
    register_process_request(app)
    return app


def __scheduler_init(app, scheduler):

    if platform.system() != 'Windows':
        # Linux 环境下
        fcntl = __import__("fcntl")
        f = open('scheduler.lock', 'wb')
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            scheduler.init_app(app)
            register_scheduler_job(scheduler)
            scheduler.start()
        except:
            pass

        def unlock():
            fcntl.flock(f, fcntl.LOCK_UN)
            f.close()

        atexit.register(unlock)
    else:
        # Window 环境下
        msvcrt = __import__('msvcrt')
        f = open('scheduler.lock', 'wb')
        try:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            scheduler.init_app(app)
            register_scheduler_job(scheduler)
            scheduler.start()
        except:
            pass

        def _unlock_file():
            try:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            except:
                pass

        atexit.register(_unlock_file)


def register_scheduler_job(scheduler):
    @scheduler.task('cron', id='job_1', day='*', hour='10', minute='47', second='01', misfire_grace_time=60)
    def scheduler_update_sakura():
        #  注册 定时任务
        logger.info('Start Update Sakura Data')
        sd = SakuarDataSchedule()
        with scheduler.app.app_context():
            sd.get_sakura_data()
        logger.info('Finish Update Sakura Data')


def register_process_request(app):
    @app.after_request
    def handler_after_request(response):
        # Set Access-Control-Allow-Origin to the request Origin when present
        origin = None
        try:
            from flask import request
            origin = request.headers.get('Origin')
        except Exception:
            origin = None
        if origin:
            response.headers['Access-Control-Allow-Origin'] = origin
        else:
            response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Credentials'] = 'true'
        # Allow common methods and echo requested headers for preflight
        response.headers['Access-Control-Allow-Methods'] = 'GET,POST,PUT,DELETE,OPTIONS'
        req_headers = None
        try:
            from flask import request
            req_headers = request.headers.get('Access-Control-Request-Headers')
        except Exception:
            req_headers = None
        if req_headers:
            response.headers['Access-Control-Allow-Headers'] = req_headers
        else:
            response.headers['Access-Control-Allow-Headers'] = 'Authorization,Content-Type'
        return response


def register_commands(app):
    @app.cli.command()
    def init_db():
        from extensions import db
        from task.tasks import SakuraData
        click.echo('Createing Databases')
        db.drop_all()
        db.create_all()
        # sk = SakuraData()
        # click.echo('Catching mov_type')
        # sk.insert_mov_type()
        # click.echo('Catching mov_info')
        # sk.crawl_mov_info_all()
        # click.echo('Catching mov_detail')
        # sk.crawl_mov_detail_all()

    @app.cli.command()
    def update_sakura_data():
        from comic_sakura.tasks import SakuarDataSchedule
        click.echo('Updateing Sakura Data')
        sd = SakuarDataSchedule()
        sd.get_sakura_data()


if __name__ == '__main__':
    app = create_app(env='PRODUCTION')
    app.run(host='0.0.0.0', debug=False)
