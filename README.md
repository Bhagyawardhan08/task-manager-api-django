# Task Management REST API

A simple Task Management REST API built with **Django 5.2**, **Django REST Framework 3.18**, and **SQLite**.

## Features
- Full CRUD endpoints for tasks under `/api/tasks/`
- Strict validation at both the model/database and serializer layers
- Clear, structured JSON error responses with semantic HTTP status codes
- Django Admin registration for inspecting and managing tasks
- Automated unit and API tests

## Project Structure
```text
.
├── config/               # Django project settings, URLs, WSGI/ASGI config
├── tasks/                # Tasks app
│   ├── migrations/       # Database migrations
│   ├── admin.py          # Django Admin configuration
│   ├── models.py         # Task model and DB constraints
│   ├── serializers.py    # DRF serializer and validation rules
│   ├── tests.py          # Unit and API tests
│   ├── urls.py           # App-level URL routing
│   └── views.py          # APIView CRUD endpoints
├── .gitignore
├── GEMINI.md             # Project architecture & coding rules
├── manage.py
└── requirements.txt
```

## Task Schema
| Field | Type | Constraints | Default |
| --- | --- | --- | --- |
| `id` | Integer | Auto primary key, read-only | Auto-generated |
| `title` | String | Required, max 200 chars, non-empty / non-whitespace | — |
| `description` | String | Optional | `""` |
| `status` | String | Choice: `pending`, `in_progress`, `completed` | `"pending"` |
| `created_at` | DateTime (ISO 8601) | Read-only | Auto-set on creation |

## Setup

### 1. Create and activate a virtual environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Apply database migrations
```bash
python manage.py migrate
```

### 4. (Optional) Create an admin superuser
```bash
python manage.py createsuperuser
```

## Running the Server
```bash
python manage.py runserver
```
- API base URL: `http://127.0.0.1:8000/api/tasks/`
- Django Admin: `http://127.0.0.1:8000/admin/`

## Running Checks & Tests
```bash
python manage.py check
python manage.py test tasks
```

## API Endpoints
| Method | Endpoint | Description | Success | Errors |
| --- | --- | --- | --- | --- |
| `POST` | `/api/tasks/` | Create a new task | `201 Created` | `400 Bad Request` |
| `GET` | `/api/tasks/` | List all tasks (newest first) | `200 OK` | — |
| `GET` | `/api/tasks/<id>/` | Retrieve a task by ID | `200 OK` | `404 Not Found` |
| `PUT` | `/api/tasks/<id>/` | Full update of a task | `200 OK` | `400 Bad Request`, `404 Not Found` |
| `PATCH` | `/api/tasks/<id>/` | Partial update of a task | `200 OK` | `400 Bad Request`, `404 Not Found` |
| `DELETE` | `/api/tasks/<id>/` | Delete a task | `204 No Content` | `404 Not Found` |

Unsupported HTTP methods return `405 Method Not Allowed` with a JSON `{"detail": "..."}` error payload.

## Testing the API

### Using `curl`
```bash
# Create a task (201)
curl -X POST http://127.0.0.1:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Write API docs", "description": "Add curl examples", "status": "in_progress"}'

# List all tasks (200)
curl http://127.0.0.1:8000/api/tasks/

# Get a task by ID (200)
curl http://127.0.0.1:8000/api/tasks/1/

# Full update (200)
curl -X PUT http://127.0.0.1:8000/api/tasks/1/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Write API docs", "description": "Updated docs", "status": "completed"}'

# Partial update (200)
curl -X PATCH http://127.0.0.1:8000/api/tasks/1/ \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'

# Delete a task (204)
curl -X DELETE http://127.0.0.1:8000/api/tasks/1/

# Validation error — empty title (400)
curl -X POST http://127.0.0.1:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "   ", "status": "invalid"}'

# Missing task ID (404)
curl http://127.0.0.1:8000/api/tasks/99999/
```

### Using PowerShell (`Invoke-RestMethod`)
```powershell
# Create a task (201)
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/tasks/" `
  -ContentType "application/json" `
  -Body '{"title": "Write API docs", "status": "pending"}'

# List all tasks (200)
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/api/tasks/"

# Retrieve task 1 (200)
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/api/tasks/1/"

# Partial update (200)
Invoke-RestMethod -Method Patch -Uri "http://127.0.0.1:8000/api/tasks/1/" `
  -ContentType "application/json" `
  -Body '{"status": "completed"}'

# Delete task 1 (204)
Invoke-RestMethod -Method Delete -Uri "http://127.0.0.1:8000/api/tasks/1/"
```

### Example Error Responses
- **Empty / whitespace-only title (`400 Bad Request`):**
  ```json
  {
    "title": ["Title cannot be empty or whitespace-only."]
  }
  ```
- **Invalid status (`400 Bad Request`):**
  ```json
  {
    "status": ["Invalid status. Allowed values are: pending, in_progress, completed."]
  }
  ```
- **Missing task ID (`404 Not Found`):**
  ```json
  {
    "detail": "Task with id 99999 not found."
  }
  ```
