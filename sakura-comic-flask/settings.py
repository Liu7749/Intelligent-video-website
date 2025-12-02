"""
Compatibility shim for deployments that import `settings` from project root.

Some older deployments or wsgi files may do `from settings import get_config`.
Keep this small shim so both `settings` and `app.settings` work.
"""
from app.settings import get_config, get_logging_config

__all__ = ["get_config", "get_logging_config"]
