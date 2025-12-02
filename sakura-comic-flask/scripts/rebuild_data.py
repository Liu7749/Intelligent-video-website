#!/usr/bin/env python3
"""
Rebuild crawled data:
- Truncate core tables (movtype, movinfo, movdetail)
- Re-run crawler to repopulate types, info and detail

Usage:
    python scripts/rebuild_data.py

Note: this script runs inside the Flask app context so SQLAlchemy is available.
"""
from app.factory import create_app
from app.task.tasks import SakuraData
from app.extensions import db
from sqlalchemy import text


def main():
    app = create_app()
    with app.app_context():
        # ensure essential tables exist (create minimal schema from config/create_table.sql)
        print("[0/4] Ensuring essential tables exist...")
        essential = {}
        essential["sakura_movtype"] = '''CREATE TABLE `sakura_movtype` (
    `type_id` INT(11) NOT NULL AUTO_INCREMENT,
    `type_name` VARCHAR(20) NOT NULL COLLATE 'utf8mb4_general_ci',
    PRIMARY KEY (`type_id`) USING BTREE
) 
COLLATE='utf8mb4_general_ci'
ENGINE=InnoDB
AUTO_INCREMENT=35;'''

        essential["sakura_movinfo"] = '''CREATE TABLE `sakura_movinfo` (
    `id` INT(11) NOT NULL AUTO_INCREMENT,
    `type_id` INT(11) NULL DEFAULT NULL,
    `type_name` VARCHAR(20) NOT NULL COLLATE 'utf8mb4_general_ci',
    `vod_en` TEXT NOT NULL COLLATE 'utf8mb4_general_ci',
    `vod_id` INT(11) NOT NULL,
    `vod_name` TEXT NOT NULL COLLATE 'utf8mb4_general_ci',
    `vod_play_from` TEXT NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
    `vod_remarks` TEXT NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
    `vod_time` DATETIME NULL DEFAULT NULL,
    PRIMARY KEY (`id`, `vod_id`) USING BTREE,
    INDEX `type_id` (`type_id`) USING BTREE,
    CONSTRAINT `sakura_movinfo_ibfk_1` FOREIGN KEY (`type_id`) REFERENCES `movie`.`sakura_movtype` (`type_id`) ON UPDATE RESTRICT ON DELETE RESTRICT
) 
COLLATE='utf8mb4_general_ci'
ENGINE=InnoDB
AUTO_INCREMENT=63781;'''

        for name, stmt in essential.items():
            exists = db.session.execute(
                text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = :t"),
                {"t": name}
            ).scalar()
            if not exists:
                print(f" - CREATE {name} (missing)")
                try:
                    db.session.execute(text(stmt))
                    db.session.commit()
                except Exception as e:
                    print(f"Failed to create {name}:", e)
                    db.session.rollback()
            else:
                print(f" - EXISTS {name}")

        print("[1/4] Disabling foreign key checks and truncating tables...")
        db.session.execute(text("SET FOREIGN_KEY_CHECKS=0;"))
        tables = ["sakura_movdetail", "sakura_movinfo", "sakura_movtype"]
        # check existence before truncating to avoid errors when some tables are missing
        for t in tables:
            exists = db.session.execute(
                text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = :t"),
                {"t": t}
            ).scalar()
            if exists:
                print(f" - TRUNCATE {t}")
                db.session.execute(text(f"TRUNCATE TABLE `{t}`;"))
            else:
                print(f" - SKIP {t} (does not exist)")
        db.session.execute(text("SET FOREIGN_KEY_CHECKS=1;"))
        db.session.commit()

        print("[2/4] Initializing crawler and inserting mov types...")
        sd = SakuraData()
        try:
            sd.insert_mov_type()
        except Exception as e:
            print("Warning: insert_mov_type failed:", e)

        print("[3/4] Crawling mov_info pages...")
        try:
            sd.crawl_mov_info_all()
        except Exception as e:
            print("Warning: crawl_mov_info_all failed:", e)

        print("[4/4] Crawling mov_detail pages...")
        try:
            sd.crawl_mov_detail_all()
        except Exception as e:
            print("Warning: crawl_mov_detail_all failed:", e)

        print("Done. Verify data with MySQL or application endpoints.")


if __name__ == '__main__':
    main()
