"""
Configuration settings for Dialfa Analytics Dashboard
"""
import os
import secrets
import stat
import tempfile
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY_FILE = 'dialfa-bi-session-key'


def shared_random_key(directory=None):
    """The session key when SECRET_KEY is not set: random, never a constant in the code.

    gunicorn starts several workers and each one imports this module, so a key drawn per process would sign a
    session in one worker that the next one rejects. The first worker writes its random key to a file only this
    user can read, in the temp directory, and the others read it: one key per container, gone with it. The file
    is created whole and atomically (a hard link fails if another worker got there first). If the file cannot be
    written, or what is there is not ours or not a key, the key is random for this process alone."""
    path = os.path.join(directory or tempfile.gettempdir(), SECRET_KEY_FILE)
    try:
        if not os.path.lexists(path):
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=SECRET_KEY_FILE + '.')   # mode 0600
            try:
                with os.fdopen(fd, 'w') as f:
                    f.write(secrets.token_hex(32))
                try:
                    os.link(tmp, path)
                except FileExistsError:
                    pass
            finally:
                os.unlink(tmp)
        info = os.lstat(path)
        ours = stat.S_ISREG(info.st_mode) and (
            not hasattr(os, 'getuid') or (info.st_uid == os.getuid() and not info.st_mode & 0o077))
        if ours:
            with open(path) as f:
                key = f.read().strip()
            if len(key) == 64 and all(c in '0123456789abcdef' for c in key):
                return key
    except OSError:
        pass
    return secrets.token_hex(32)

class Config:
    # Azure SQL Server (xERP and the old SPISA). No default user or password: they come only from the
    # environment (Railway variables). Without them xERP is "no configurado" and the app still starts.
    DB_SERVER = os.environ.get('DB_SERVER', 'dialfa.database.windows.net')
    DB_USER = os.environ.get('DB_USER', '')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    XERP_CONFIGURED = bool(DB_SERVER and DB_USER and DB_PASSWORD)
    SPISA_DB = os.environ.get('SPISA_DB', 'SPISA')
    XERP_DB = os.environ.get('XERP_DB', 'xERP')

    # SPISA PostgreSQL (Railway) - direct connection for analytics queries
    SPISA_PG_URL = os.environ.get('SPISA_PG_URL', '')
    
    # Connection string template - working configuration
    CONNECTION_STRING = (
        'DRIVER={{ODBC Driver 17 for SQL Server}};'
        'SERVER={server};'
        'DATABASE={database};'
        'UID={user};'
        'PWD={password};'
        'Encrypt=yes;'
        'TrustServerCertificate=yes;'
        'Connection Timeout=30;'
    )
    
    # Flask Configuration
    # The key that signs the login session comes from the environment (a Railway variable). Without it the app
    # still starts, on a random key (shared_random_key): sessions end when the container is replaced, and
    # app.py warns at startup. There is no default value in the code.
    SECRET_KEY_FROM_ENV = bool(os.environ.get('SECRET_KEY'))
    SECRET_KEY = os.environ.get('SECRET_KEY') or shared_random_key()
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Analytics Configuration
    CACHE_TIMEOUT = 300  # 5 minutes
    MAX_RECORDS = 10000
    EXPORT_PATH = 'exports/'
    
    # Chart Configuration
    CHART_COLORS = {
        'primary': '#033663',
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'info': '#17a2b8'
    }
    
    # Business Rules
    HIGH_RISK_THRESHOLD = 0.5  # 50% overdue
    MEDIUM_RISK_THRESHOLD = 0.2  # 20% overdue
    SLOW_MOVING_DAYS = 180  # Days without sales
    DEAD_STOCK_DAYS = 365  # Days without sales
    
    # Currency and Tax Configuration
    DEFAULT_CURRENCY = 'ARS'  # Argentine Pesos
    TAX_RATE = 0.21  # 21% IVA (Value Added Tax)
    CURRENCY_SYMBOL = 'ARS'  # Show currency code explicitly
    
    # Internationalization Configuration
    LANGUAGES = {
        'en': 'English',
        'es': 'Español'
    }
    BABEL_DEFAULT_LOCALE = 'es'
    BABEL_DEFAULT_TIMEZONE = 'UTC'
