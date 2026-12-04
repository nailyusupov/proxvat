from .settings import *
DEBUG = False
SECRET_KEY = os.environ['SECRET_KEY']
if len(SECRET_KEY) < 50 or SECRET_KEY.startswith('local-'):
    raise RuntimeError('Set a strong production SECRET_KEY')
ALLOWED_HOSTS = ['proxvat.uz', 'www.proxvat.uz', 'localhost', '127.0.0.1']
CSRF_TRUSTED_ORIGINS = ['https://proxvat.uz', 'https://www.proxvat.uz']
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SECURE_REDIRECT_EXEMPT = [r'^healthz/$']
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 3600
SECURE_REFERRER_POLICY = 'same-origin'
STATIC_ROOT = BASE_DIR / 'staticfiles'
if not os.environ.get('DB_HOST') or not os.environ.get('DB_PASSWORD'):
    raise RuntimeError('Production PostgreSQL configuration required')
