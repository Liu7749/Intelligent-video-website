#!/usr/bin/env python3
"""Create or promote a user to admin.

Usage:
  # create admin user 'admin' with password 'pass123'
  python scripts/create_admin.py --username admin --password pass123

If the user exists, this script will set is_admin=True and update the password.
"""
import argparse
from app.factory import create_app
from app.extensions import db
from app.models.models import User


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--username', '-u', required=True)
    parser.add_argument('--password', '-p', required=True)
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        user = User.query.filter_by(name=args.username).first()
        if user:
            print(f"Updating existing user '{args.username}' -> set admin and update password")
            user.set_password(args.password)
            try:
                user.is_admin = True
            except Exception:
                # some old models may not have is_admin attribute mapped; set via raw SQL
                db.session.execute("UPDATE sakura_user SET is_admin=1 WHERE name=:n", {'n': args.username})
            db.session.add(user)
            db.session.commit()
            print('Done')
        else:
            print(f"Creating user '{args.username}' as admin")
            u = User(name=args.username)
            u.set_password(args.password)
            try:
                u.is_admin = True
            except Exception:
                pass
            db.session.add(u)
            db.session.commit()
            # ensure column exists and is set (in case model mapping differs)
            db.session.execute("UPDATE sakura_user SET is_admin=1 WHERE name=:n", {'n': args.username})
            db.session.commit()
            print('Done')


if __name__ == '__main__':
    main()
