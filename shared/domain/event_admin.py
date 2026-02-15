"""
Admin support for reading domain events from Redis Streams.
"""

import json
from datetime import datetime, timezone

import redis
from django.conf import settings

DOMAIN_STREAMS = [
    'domain.category.renamed',
    'domain.category.archived',
    'domain.category.item_added',
    'domain.item.renamed',
    'domain.item.repriced',
    'domain.item.purchased',
    'domain.item.recategorized',
]


def _get_redis_client():
    return redis.from_url(
        getattr(settings, 'REDIS_URL', 'redis://localhost:6380/0'),
        decode_responses=True,
    )


def parse_domain_event(stream_name, entry_id, entry_data):
    payload_json = entry_data.get('payload')
    if not payload_json:
        return None

    try:
        payload = json.loads(payload_json)
    except (json.JSONDecodeError, TypeError):
        return None

    occurred_at = payload.get('occurred_at')
    timestamp = None
    if occurred_at:
        try:
            timestamp = datetime.fromisoformat(occurred_at)
        except ValueError:
            pass

    return {
        'stream': stream_name,
        'entry_id': entry_id,
        'event_id': payload.get('event_id', ''),
        'event_type': payload.get('event_type', 'unknown'),
        'aggregate_type': payload.get('aggregate_type', ''),
        'aggregate_id': payload.get('aggregate_id', ''),
        'data': json.dumps(payload.get('data', {}), indent=2),
        'actor': payload.get('actor', ''),
        'timestamp': timestamp,
    }


def read_domain_events(count=200):
    events = []
    connection_error = False
    try:
        client = _get_redis_client()
        for stream_name in DOMAIN_STREAMS:
            try:
                entries = client.xrevrange(stream_name, count=count)
            except redis.ResponseError:
                continue
            for entry_id, entry_data in entries:
                event = parse_domain_event(stream_name, entry_id, entry_data)
                if event:
                    events.append(event)
    except redis.ConnectionError:
        connection_error = True

    events.sort(
        key=lambda e: e['timestamp'] or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    return events, connection_error
