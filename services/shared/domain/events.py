"""
Domain event infrastructure.

Domain events represent things that happened in the business domain.
They complement CDC events (raw DB changes) by carrying semantic intent —
e.g. "item was purchased" vs "stock_quantity column changed".

Events are published to Redis Streams with key: domain.{event_type}
"""

import functools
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


@dataclass(frozen=True)
class CommandResult:
    event_type: str
    data: dict[str, Any]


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


def _publish_domain_event(event: DomainEvent) -> str | None:
    stream_key = f'domain.{event.event_type}'
    payload = json.dumps(asdict(event), cls=_DecimalEncoder)
    try:
        client = _get_redis_client()
        return client.xadd(stream_key, {'payload': payload})
    except redis.ConnectionError:
        logger.warning('Failed to publish domain event %s: Redis unavailable', event.event_type)
        return None


def domain_command(method):
    """
    Decorator for domain command methods on Django models.

    The decorated method should return a dict — this becomes the event data.
    event_type is derived from {model_name}.{method_name},
    aggregate_type from the model class name.
    """
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        data = method(self, *args, **kwargs)
        aggregate_type = self.__class__.__name__.lower()
        event_type = f'{aggregate_type}.{method.__name__}'
        event = DomainEvent(
            event_type=event_type,
            aggregate_type=aggregate_type,
            aggregate_id=self.pk,
            data=data,
            actor=getattr(settings, 'SERVICE_NAME', 'unknown'),
        )
        _publish_domain_event(event)
        return CommandResult(event_type=event_type, data=data)
    return wrapper
