import json
from datetime import datetime, timezone

import redis
from django.conf import settings
from django.contrib import admin
from django.contrib.admin.views.decorators import staff_member_required
from django.template.response import TemplateResponse
from django.urls import path

CDC_STREAMS = [
    'cdc.public.shared_category',
    'cdc.public.shared_item',
]

OPERATION_LABELS = {
    'r': 'Snapshot',
    'c': 'Create',
    'u': 'Update',
    'd': 'Delete',
}


def get_redis_client():
    return redis.from_url(
        getattr(settings, 'REDIS_URL', 'redis://localhost:6380/0'),
        decode_responses=True,
    )


def parse_cdc_event(stream_name, entry_id, entry_data):
    result = {
        'stream': stream_name,
        'entry_id': entry_id,
    }

    # Find the value payload — Debezium Redis sink uses the second field
    value_json = None
    for key, val in entry_data.items():
        try:
            parsed = json.loads(val)
            if 'payload' in parsed and 'op' in parsed.get('payload', {}):
                value_json = parsed
                break
        except (json.JSONDecodeError, TypeError):
            continue

    if not value_json:
        return None

    payload = value_json.get('payload', {})
    source = payload.get('source', {})

    result['table'] = source.get('table', 'unknown')
    result['op_code'] = payload.get('op', '?')
    result['operation'] = OPERATION_LABELS.get(result['op_code'], result['op_code'])

    ts_ms = payload.get('ts_ms')
    if ts_ms:
        result['timestamp'] = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
    else:
        result['timestamp'] = None

    result['before'] = json.dumps(payload.get('before'), indent=2) if payload.get('before') else None
    result['after'] = json.dumps(payload.get('after'), indent=2) if payload.get('after') else None
    result['tx_id'] = source.get('txId')

    return result


def read_cdc_events(count=200):
    events = []
    connection_error = False
    try:
        client = get_redis_client()
        for stream_name in CDC_STREAMS:
            try:
                entries = client.xrevrange(stream_name, count=count)
            except redis.ResponseError:
                continue
            for entry_id, entry_data in entries:
                event = parse_cdc_event(stream_name, entry_id, entry_data)
                if event:
                    events.append(event)
    except redis.ConnectionError:
        connection_error = True

    events.sort(
        key=lambda e: e['timestamp'] or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    return events, connection_error


@staff_member_required
def cdc_events_view(request):
    stream_filter = request.GET.get('stream', '')
    op_filter = request.GET.get('op', '')

    events, connection_error = read_cdc_events()

    if stream_filter:
        events = [e for e in events if stream_filter in e['stream']]
    if op_filter:
        events = [e for e in events if e['op_code'] == op_filter]

    context = {
        **admin.site.each_context(request),
        'title': 'CDC Events (Debezium)',
        'events': events,
        'connection_error': connection_error,
        'stream_filter': stream_filter,
        'op_filter': op_filter,
        'streams': CDC_STREAMS,
        'operations': OPERATION_LABELS,
    }
    return TemplateResponse(request, 'admin/cdc_events.html', context)


@staff_member_required
def domain_events_view(request):
    from services.shared.domain.event_admin import DOMAIN_STREAMS, read_domain_events

    event_type_filter = request.GET.get('event_type', '')
    aggregate_filter = request.GET.get('aggregate', '')

    events, connection_error = read_domain_events()

    if event_type_filter:
        events = [e for e in events if e['event_type'] == event_type_filter]
    if aggregate_filter:
        events = [e for e in events if e['aggregate_type'] == aggregate_filter]

    event_types = [s.replace('domain.', '') for s in DOMAIN_STREAMS]

    context = {
        **admin.site.each_context(request),
        'title': 'Domain Events',
        'events': events,
        'connection_error': connection_error,
        'event_type_filter': event_type_filter,
        'aggregate_filter': aggregate_filter,
        'event_types': event_types,
    }
    return TemplateResponse(request, 'admin/domain_events.html', context)


def register_cdc_admin_urls():
    if getattr(admin.site.__class__, '_cdc_urls_patched', False):
        return

    original_get_urls = admin.site.__class__.get_urls

    def patched_get_urls(self):
        custom_urls = [
            path('cdc-events/', cdc_events_view, name='cdc-events'),
            path('domain-events/', domain_events_view, name='domain-events'),
        ]
        return custom_urls + original_get_urls(self)

    admin.site.__class__.get_urls = patched_get_urls
    admin.site.index_template = 'admin/cdc_index.html'
    admin.site.__class__._cdc_urls_patched = True
