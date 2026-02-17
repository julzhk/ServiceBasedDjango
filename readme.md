Service Based Architecture
---

Exploring service based architecture with docker compose.

Two Services, one database. The database is shared between the services. Some tables are shared between the services, but not all: this means they may be updated/deployed independently, if there's 
no changes to these shared tables.

Stream-aligned teams
--
This suits teams oriented around specific functions and services. They should be multi-disciplinary and not technically aligned roles. HTMX supports this.

Anemic Domain Model
--
The domain model is not anemic now: the models are not just a representation of the database but also hold the validation and domain logic. This makes it harder to test and violates separating 
persistence from domain entities, however it makes it easier to use Django and leverages the ORM.

Services
---
Services: for transactions and domain events influencing multiple entities. 


---

Run management command: eg
```bash
docker compose exec subscription_service uv run python manage.py createsuperuser --noinput --username admin --email admin@example.com)

docker compose up -d  
```