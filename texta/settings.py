"""Κοινές ρυθμίσεις. Το dev.py και το prod.py κάνουν import από εδώ."""

from pathlib import Path
import os

from django.contrib.messages import constants as message_constants
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.environ['DJANGO_SECRET_KEY']

# Η διεύθυνση του admin - μυστική, από το .env (πρέπει να τελειώνει σε /)
ADMIN_URL = os.environ.get('ADMIN_URL', 'admin/')

# Cloudflare Turnstile - προστασία των φορμών από ρομπότ.
# Χωρίς μυστικό κλειδί ο έλεγχος παρακάμπτεται (τοπική ανάπτυξη).
TURNSTILE_SITE_KEY = os.environ.get('TURNSTILE_SITE_KEY', '')
TURNSTILE_SECRET = os.environ.get('TURNSTILE_SECRET', '')

# Το DEBUG και το ALLOWED_HOSTS ορίζονται στο dev.py / prod.py

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'widget_tweaks',
    'django_filters',
    'django.contrib.sitemaps',
    'textapp',
    'configurator',
    'sitecontent',
    'backoffice',
    'allauth',
    'allauth.account',
    'allauth.mfa',
]

SITE_ID = 16

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',
    # Υποχρεωτικό 2FA και λήξη συνεδρίας για το backoffice και το admin
    'backoffice.middleware.StaffMFARequiredMiddleware',
    'backoffice.middleware.NoIndexMiddleware',
]

ROOT_URLCONF = 'texta.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.i18n',
                'textapp.context_processors.seo',
            ],
        },
    },
]

WSGI_APPLICATION = 'texta.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ['DB_NAME'],
        'USER': os.environ['DB_USER'],
        'PASSWORD': os.environ['DB_PASSWORD'],
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization

LANGUAGE_CODE = 'el'

LANGUAGES = [
    ('el', 'Ελληνικά'),
    ('en', 'English'),
]

LOCALE_PATHS = [BASE_DIR / 'locale']

TIME_ZONE = 'Europe/Athens'

USE_I18N = True
USE_TZ = True

# Static & media - οι διαδρομές είναι κοινές, ποτέ ο ίδιος φάκελος

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Email

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ['EMAIL_HOST']
EMAIL_HOST_USER = os.environ['EMAIL_HOST_USER']
EMAIL_HOST_PASSWORD = os.environ['EMAIL_HOST_PASSWORD']
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', 587))
EMAIL_USE_TLS = True

CONTACT_EMAIL = os.environ['CONTACT_EMAIL']
DEFAULT_FROM_EMAIL = os.environ['DEFAULT_FROM_EMAIL']

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Cache κοινή για όλους τους workers του gunicorn - εκεί μετρούν τα όρια προσπαθειών.
# Μία φορά, τοπικά και στον server: python manage.py createcachetable
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'django_cache',
    }
}

# --- Σύνδεση στο backoffice (allauth): κωδικός μίας χρήσης στο email + authenticator ---

AUTHENTICATION_BACKENDS = ['allauth.account.auth_backends.AuthenticationBackend']

LOGIN_URL = 'account_login'
LOGIN_REDIRECT_URL = 'textapp:home'
ACCOUNT_LOGOUT_REDIRECT_URL = 'textapp:home'
ACCOUNT_ADAPTER = 'backoffice.adapter.AccountAdapter'

ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*']      # χωρίς συνθηματικό
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_PREVENT_ENUMERATION = False     # άγνωστο email: μήνυμα στην οθόνη, όχι email
ACCOUNT_EMAIL_VERIFICATION = 'mandatory'
ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = True
ACCOUNT_LOGIN_BY_CODE_ENABLED = True
ACCOUNT_EMAIL_SUBJECT_PREFIX = '[JB Car Textile] '

MFA_SUPPORTED_TYPES = ['totp', 'recovery_codes']
MFA_TOTP_ISSUER = 'JB Car Textile'      # όνομα στην εφαρμογή authenticator
MFA_TRUST_ENABLED = False               # 2FA σε κάθε σύνδεση

# Τα μηνύματα λάθους παίρνουν το κόκκινο του Bootstrap
MESSAGE_TAGS = {message_constants.ERROR: 'danger'}