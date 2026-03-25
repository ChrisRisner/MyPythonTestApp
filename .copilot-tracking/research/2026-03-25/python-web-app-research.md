<!-- markdownlint-disable-file -->
# Task Research: Python Web Application for HVE Core Demo

Build a simple Python web application demonstrating user CRUD operations (list, add, edit) with local file-based storage and comprehensive test coverage. The application will later be used to demonstrate HVE Core workflows (research, plan, implement) for adding new fields to the user object.

## Task Implementation Requests

* Build a Python web application with user list, add, edit functionality
* User model with fields: username, first name, last name, location, email, and other basic user fields
* Local file-based data storage (no database)
* Comprehensive test coverage for all application capabilities
* Application must run locally
* Structure should support future HVE Core demonstrations (adding new fields)

## Scope and Success Criteria

* Scope: Full working web application with CRUD operations, file storage, and tests. Excludes deployment, authentication, and database integration.
* Assumptions:
  * Python 3.11+ environment available
  * Application is for demonstration/sample purposes
  * File-based storage using JSON
  * No authentication required
  * Will run on localhost
  * `uv` used for dependency management per workspace conventions
* Success Criteria:
  * Application starts and serves on localhost via `flask --app app run --debug`
  * Users can view a list of all users at `/users`
  * Users can add new users with all required fields via `/users/add`
  * Users can edit existing user details via `/users/<id>/edit`
  * Users can delete users via POST to `/users/<id>/delete`
  * Data persists in local JSON file storage (`instance/users.json`)
  * Test suite covers routes/views and storage layer with 80%+ coverage
  * Project structure supports future field additions (changes in exactly 3 locations: routes, add template, edit template)

## Outline

1. Selected Approach: Flask + JSON File Storage
2. Project Structure
3. User Model Design
4. Storage Layer (JSON File CRUD)
5. Route/View Design
6. Template Structure (Jinja2)
7. Styling (Minimal CSS)
8. Testing Strategy (pytest)
9. Dependency Management (uv + pyproject.toml)
10. Running Locally

## Research Executed

### Subagent Research Documents

* .copilot-tracking/research/subagents/2026-03-25/web-frameworks-research.md — Flask vs FastAPI vs Django comparison
* .copilot-tracking/research/subagents/2026-03-25/storage-and-testing-research.md — File storage approaches and pytest strategies
* .copilot-tracking/research/subagents/2026-03-25/project-structure-research.md — Complete project structure, dependencies, and design decisions
* .copilot-tracking/research/subagents/2026-03-25/documentation-research.md — README structure, architecture documentation depth, HVE Core markdown conventions

### External Research

* Flask documentation: https://flask.palletsprojects.com/en/stable/
* Flask Application Factory: https://flask.palletsprojects.com/en/stable/patterns/appfactories/
* Flask Tutorial: https://flask.palletsprojects.com/en/stable/tutorial/
* Flask Testing: https://flask.palletsprojects.com/en/stable/testing/
* pytest tmp_path: https://docs.pytest.org/en/stable/how-to/tmp_path.html
* pytest-cov: https://pypi.org/project/pytest-cov/

## Key Discoveries

### Project Structure

The application uses Flask's application factory pattern with a flat `app/` package. Files are organized as:

```
MyPythonTestApp/
├── app/
│   ├── __init__.py          # create_app() factory
│   ├── routes.py            # Blueprint with all user routes
│   ├── storage.py           # JSON file CRUD operations
│   ├── templates/
│   │   ├── base.html        # Base template with nav, CSS, flash messages
│   │   └── users/
│   │       ├── list.html    # User list table
│   │       ├── add.html     # Add user form
│   │       └── edit.html    # Edit user form
│   └── static/
│       └── style.css        # Minimal custom CSS (~70 lines)
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # pytest fixtures (app, client, sample data)
│   ├── test_routes.py       # Route/view integration tests
│   └── test_storage.py      # Storage module unit tests
├── instance/                # Auto-created at runtime, gitignored
│   └── users.json           # Default data file location
├── pyproject.toml           # Project config + dependencies (uv-managed)
└── README.md
```

### Implementation Patterns

**Application Factory** — `create_app(test_config=None)` configures `DATA_FILE` pointing to `instance/users.json`. Tests pass `test_config={"DATA_FILE": tempfile}` for isolation.

**Storage Layer** — Pure functions in `storage.py` that take `data_file` as a parameter. No class needed. Functions: `get_all_users`, `get_user`, `add_user`, `update_user`, `delete_user`. Field-agnostic dict storage — adding new fields requires zero changes to storage code.

**Routes** — Single Blueprint in `routes.py` using POST-Redirect-GET pattern. Combined GET/POST handlers for add/edit forms. Flash messages for user feedback. Delete via POST form button.

**Templates** — Jinja2 with base template inheritance (3 blocks: title, header, content). Flash messages rendered in base template.

**Adding a New Field** — Touches exactly 3 locations:
1. `routes.py` — Add `request.form["new_field"]` to dict construction in add/edit handlers
2. `templates/users/add.html` — Add form input field
3. `templates/users/edit.html` — Add form input field with pre-populated value

### User Model Fields

```python
{
    "id": "uuid-string",        # UUID4, auto-generated by storage layer
    "username": "jdoe",         # Required, unique identifier
    "first_name": "Jane",       # Required
    "last_name": "Doe",         # Required
    "email": "jane@example.com",# Required
    "location": "Seattle, WA",  # Optional, free-text
    "department": "Engineering" # Optional, demonstrates extensibility
}
```

### Route Design

| Route               | Method    | Handler          | Description            |
|----------------------|-----------|------------------|------------------------|
| `/`                  | GET       | `index()`        | Redirect to `/users`   |
| `/users`             | GET       | `list_users()`   | List all users         |
| `/users/add`         | GET, POST | `add_user()`     | Show/process add form  |
| `/users/<id>/edit`   | GET, POST | `edit_user(id)`  | Show/process edit form |
| `/users/<id>/delete` | POST      | `delete_user(id)`| Delete user, redirect  |

### Testing Strategy

* **Framework**: pytest with Flask's built-in test client
* **Fixtures**: `tempfile.mkstemp()` for isolated JSON data files; `app`, `client`, `sample_users` fixtures in `conftest.py`
* **Coverage**: pytest-cov with `--cov=app --cov-report=term-missing --cov-fail-under=80`
* **Test organization**: `test_routes.py` (CRUD endpoint integration tests), `test_storage.py` (storage layer unit tests)
* **Test categories**:
  * Route tests: list (empty/populated), add (form render, form submit, redirect), edit (form render, form submit, nonexistent user), delete (success, nonexistent)
  * Storage tests: read/write JSON, get_all, get_by_id, add, update, delete, edge cases (empty file, nonexistent user)

### Documentation Strategy

All documentation lives in `README.md` at the project root. No separate `ARCHITECTURE.md` — the app is too small to warrant splitting documentation. The README serves as both user guide and learning resource.

**YAML Frontmatter** — Required by HVE Core markdown rules. Root community files need `title` and `description`. When frontmatter includes `title`, no H1 heading is used; content starts at H2.

**README Sections** (in order):

1. YAML frontmatter (`title`, `description`, `ms.date`, `ms.topic`)
2. Overview — 2-3 sentences: what the app does, its purpose as an HVE Core demo
3. Prerequisites — Python 3.11+, `uv` package manager
4. Quick Start — Copy-pasteable commands: `uv sync`, activate venv, `flask --app app run --debug`, open browser
5. Running Tests — `pytest --cov=app --cov-report=term-missing`
6. Project Structure — File tree with one-line descriptions per file
7. How It Works — Architecture overview covering:
   * Application factory pattern (`create_app()` in `app/__init__.py`)
   * Storage layer (pure functions reading/writing JSON, no database)
   * Routes (Blueprint with POST-Redirect-GET pattern for forms)
   * Templates (Jinja2 with base template inheritance)
8. Routes — Markdown table of Method, URL, and Description
9. User Data Format — Example JSON showing all fields
10. Extending the App — The 3-location pattern for adding a new user field (routes, add template, edit template)

**Key Documentation Decisions:**

| Decision | Answer | Rationale |
|---|---|---|
| Separate ARCHITECTURE.md? | No | App too small; avoids navigation friction |
| Explain factory pattern? | Yes, 2-3 sentences | Core Flask concept for learning audience |
| Explain JSON storage choice? | Yes, 1-2 sentences | Intentional pedagogical design decision |
| Document POST-Redirect-GET? | Mention briefly | One sentence in routes or architecture section |
| Include "how to extend" section? | Yes | High value for demo/learning context |
| H1 heading in README? | No | YAML frontmatter `title` replaces H1 per MD025/MD041 |
| Shell command `$` prefix? | No | HVE Core says no `$` unless also showing output |

**Writing Style** — Use "you"/"your" for instructional content. Avoid self-referential writing ("This document explains..."). Start with content directly. Use `> [!NOTE]` and `> [!TIP]` callouts for important information.

### Dependencies

```toml
[project]
name = "my-python-test-app"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["flask>=3.1"]

[project.optional-dependencies]
dev = ["pytest>=8.0", "pytest-cov>=7.0", "ruff>=0.9"]
```

Managed via `uv` per workspace conventions:

```bash
uv init
uv add flask
uv add --dev pytest pytest-cov ruff
uv sync
```

## Technical Scenarios

### Scenario 1: Flask + Plain JSON File Storage (Selected Approach)

A Flask web application using the application factory pattern with pure-function JSON file CRUD operations, Jinja2 server-side templates, and pytest-based testing with temporary file isolation.

**Requirements:**

* Minimal dependencies (Flask only for runtime)
* No database or ORM
* Clean separation of storage from routes
* Testable without mocking
* Easy to add new user fields

**Preferred Approach:**

Flask with plain JSON file storage was selected as the best fit for this demo application. The storage layer uses pure functions that accept a `data_file` path parameter, making them inherently testable. The JSON file stores a flat array of user dicts with UUID string IDs.

```text
MyPythonTestApp/
├── app/
│   ├── __init__.py          # create_app(test_config=None)
│   ├── routes.py            # Blueprint with CRUD routes
│   ├── storage.py           # JSON file CRUD functions
│   ├── templates/           # Jinja2 templates
│   └── static/              # CSS
├── tests/
│   ├── conftest.py          # Fixtures with temp file isolation
│   ├── test_routes.py       # Route integration tests
│   └── test_storage.py      # Storage unit tests
├── pyproject.toml           # uv-managed dependencies
└── README.md
```

**Implementation Details:**

The storage layer stores users as a JSON array. Each function reads/writes the entire file. IDs are UUID4 strings generated at insertion time. The `data_file` parameter is passed from `current_app.config["DATA_FILE"]` in routes, enabling test isolation via temp files.

Flask's application factory `create_app()` accepts `test_config` to override the data file path. Tests create a temporary file via `tempfile.mkstemp()`, pass it as config, and clean up after each test.

Routes use the POST-Redirect-GET pattern for form submissions. Flash messages provide user feedback. Delete uses a POST form button since HTML forms don't support the DELETE method.

Styling uses ~70 lines of custom CSS — no Bootstrap or Tailwind — keeping the demo focused on Flask patterns.

```python
# Storage layer signature pattern
def get_all_users(data_file: str) -> list[dict]: ...
def get_user(data_file: str, user_id: str) -> dict | None: ...
def add_user(data_file: str, user_data: dict) -> dict: ...
def update_user(data_file: str, user_id: str, user_data: dict) -> dict | None: ...
def delete_user(data_file: str, user_id: str) -> bool: ...
```

```python
# Application factory pattern
def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATA_FILE=os.path.join(app.instance_path, "users.json"),
    )
    if test_config:
        app.config.from_mapping(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    from . import routes
    app.register_blueprint(routes.bp)
    return app
```

#### Considered Alternatives

**Alternative 1: TinyDB** — Lightweight document DB storing JSON. Provides automatic `doc_id` management, query DSL, and `MemoryStorage` for testing. Rejected because: adds an external dependency for minimal benefit in a simple demo; `doc_id` separation from user data adds mapping complexity; plain JSON is more transparent and educational.

**Alternative 2: FastAPI + Starlette Templates** — Modern async framework. Rejected because: templates are second-class ("Advanced" docs), form handling requires verbose `Form(...)` annotations, no built-in `flash()` or convenient `redirect()`, and most tutorials are API-focused. More boilerplate for server-rendered HTML.

**Alternative 3: Django** — Full-stack framework with ORM, admin, and migrations. Rejected because: `startproject` + `startapp` generate 12+ files before writing a view; ORM/migrations are unnecessary for file-based storage; over-engineered for a minimal demo application.

**Alternative 4: Repository Pattern with Abstract Class** — `UserRepository` ABC with `JsonUserRepository` and `InMemoryUserRepository`. Rejected because: more boilerplate upfront (abstract class + two implementations) without clear benefit for a demo that won't swap storage backends. The pure-function approach with `data_file` parameter achieves the same testability with less code.

## Potential Next Research

* Input validation strategy (required fields, email format) — basic validation in routes vs Flask-WTF forms
* Seed data CLI command to populate sample users for demo
* Whether to add a `Makefile` for common commands (`make run`, `make test`, `make lint`)
* Screenshots or visual walkthrough for the README (optional, low priority)

## Running Locally

```bash
# Setup
cd MyPythonTestApp
uv sync
source .venv/bin/activate

# Run
flask --app app run --debug
# Open http://127.0.0.1:5000/users

# Test
pytest --cov=app --cov-report=term-missing

# Lint
ruff check app/ tests/
```
