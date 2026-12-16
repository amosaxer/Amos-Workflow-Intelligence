import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(32)
    DATABASE = os.environ.get("DATABASE_PATH", str(BASE_DIR / "database" / "amos_workflow.sqlite3"))
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
