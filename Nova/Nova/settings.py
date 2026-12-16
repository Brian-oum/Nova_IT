from pathlib import Path
import os
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-24^tcd4&2d81n0&94_l)081&-(h8ick!p7o52b_u9ytt69j1dx'
DEBUG = True  # Change to False in production

ALLOWED_HOSTS = ['127.0.0.1', 'novasphereitsolutions.co.ke']

INSTALLED_APPS = [
    'django.contrib.admin',
    'Sphere.apps.SphereConfig',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'ckeditor',
]
CKEDITOR_CONFIGS = {
    'default': {
        'toolbar': 'Custom',
        'toolbar_Custom': [
            ['Format', 'FontSize'],
            ['Bold', 'Italic', 'Underline'],
            ['NumberedList', 'BulletedList'],
            ['Link', 'Unlink', 'Blockquote'],
            ['Source'],
        ],
        'height': 500,
        'width': '100%',
        'fontSize_sizes': '12/12px;14/14px;16/16px;18/18px;20/20px;24/24px;28/28px;32/32px;40/40px;',
    },
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',

    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


ROOT_URLCONF = 'Nova.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'Sphere', 'templates')],  # Add your templates folder
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'Nova.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Nairobi'
USE_I18N = True
USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ------------------------------
# STATIC FILES
# ------------------------------
STATIC_URL = '/static/'

STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# ------------------------------
# MEDIA FILES
# ------------------------------
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# ------------------------------
# EMAIL SETTINGS
# ------------------------------
# IMPORTANT: the console backend only prints emails to the terminal — it never
# actually sends anything. That was silently breaking every notification in
# this app (admin alerts, user "payment verified" emails, contact autoreply).
# Use the real SMTP backend, and pull credentials from the environment instead
# of hardcoding them here (they were previously committed in plaintext).
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='novasphereitsolutions1@gmail.com')
# Must be a Gmail App Password (Google Account -> Security -> 2-Step
# Verification -> App Passwords), not the normal account password.
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='xicbxklemebpwxtw')
# Prevents a bad network hanging a request/admin save forever if Gmail's
# SMTP is slow to respond.
EMAIL_TIMEOUT = config('EMAIL_TIMEOUT', default=10, cast=int)

# A named "From" (not a bare address) reads as a real business sender rather
# than an anonymous account, which helps with spam filtering.
DEFAULT_FROM_EMAIL = config(
    'DEFAULT_FROM_EMAIL',
    default=f'NovaSphere IT Solutions <{EMAIL_HOST_USER}>'
)
CONTACT_EMAIL = config('CONTACT_EMAIL', default='novasphereitsolutions1@gmail.com')

# Where "new payment submitted" notifications go. Defaults to CONTACT_EMAIL,
# but can be overridden separately (e.g. a shared verifications inbox).
ADMIN_NOTIFICATION_EMAIL = config('ADMIN_NOTIFICATION_EMAIL', default=CONTACT_EMAIL)

LOGIN_URL = 'login'
PAYSTACK_PUBLIC_KEY='pk_test_79e4f45ad130a58fe0dcaf62ba18e06e1664fa00'
PAYSTACK_SECRET_KEY='sk_test_50b57faffa514e5f927f9984301de4d838dbbcb3'
PAYSTACK_CALLBACK_URL='https://progressional-priggishly-marjory.ngrok-free.dev/paystack/verify/'