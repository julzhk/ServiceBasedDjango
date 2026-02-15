from django.conf import settings

THEME_PALETTES = {
    'blue': {
        '50': '#eff6ff',
        '100': '#dbeafe',
        '600': '#2563eb',
        '700': '#1d4ed8',
        '800': '#1e40af',
    },
    'emerald': {
        '50': '#ecfdf5',
        '100': '#d1fae5',
        '600': '#059669',
        '700': '#047857',
        '800': '#065f46',
    },
    'gray': {
        '50': '#f9fafb',
        '100': '#f3f4f6',
        '600': '#4b5563',
        '700': '#374151',
        '800': '#1f2937',
    },
}


def service_context(request):
    theme = getattr(settings, 'THEME_COLOR', 'gray')
    return {
        'service_name': getattr(settings, 'SERVICE_NAME', 'unknown'),
        'theme': theme,
        'theme_colors': THEME_PALETTES.get(theme, THEME_PALETTES['gray']),
    }
