from ServiceBasedDjango.settings.shared_settings import *  # noqa: F401,F403

SERVICE_NAME = 'subscription_service'

INSTALLED_APPS = SHARED_APPS + [
    'services.subscription_service.subscription_interface',
]

ROOT_URLCONF = 'ServiceBasedDjango.urls_subscription_service'
WSGI_APPLICATION = 'ServiceBasedDjango.wsgi.application'

THEME_COLOR = 'blue'
