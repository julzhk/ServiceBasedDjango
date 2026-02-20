from ServiceBasedDjango.shared_settings import *  # noqa: F401,F403

SERVICE_NAME = 'fulfillment_service'

INSTALLED_APPS = SHARED_APPS + [
    'services.fulfillment_service.fulfillment_interface',
]

ROOT_URLCONF = 'services.fulfillment_service.urls_fulfillment_service'
WSGI_APPLICATION = 'ServiceBasedDjango.wsgi.application'

THEME_COLOR = 'emerald'
