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


class _NotShared(Exception):
    """What is in the key file's place cannot be used as the shared key."""


def _key_in_file(directory):
    directory = directory or tempfile.gettempdir()
    path = os.path.join(directory, SECRET_KEY_FILE)
    if not os.path.lexists(path):
        fd, tmp = tempfile.mkstemp(dir=directory, prefix=SECRET_KEY_FILE + '.')   # mode 0600
        try:
            with os.fdopen(fd, 'w', encoding='ascii') as f:
                f.write(secrets.token_hex(32))
            try:
                os.link(tmp, path)
            except FileExistsError:
                pass      # another worker got there first: its key is the one read below
        finally:
            try:
                os.unlink(tmp)
            except OSError:
                pass
    info = os.lstat(path)
    if not stat.S_ISREG(info.st_mode):
        raise _NotShared('%s is not a regular file' % path)
    if hasattr(os, 'getuid') and (info.st_uid != os.getuid() or info.st_mode & 0o077):
        raise _NotShared('%s belongs to another user or is open to others' % path)
    with open(path, 'rb') as f:
        key = f.read(200).strip()
    if len(key) != 64 or any(c not in b'0123456789abcdef' for c in key):
        raise _NotShared('%s does not hold a key (empty, partial or not ours)' % path)
    return key.decode('ascii')


def shared_random_key(directory=None):
    """The session key when SECRET_KEY is not set: random, never a constant in the code. Returns (key, problem).

    gunicorn starts several workers and each one imports this module, so a key drawn per process would sign a
    session in one worker that the next one rejects. The first worker writes its random key to a file only this
    user can read, in the temp directory, and the others read it: one key per container, gone with it. The file
    is created whole and atomically (a hard link fails if another worker got there first).

    This runs at import, so it never raises. If the file cannot be written or read, or what is there is not ours
    or not a key, the key is random for this process alone and `problem` says why (never the key): the workers
    then do not share a key, and app.py says so at startup. `problem` is None when the key is the shared one."""
    try:
        return _key_in_file(directory), None
    except _NotShared as e:
        problem = str(e)
    except Exception as e:      # no temp directory, no permission, no hard links, anything else: still a key
        problem = '%s while creating or reading the key file' % type(e).__name__
    return secrets.token_hex(32), problem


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
    # SECRET_KEY_PROBLEM is why that random key could not be shared between the workers (None when it is shared,
    # or when the variable is set).
    SECRET_KEY_FROM_ENV = bool(os.environ.get('SECRET_KEY'))
    SECRET_KEY, SECRET_KEY_PROBLEM = (
        (os.environ['SECRET_KEY'], None) if SECRET_KEY_FROM_ENV else shared_random_key())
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
