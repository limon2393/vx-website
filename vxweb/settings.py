"""VX Services website settings. Server-specific values live in private/site.json (never in the web folder)."""
import json, os, secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PRIVATE = BASE_DIR / 'private'
PRIVATE.mkdir(mode=0o700, exist_ok=True)
CONFIG = PRIVATE / 'site.json'
if not CONFIG.exists():
    fd = os.open(CONFIG, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as f:
        json.dump({'secret_key': secrets.token_urlsafe(64), 'debug': False, 'preview': True,
                   'hosts': ['new.vxlimited.com'], 'media_root': '', 'contact_to': [],
                   'mail_from': 'noreply@vxlimited.com'}, f, indent=2)
CFG = json.loads(CONFIG.read_text())

SECRET_KEY = CFG['secret_key']
DEBUG = CFG.get('debug') is True
PREVIEW = CFG.get('preview', True)          # preview copy: hidden from search engines, sends no email
ALLOWED_HOSTS = CFG['hosts']
CSRF_TRUSTED_ORIGINS = [f'https://{h}' for h in ALLOWED_HOSTS]

INSTALLED_APPS = [
    'vxweb.admin_app.VXAdminConfig',
    'django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions',
    'django.contrib.messages', 'django.contrib.staticfiles', 'django.contrib.sitemaps',
    'django_otp', 'django_otp.plugins.otp_totp', 'django_otp.plugins.otp_static',
    'axes', 'website',
]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'website.security.HeadersMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django_otp.middleware.OTPMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'axes.middleware.AxesMiddleware',
]
ROOT_URLCONF = 'vxweb.urls'
WSGI_APPLICATION = 'passenger_wsgi.application'
TEMPLATES = [
    {'BACKEND': 'django.template.backends.jinja2.Jinja2', 'APP_DIRS': True,
     'OPTIONS': {'environment': 'website.jinja.environment',
                 'context_processors': ['website.jinja.common', 'django.contrib.messages.context_processors.messages']}},
    {'BACKEND': 'django.template.backends.django.DjangoTemplates', 'APP_DIRS': True, 'DIRS': [BASE_DIR / 'website' / 'templates'],
     'OPTIONS': {'context_processors': ['django.template.context_processors.request',
                                        'django.contrib.auth.context_processors.auth',
                                        'django.contrib.messages.context_processors.messages']}},
]
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': PRIVATE / 'site.sqlite3',
                         'OPTIONS': {'timeout': 20, 'transaction_mode': 'IMMEDIATE',
                                     'init_command': 'PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;'}}}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache', 'LOCATION': PRIVATE / 'cache'}}

# --- Sign-in ---
AUTH_USER_MODEL = 'website.User'
AUTHENTICATION_BACKENDS = ['axes.backends.AxesStandaloneBackend', 'django.contrib.auth.backends.ModelBackend']
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 12}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
PASSWORD_HASHERS = ['django.contrib.auth.hashers.ScryptPasswordHasher', 'django.contrib.auth.hashers.PBKDF2PasswordHasher']
PASSWORD_RESET_TIMEOUT = 60 * 60 * 24
LOGIN_URL = 'admin:login'
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 0.5                      # hours
AXES_LOCKOUT_PARAMETERS = [['username', 'ip_address']]
AXES_USERNAME_FORM_FIELD = 'username'
AXES_USERNAME_CALLABLE = 'website.security.login_name'
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_CALLABLE = 'website.security.locked_out'
OTP_TOTP_ISSUER = 'VX Services website'

SESSION_COOKIE_AGE = 60 * 60 * 8
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_HTTPONLY = CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = CSRF_COOKIE_SAMESITE = 'Lax'
SECURE_SSL_REDIRECT = SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = not DEBUG
if not DEBUG:
    SESSION_COOKIE_NAME, CSRF_COOKIE_NAME = '__Host-vxsession', '__Host-vxcsrf'
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin'
X_FRAME_OPTIONS = 'SAMEORIGIN'

# --- Files ---
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
            'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'}}
WHITENOISE_MAX_AGE = 60 * 60 * 24 * 7
MEDIA_URL = '/media/'
MEDIA_ROOT = CFG.get('media_root') or BASE_DIR / 'media'
FILE_UPLOAD_PERMISSIONS = 0o644
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
DATA_UPLOAD_MAX_NUMBER_FILES = 40

# --- Email ---
EMAIL_BACKEND = 'django.core.mail.backends.dummy.EmailBackend' if PREVIEW else 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST, EMAIL_PORT, EMAIL_TIMEOUT = 'localhost', 25, 10
DEFAULT_FROM_EMAIL = SERVER_EMAIL = CFG.get('mail_from', 'noreply@vxlimited.com')
CONTACT_TO = CFG.get('contact_to', [])

LANGUAGE_CODE, TIME_ZONE, USE_I18N, USE_TZ = 'en-gb', 'Asia/Dhaka', True, True
LOGGING = {'version': 1, 'disable_existing_loggers': False,
           'handlers': {'file': {'class': 'logging.handlers.RotatingFileHandler', 'filename': PRIVATE / 'site.log',
                                 'maxBytes': 2_000_000, 'backupCount': 3, 'level': 'WARNING', 'delay': True}},
           'root': {'handlers': ['file'], 'level': 'WARNING'}}
