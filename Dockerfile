FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

COPY . .

ENV DJANGO_SETTINGS_MODULE=ServiceBasedDjango.settings.subscription_service_settings

EXPOSE 8000

CMD ["uv", "run", "gunicorn", "ServiceBasedDjango.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2"]
