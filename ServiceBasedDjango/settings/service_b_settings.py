from ServiceBasedDjango.settings.shared_settings import *  # noqa: F401,F403

SERVICE_NAME = 'service_b'

INSTALLED_APPS = SHARED_APPS + [
    'service_b',
]

ROOT_URLCONF = 'ServiceBasedDjango.urls_service_b'
WSGI_APPLICATION = 'ServiceBasedDjango.wsgi.application'

THEME_COLOR = 'emerald'
