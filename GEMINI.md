# Task Management REST API — Project Rules

## Technology Stack
- **Framework:** Django + Django REST Framework (DRF)
- **Database:** SQLite (`db.sqlite3`, local development database)
- **Python Environment:** Local virtual environment in `.venv/`

## Architecture & Separation of Concerns
Keep project configuration in `config/` and domain logic inside dedicated Django apps (starting with `tasks/`). Within each app, strictly separate responsibilities:

- **`models.py`** — Data schema, field definitions, database constraints, defaults, and model-level helpers only. No HTTP or serialization logic.
- **`serializers.py`** — Input parsing, validation rules, and output representation. Keep request/response contracts explicit and avoid exposing internal fields unintentionally.
- **`views.py`** — Thin HTTP/API layer handling requests, delegating validation to serializers and persistence to models/querysets, and returning properly typed DRF `Response` objects with explicit status codes.
- **`urls.py`** — App-level URL routing included from `config/urls.py`. Use clear, RESTful, plural resource naming (e.g., `/api/tasks/`, `/api/tasks/<id>/`).
- **`admin.py`** — Django admin registrations only.
- **`tests.py` (or `tests/`)** — Automated API and unit tests covering happy paths, validation errors, and edge cases.

## Strict Validation
- Enforce constraints at **both** the model layer (e.g., `blank`, `null`, `max_length`, `choices`, DB constraints) and the serializer layer (field-level `validate_<field>` and object-level `validate`).
- Never trust raw `request.data`; always pass input through a serializer with `is_valid(raise_exception=True)` (or explicitly return `400 Bad Request` with structured errors).
- Reject empty/whitespace-only required strings, invalid enum/choice values, and out-of-range or malformed data.
- Keep read-only fields (e.g., `id`, `created_at`, `updated_at`) explicitly marked as `read_only`.

## Proper HTTP Status Codes
Use standard, semantically accurate HTTP status codes via `rest_framework.status`:

| Action | Success Status | Error Statuses |
| --- | --- | --- |
| List / Retrieve (`GET`) | `200 OK` | `404 Not Found` |
| Create (`POST`) | `201 Created` | `400 Bad Request` |
| Full / Partial Update (`PUT` / `PATCH`) | `200 OK` | `400 Bad Request`, `404 Not Found` |
| Delete (`DELETE`) | `204 No Content` | `404 Not Found` |
| Disallowed Method | — | `405 Method Not Allowed` |

Return consistent JSON error payloads (DRF's standard structured error format).

## Code Quality & Repository Hygiene
- Keep changes focused, minimal, and idiomatic to Django and DRF.
- Use `rest_framework.status` constants instead of hardcoded integer status codes.
- Always use `.venv` when running Python, `pip`, or `manage.py` commands.
- Keep `requirements.txt` updated whenever dependencies change.
- Never commit `.venv/`, `__pycache__/`, `*.pyc`, or `db.sqlite3` (enforced via `.gitignore`).
- Write and run Django/DRF tests and `python manage.py check` to verify changes.
