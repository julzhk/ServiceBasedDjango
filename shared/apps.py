from django.apps import AppConfig


class SharedConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shared'

    def ready(self):
        from shared.cdc_admin import register_cdc_admin_urls

        register_cdc_admin_urls()
