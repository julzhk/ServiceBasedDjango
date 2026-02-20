from ServiceBasedDjango.shared_settings import *  # noqa: F401,F403

SERVICE_NAME = 'subscription_service'

INSTALLED_APPS = SHARED_APPS + [
    'django_json_widget',
    'services.subscription_service.subscription_interface',
    'services.subscription_service.AvroSchemaManager',
    'services.subscription_service.DocuSignIntegration',
    'services.subscription_service.EventManager',
    'services.subscription_service.FormComposer',
]

ROOT_URLCONF = 'services.subscription_service.urls_subscription_service'
WSGI_APPLICATION = 'ServiceBasedDjango.wsgi.application'

THEME_COLOR = 'blue'
