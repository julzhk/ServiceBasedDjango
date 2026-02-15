from ServiceBasedDjango.settings.shared_settings import *  # noqa: F401,F403

SERVICE_NAME = 'service_a'

INSTALLED_APPS = SHARED_APPS + [
    'service_a',
]

ROOT_URLCONF = 'ServiceBasedDjango.urls_service_a'
WSGI_APPLICATION = 'ServiceBasedDjango.wsgi.application'

THEME_COLOR = 'blue'
