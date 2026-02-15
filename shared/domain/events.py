"""
Domain event infrastructure.

Domain events represent things that happened in the business domain.
They complement CDC events (raw DB changes) by carrying semantic intent —
e.g. "item was purchased" vs "stock_quantity column changed".

Events are published to Redis Streams with key: domain.{event_type}
"""

import json
import logging
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

import redis
from django.conf import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DomainEvent:
    event_type: str
    aggregate_type: str
    aggregate_id: int
    data: dict[str, Any] = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    occurred_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    actor: str = ''


class _DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return str(obj)
        return super().default(obj)


def _get_redis_client():
    return redis.from_url(
        getattr(settings, 'REDIS_URL', 'redis://localhost:6380/0'),
        decode_responses=True,
    )


def publish_domain_event(event: DomainEvent) -> str | None:
    """
    Publish a domain event to a Redis Stream.
    Returns the stream entry ID on success, None on failure.
    """
    stream_key = f'domain.{event.event_type}'
    payload = json.dumps(asdict(event), cls=_DecimalEncoder)
    try:
        client = _get_redis_client()
        return client.xadd(stream_key, {'payload': payload})
    except redis.ConnectionError:
        logger.warning('Failed to publish domain event %s: Redis unavailable', event.event_type)
        return None
