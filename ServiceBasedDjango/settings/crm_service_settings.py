from ServiceBasedDjango.settings.shared_settings import *  # noqa: F401,F403

SERVICE_NAME = 'crm_service'

INSTALLED_APPS = SHARED_APPS + [
    'services.crm_service.crm_interface',
]

ROOT_URLCONF = 'ServiceBasedDjango.urls_crm_service'
WSGI_APPLICATION = 'ServiceBasedDjango.wsgi.application'

THEME_COLOR = 'amber'
