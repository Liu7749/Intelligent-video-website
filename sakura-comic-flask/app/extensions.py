from flask_sqlalchemy import SQLAlchemy
try:
	# flask-wtf may not be compatible with every Flask version in the environment
	# Import it defensively so a missing/incompatible package doesn't break simple scripts.
	from flask_wtf.csrf import CSRFProtect
except Exception:
	CSRFProtect = None
from flask_cors import CORS
from flask_httpauth import HTTPTokenAuth
from flask_apscheduler import APScheduler


scheduler = APScheduler()
auth = HTTPTokenAuth(scheme='JWT')
db = SQLAlchemy()
# Initialize csrf in factory when available to avoid import-time errors
csrf = CSRFProtect if CSRFProtect is not None else None
cors = CORS()