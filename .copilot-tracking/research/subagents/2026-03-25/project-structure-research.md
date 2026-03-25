# Flask User CRUD Application — Project Structure Research

## Research Topics

1. Flask Application Factory Pattern with configurable data file path
2. Complete project directory structure
3. Dependency management (uv + pyproject.toml)
4. User model fields for demo application
5. Route design for all CRUD operations
6. Template structure with Jinja2 inheritance
7. CSS/styling approach
8. Local development setup

---

## 1. Flask Application Factory Pattern

### Recommendation: `create_app()` with `test_config` parameter

Flask's official documentation recommends the application factory pattern for testability and multiple instance support. The factory function `create_app()` accepts an optional `test_config` dict that overrides default configuration.

**Key design for JSON file storage:**

```python
# app/__init__.py
import os
from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATA_FILE=os.path.join(app.instance_path, "users.json"),
    )

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.from_mapping(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    from . import routes
    app.register_blueprint(routes.bp)

    return app
```

**Why this works for testing:**
- Tests pass `test_config={"DATA_FILE": "/tmp/test_users.json"}` to use an isolated data file
- The `DATA_FILE` config key is read by the storage module via `current_app.config`
- No global state; each test can use a fresh app instance with its own data file

**References:**
- https://flask.palletsprojects.com/en/stable/tutorial/factory/
- https://flask.palletsprojects.com/en/stable/patterns/appfactories/

---

## 2. Project Directory Structure

### Recommended File Tree

```
MyPythonTestApp/
├── app/
│   ├── __init__.py          # create_app() factory
│   ├── routes.py            # Blueprint with all user routes
│   ├── storage.py           # JSON file CRUD operations (repository pattern)
│   ├── templates/
│   │   ├── base.html        # Base template with nav, CSS, flash messages
│   │   ├── users/
│   │   │   ├── list.html    # User list table
│   │   │   ├── add.html     # Add user form
│   │   │   └── edit.html    # Edit user form
│   └── static/
│       └── style.css        # Minimal custom CSS
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # pytest fixtures (app, client, sample data)
│   ├── test_routes.py       # Route/view tests
│   └── test_storage.py      # Storage module unit tests
├── instance/                # Auto-created at runtime, gitignored
│   └── users.json           # Default data file location
├── pyproject.toml           # Project config + dependencies (uv-managed)
├── README.md
└── .gitignore
```

### Design Decisions

- **`app/` package** (not `src/app/`): Simpler for a demo app; Flask auto-discovers `create_app()` in the package.
- **No blueprints subdirectory**: Single blueprint in `routes.py` is sufficient for a small CRUD app. Avoids over-engineering.
- **`storage.py` as a module** (not a class): Functions like `get_all_users(data_file)`, `get_user(data_file, user_id)`, etc. The data file path is passed as a parameter, making it testable without mocking.
- **`templates/users/` subdirectory**: Groups user-related templates together, following Flask convention for blueprint-organized templates.
- **`instance/` folder**: Flask's standard location for instance-specific data (gitignored). The JSON data file lives here by default.
- **`tests/` at project root**: Standard pytest convention. Mirrors `app/` module names with `test_` prefix.

---

## 3. Dependency Management

### Recommendation: `uv` with `pyproject.toml`

Per the workspace's uv-projects.instructions.md, use `uv` for environment and dependency management. This is the modern Python standard and avoids `requirements.txt` or `setup.py`.

**Setup commands:**

```bash
uv init
uv add flask
uv add --dev pytest pytest-mock ruff ipykernel ipywidgets tqdm
uv sync
uv lock
```

**`pyproject.toml` structure:**

```toml
[project]
name = "my-python-test-app"
version = "0.1.0"
description = "Flask demo app with user CRUD operations for HVE Core demonstrations"
requires-python = ">=3.11"
dependencies = [
    "flask>=3.1",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-mock>=3.14",
    "ruff>=0.9",
]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 120
target-version = "py311"
```

**Why uv + pyproject.toml:**
- Workspace instructions mandate `uv` for Python projects
- `pyproject.toml` is the PEP 621 standard; replaces `setup.py` and `requirements.txt`
- `uv lock` creates `uv.lock` for reproducible builds
- `uv add` automatically updates `pyproject.toml`

**Always-install packages** (per uv instructions): `ipykernel`, `ipywidgets`, `ruff`, `tqdm`, `pytest`

---

## 4. User Model Fields

### Recommended Fields for Demo

```python
{
    "id": "uuid-string",        # UUID4, auto-generated
    "username": "jdoe",         # Unique identifier, required
    "first_name": "Jane",       # Required
    "last_name": "Doe",         # Required
    "email": "jane@example.com",# Required, validated format
    "location": "Seattle, WA",  # Optional, free-text
    "department": "Engineering" # Optional, good for demo extensibility
}
```

### Design Notes

- **`id` as UUID string**: Avoids integer ID collisions when multiple processes write the file. `str(uuid.uuid4())` generates unique IDs.
- **`username`**: Primary lookup field, must be unique. Used in URL paths (e.g., `/users/jdoe/edit`). However, using UUID `id` in URLs is safer if usernames can change.
- **`department`**: Demonstrates adding a new field — the exact use case the user wants to show in HVE Core demos.
- **No password field**: This is a demo app for CRUD operations, not authentication. Passwords add complexity without serving the demo purpose.
- **No timestamps**: Could add `created_at` as a stretch goal, but not needed for MVP.

### Extensibility Pattern

Adding a new field (e.g., `phone`) requires changes in exactly 3 places:
1. `storage.py` — No changes needed (storage is field-agnostic, stores dicts)
2. `routes.py` — Add `request.form["phone"]` to the dict construction
3. `templates/users/add.html` and `edit.html` — Add form input field

This 3-location pattern is clean and easy to demonstrate.

---

## 5. Route Design

### URL Patterns and HTTP Methods

| Route               | Method | Handler Function | Description            |
|---------------------|--------|------------------|------------------------|
| `/`                 | GET    | `index()`        | Redirect to `/users`   |
| `/users`            | GET    | `list_users()`   | List all users         |
| `/users/add`        | GET    | `add_user()`     | Show add form          |
| `/users/add`        | POST   | `add_user()`     | Process add form       |
| `/users/<id>/edit`  | GET    | `edit_user(id)`  | Show edit form          |
| `/users/<id>/edit`  | POST   | `edit_user(id)`  | Process edit form       |
| `/users/<id>/delete`| POST   | `delete_user(id)`| Delete user, redirect   |

### Design Notes

- **No REST API**: This is a server-rendered app with form submissions. GET for display, POST for mutations.
- **Combined GET/POST handlers**: Flask convention for form routes — `methods=["GET", "POST"]`.
- **`<id>` parameter**: Use UUID string in URL. Using `/users/<id>/edit` instead of `/users/edit/<id>` for readability.
- **Delete via POST**: HTML forms don't support DELETE method natively. Use POST with a small form/button on the list or edit page.
- **Blueprint prefix**: Register routes under a blueprint with `url_prefix="/"` (or no prefix).
- **Flash messages**: Use `flask.flash()` for success/error feedback after add/edit/delete operations.
- **Redirects**: POST handlers redirect to `/users` on success (POST-Redirect-GET pattern).

### Blueprint Registration

```python
# app/routes.py
from flask import Blueprint

bp = Blueprint("users", __name__)

@bp.route("/users")
def list_users():
    ...
```

---

## 6. Template Structure

### Base Template with Inheritance

**`app/templates/base.html`** — Defines three blocks: `title`, `header`, `content`

```html
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{% block title %}{% endblock %} - User Manager</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <nav>
        <h1><a href="{{ url_for('users.list_users') }}">User Manager</a></h1>
    </nav>
    <main>
        {% for message in get_flashed_messages() %}
            <div class="flash">{{ message }}</div>
        {% endfor %}
        <header>
            <h2>{% block header %}{% endblock %}</h2>
        </header>
        {% block content %}{% endblock %}
    </main>
</body>
</html>
```

**Child templates** extend base and fill blocks:

```html
{# app/templates/users/list.html #}
{% extends "base.html" %}
{% block title %}Users{% endblock %}
{% block header %}Users{% endblock %}
{% block content %}
    <a href="{{ url_for('users.add_user') }}">Add User</a>
    <table>
        <thead>
            <tr>
                <th>Username</th><th>Name</th><th>Email</th>
                <th>Location</th><th>Actions</th>
            </tr>
        </thead>
        <tbody>
        {% for user in users %}
            <tr>
                <td>{{ user.username }}</td>
                <td>{{ user.first_name }} {{ user.last_name }}</td>
                <td>{{ user.email }}</td>
                <td>{{ user.location }}</td>
                <td>
                    <a href="{{ url_for('users.edit_user', id=user.id) }}">Edit</a>
                    <form method="post" action="{{ url_for('users.delete_user', id=user.id) }}" style="display:inline">
                        <button type="submit">Delete</button>
                    </form>
                </td>
            </tr>
        {% endfor %}
        </tbody>
    </table>
{% endblock %}
```

**Form templates** (`add.html`, `edit.html`) follow the same pattern with `<form method="post">` and labeled `<input>` fields.

---

## 7. CSS/Styling Approach

### Recommendation: Minimal Custom CSS

**Rationale:**
- Bootstrap/Tailwind add CDN dependencies and complexity for a demo
- The goal is demonstrating Flask patterns, not frontend frameworks
- Minimal CSS keeps the demo focused and the file tree small
- Flask tutorial itself uses custom CSS (~50 lines)

**`app/static/style.css`** — Covers:
- Basic reset and font stack
- Container/layout centering
- Table styling (borders, alternating rows)
- Form styling (labels, inputs, buttons)
- Flash message styling
- Navigation bar

**Approximate size**: 60–80 lines of CSS. Clean enough to look presentable without pulling in a framework.

---

## 8. Running Locally

### Setup and Run Commands

```bash
# 1. Clone and enter project
cd MyPythonTestApp

# 2. Initialize uv environment (if not already done)
uv sync

# 3. Activate virtual environment
source .venv/bin/activate

# 4. Run Flask development server
flask --app app run --debug

# 5. Open browser
# http://127.0.0.1:5000/users
```

### How Flask Discovers the App

- `flask --app app` tells Flask to look for `create_app()` in the `app` package (`app/__init__.py`).
- Flask auto-detects factories named `create_app` or `make_app`.
- `--debug` enables the debugger and auto-reload on code changes.

### Alternative: `python -m` entrypoint

Add to `app/__init__.py` or create a `run.py`:

```python
# run.py (optional, at project root)
from app import create_app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
```

Then: `python run.py`

The `flask --app app run --debug` approach is preferred because it matches Flask documentation and doesn't hardcode `debug=True`.

---

## 9. Storage Layer Design (Repository Pattern)

### `app/storage.py` — JSON File CRUD Module

```python
import json
import uuid
from pathlib import Path


def _read_data(data_file: str) -> list[dict]:
    """Read all users from JSON file."""
    path = Path(data_file)
    if not path.exists():
        return []
    content = path.read_text(encoding="utf-8")
    return json.loads(content) if content.strip() else []


def _write_data(data_file: str, users: list[dict]) -> None:
    """Write all users to JSON file."""
    path = Path(data_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(users, indent=2), encoding="utf-8")


def get_all_users(data_file: str) -> list[dict]:
    """Return all users."""
    return _read_data(data_file)


def get_user(data_file: str, user_id: str) -> dict | None:
    """Return a single user by ID, or None."""
    users = _read_data(data_file)
    return next((u for u in users if u["id"] == user_id), None)


def add_user(data_file: str, user_data: dict) -> dict:
    """Add a new user. Returns the user with generated ID."""
    users = _read_data(data_file)
    user_data["id"] = str(uuid.uuid4())
    users.append(user_data)
    _write_data(data_file, users)
    return user_data


def update_user(data_file: str, user_id: str, user_data: dict) -> dict | None:
    """Update an existing user. Returns updated user or None."""
    users = _read_data(data_file)
    for i, u in enumerate(users):
        if u["id"] == user_id:
            user_data["id"] = user_id
            users[i] = user_data
            _write_data(data_file, users)
            return user_data
    return None


def delete_user(data_file: str, user_id: str) -> bool:
    """Delete a user by ID. Returns True if deleted."""
    users = _read_data(data_file)
    filtered = [u for u in users if u["id"] != user_id]
    if len(filtered) < len(users):
        _write_data(data_file, filtered)
        return True
    return False
```

### Why This Design

- **Pure functions**: No class needed. Each function takes `data_file` as its first parameter.
- **Testable**: Tests pass a temp file path; no mocking of file I/O needed.
- **Field-agnostic**: Storage functions store whatever dict they receive. No schema enforcement in the storage layer — validation happens in routes.
- **Thread safety note**: For a demo app, this is acceptable. Production JSON file storage would need file locking. Not needed here.

### How Routes Use Storage

```python
from flask import current_app
from . import storage

@bp.route("/users")
def list_users():
    data_file = current_app.config["DATA_FILE"]
    users = storage.get_all_users(data_file)
    return render_template("users/list.html", users=users)
```

---

## 10. Test Fixtures Design

### `tests/conftest.py`

```python
import json
import os
import tempfile
import pytest
from app import create_app


@pytest.fixture()
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".json")
    app = create_app(test_config={
        "TESTING": True,
        "DATA_FILE": db_path,
    })

    yield app

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def sample_users(app):
    """Seed the data file with sample users."""
    users = [
        {
            "id": "test-id-1",
            "username": "jdoe",
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "location": "Seattle, WA",
            "department": "Engineering",
        },
    ]
    with open(app.config["DATA_FILE"], "w") as f:
        json.dump(users, f)
    return users
```

---

## Key Design Decisions Summary

| Decision | Choice | Rationale |
|----------|--------|-----------|
| App structure | Application factory (`create_app()`) | Testability, Flask best practice |
| Package name | `app/` | Simple, auto-discoverable by Flask CLI |
| Dependency tool | `uv` + `pyproject.toml` | Workspace instructions mandate uv; PEP 621 standard |
| Python version | 3.11+ | Per uv instructions default |
| Storage pattern | Pure functions with `data_file` parameter | No mocking needed in tests; field-agnostic |
| Data format | JSON array of user dicts | Simple, human-readable, no database overhead |
| ID generation | UUID4 strings | No collision risk; no sequential counter state |
| CSS approach | Minimal custom CSS (~70 lines) | Keeps demo focused on Flask patterns |
| Route style | Server-rendered with POST-Redirect-GET | Standard Flask web app pattern |
| Template engine | Jinja2 with base template inheritance | Flask default; 3 blocks (title, header, content) |
| Test framework | pytest with fixtures in conftest.py | Per workspace instructions; temp file isolation |
| Delete mechanism | POST form submission | HTML forms don't support DELETE method |

---

## References

- Flask Application Factory: https://flask.palletsprojects.com/en/stable/patterns/appfactories/
- Flask Tutorial Project Layout: https://flask.palletsprojects.com/en/stable/tutorial/layout/
- Flask Tutorial Factory: https://flask.palletsprojects.com/en/stable/tutorial/factory/
- Flask Testing: https://flask.palletsprojects.com/en/stable/testing/
- Flask Templates: https://flask.palletsprojects.com/en/stable/tutorial/templates/
- Workspace uv instructions: uv-projects.instructions.md (HVE Core extension)
- Workspace Python test instructions: python-tests.instructions.md (HVE Core extension)

---

## Follow-On Questions (Out of Scope)

- Should the app include seed data or a CLI command to populate sample users?
- Should there be a JSON schema validation step in routes before writing?
- Is there interest in adding pagination to the user list for larger datasets?
