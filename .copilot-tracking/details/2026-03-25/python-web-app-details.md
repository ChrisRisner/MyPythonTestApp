<!-- markdownlint-disable-file -->
# Implementation Details: Python Web Application for HVE Core Demo

## Context Reference

Sources: .copilot-tracking/research/2026-03-25/python-web-app-research.md, .copilot-tracking/research/subagents/2026-03-25/flask-verification-research.md

## Implementation Phase 1: Project Scaffolding

<!-- parallelizable: false -->

### Step 1.1: Initialize project with uv and configure pyproject.toml

Run `uv init` in the project root to scaffold pyproject.toml, then add dependencies:

```bash
cd /Users/chrisner/code/MyPythonTestApp
uv init
uv add flask
uv add --dev pytest pytest-cov ruff
```

After running these commands, verify pyproject.toml contains `[dependency-groups]` (PEP 735) for dev dependencies, not `[project.optional-dependencies]`. The resulting pyproject.toml should look like:

```toml
[project]
name = "my-python-test-app"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["flask>=3.1"]

[dependency-groups]
dev = ["pytest>=8.0", "pytest-cov>=7.0", "ruff>=0.9"]
```

Remove any auto-generated `hello.py` or `main.py` that `uv init` may create. Remove the `[build-system]` section if generated — this is an application, not a library.

Files:
* pyproject.toml - Project configuration with Flask and dev dependencies

Discrepancy references:
* Addresses DD-01: Uses `[dependency-groups]` instead of `[project.optional-dependencies]` per subagent verification

Success criteria:
* pyproject.toml exists with correct dependencies
* `uv sync` completes without errors
* `.venv/` directory created

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 178-188) - Dependencies section
* .copilot-tracking/research/subagents/2026-03-25/flask-verification-research.md - pyproject.toml structure verification

Dependencies:
* uv package manager installed on system

### Step 1.2: Create application factory in app/__init__.py

Create `app/__init__.py` with the `create_app(test_config=None)` factory function.

```python
import os
from flask import Flask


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

Key points:
* `instance_relative_config=True` makes `app.instance_path` point to `instance/` directory
* `SECRET_KEY="dev"` enables flash messages (production would use a real secret)
* `DATA_FILE` defaults to `instance/users.json`
* `test_config` dict overrides config for test isolation
* `os.makedirs` ensures `instance/` directory exists

Files:
* app/__init__.py - Application factory with create_app()

Success criteria:
* `from app import create_app` works without import errors
* `create_app()` returns a Flask app instance
* `create_app(test_config={"DATA_FILE": "/tmp/test.json"})` overrides DATA_FILE

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 213-224) - Application factory pattern

Dependencies:
* Step 1.1 completion (Flask installed)

### Step 1.3: Create .gitignore additions for instance/ directory

Append `instance/` to the existing `.gitignore` file to exclude runtime data from version control.

Add these lines to the end of `.gitignore`:

```
# Flask instance folder (runtime data)
instance/
```

Files:
* .gitignore - Add instance/ exclusion

Success criteria:
* `instance/` directory is gitignored
* `git status` does not show instance/ contents

Dependencies:
* None

## Implementation Phase 2: Storage Layer

<!-- parallelizable: true -->

### Step 2.1: Implement storage.py with JSON file CRUD functions

Create `app/storage.py` with five pure functions. Each function takes `data_file` as its first parameter. The JSON file stores a flat array of user dicts.

```python
import json
import uuid


def _read_data(data_file):
    try:
        with open(data_file, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _write_data(data_file, users):
    with open(data_file, "w") as f:
        json.dump(users, f, indent=2)


def get_all_users(data_file):
    return _read_data(data_file)


def get_user(data_file, user_id):
    users = _read_data(data_file)
    for user in users:
        if user["id"] == user_id:
            return user
    return None


def add_user(data_file, user_data):
    users = _read_data(data_file)
    user_data["id"] = str(uuid.uuid4())
    users.append(user_data)
    _write_data(data_file, users)
    return user_data


def update_user(data_file, user_id, user_data):
    users = _read_data(data_file)
    for i, user in enumerate(users):
        if user["id"] == user_id:
            user_data["id"] = user_id
            users[i] = user_data
            _write_data(data_file, users)
            return user_data
    return None


def delete_user(data_file, user_id):
    users = _read_data(data_file)
    original_len = len(users)
    users = [u for u in users if u["id"] != user_id]
    if len(users) < original_len:
        _write_data(data_file, users)
        return True
    return False
```

Key design decisions:
* `_read_data` handles FileNotFoundError gracefully (returns empty list for first run)
* `_read_data` handles JSONDecodeError for corrupted/empty files
* UUID4 strings for IDs — no sequential integer collision risk
* Field-agnostic: adding new fields requires zero changes here
* `_write_data` uses `indent=2` for human-readable JSON

Files:
* app/storage.py - JSON file CRUD operations (5 public functions, 2 private helpers)

Success criteria:
* All five CRUD functions work with a temp JSON file
* `get_all_users` returns empty list when file doesn't exist
* `add_user` generates UUID and persists to file
* `update_user` returns None for nonexistent user
* `delete_user` returns False for nonexistent user

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 200-210) - Storage layer signatures

Dependencies:
* Step 1.1 completion (app/ directory exists)

### Step 2.2: Create storage unit tests in tests/test_storage.py

Create `tests/__init__.py` (empty) and `tests/test_storage.py` with unit tests for all storage functions. Use pytest's `tmp_path` fixture for file isolation.

Test cases to implement:

```python
# tests/test_storage.py
import json
from app.storage import get_all_users, get_user, add_user, update_user, delete_user

# get_all_users tests:
# - Returns empty list when file doesn't exist
# - Returns empty list when file contains empty array
# - Returns list of users when file has data

# get_user tests:
# - Returns user dict when user exists
# - Returns None when user doesn't exist
# - Returns None when file doesn't exist

# add_user tests:
# - Adds user with generated UUID id
# - Persists user to JSON file
# - Appends to existing users
# - Creates file if it doesn't exist

# update_user tests:
# - Updates existing user fields
# - Preserves user id
# - Returns None for nonexistent user id
# - Persists changes to file

# delete_user tests:
# - Removes user from file
# - Returns True on success
# - Returns False for nonexistent user id
# - Preserves other users in file
```

Each test creates a temp JSON file via `tmp_path / "test_users.json"` and passes it as `data_file`.

Files:
* tests/__init__.py - Empty package init
* tests/test_storage.py - Storage module unit tests (~15-18 test functions)

Discrepancy references:
* Addresses DD-02: Uses `tmp_path` instead of `tempfile.mkstemp()` per subagent correction

Success criteria:
* All storage tests pass with `pytest tests/test_storage.py`
* Tests cover all five public functions
* Tests cover edge cases (missing file, empty file, nonexistent user)
* No test pollution between test functions (each uses unique tmp_path file)

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 143-156) - Testing strategy

Dependencies:
* Step 2.1 completion (storage.py exists)

## Implementation Phase 3: Routes and Templates

<!-- parallelizable: true -->

### Step 3.1: Implement routes.py with Blueprint and all CRUD handlers

Create `app/routes.py` with a Flask Blueprint containing all user CRUD route handlers.

```python
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from . import storage

bp = Blueprint("users", __name__)


@bp.route("/")
def index():
    return redirect(url_for("users.list_users"))


@bp.route("/users")
def list_users():
    data_file = current_app.config["DATA_FILE"]
    users = storage.get_all_users(data_file)
    return render_template("users/list.html", users=users)


@bp.route("/users/add", methods=["GET", "POST"])
def add_user():
    if request.method == "POST":
        data_file = current_app.config["DATA_FILE"]
        user_data = {
            "username": request.form["username"],
            "first_name": request.form["first_name"],
            "last_name": request.form["last_name"],
            "email": request.form["email"],
            "location": request.form.get("location", ""),
            "department": request.form.get("department", ""),
        }
        storage.add_user(data_file, user_data)
        flash("User added successfully.")
        return redirect(url_for("users.list_users"))
    return render_template("users/add.html")


@bp.route("/users/<user_id>/edit", methods=["GET", "POST"])
def edit_user(user_id):
    data_file = current_app.config["DATA_FILE"]
    if request.method == "POST":
        user_data = {
            "username": request.form["username"],
            "first_name": request.form["first_name"],
            "last_name": request.form["last_name"],
            "email": request.form["email"],
            "location": request.form.get("location", ""),
            "department": request.form.get("department", ""),
        }
        result = storage.update_user(data_file, user_id, user_data)
        if result is None:
            flash("User not found.")
            return redirect(url_for("users.list_users"))
        flash("User updated successfully.")
        return redirect(url_for("users.list_users"))
    user = storage.get_user(data_file, user_id)
    if user is None:
        flash("User not found.")
        return redirect(url_for("users.list_users"))
    return render_template("users/edit.html", user=user)


@bp.route("/users/<user_id>/delete", methods=["POST"])
def delete_user(user_id):
    data_file = current_app.config["DATA_FILE"]
    result = storage.delete_user(data_file, user_id)
    if result:
        flash("User deleted successfully.")
    else:
        flash("User not found.")
    return redirect(url_for("users.list_users"))
```

Key patterns:
* `current_app.config["DATA_FILE"]` retrieves data file path — enables test isolation
* Required fields use `request.form["field"]` (raises 400 if missing)
* Optional fields use `request.form.get("field", "")` (defaults to empty string)
* POST handlers redirect after success (POST-Redirect-GET)
* Flash messages for user feedback on all operations
* 404-like handling: redirect with flash when user not found

Files:
* app/routes.py - Blueprint with 5 route handlers (index, list, add, edit, delete)

Success criteria:
* All routes register correctly on the Flask app
* GET requests render appropriate templates
* POST requests create/update/delete and redirect
* Flash messages appear for all operations
* Nonexistent user IDs handled gracefully with redirect + flash

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 108-118) - Route design table

Dependencies:
* Step 1.2 completion (app factory exists)
* Step 2.1 completion (storage module exists)

### Step 3.2: Create base.html template with layout, nav, and flash messages

Create `app/templates/base.html` as the parent template with Jinja2 block inheritance.

The template provides:
* HTML5 doctype with UTF-8 charset and viewport meta
* `<title>` block with default "User Manager"
* Link to `static/style.css`
* Navigation bar with app title and links to User List and Add User
* Flash message rendering (loops over `get_flashed_messages()`)
* `{% block header %}` for page-specific headers
* `{% block content %}` for page body

Structure:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}User Manager{% endblock %}</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <nav>
        <a href="{{ url_for('users.list_users') }}">User Manager</a>
        <ul>
            <li><a href="{{ url_for('users.list_users') }}">Users</a></li>
            <li><a href="{{ url_for('users.add_user') }}">Add User</a></li>
        </ul>
    </nav>
    {% with messages = get_flashed_messages() %}
        {% if messages %}
        <div class="flash-messages">
            {% for message in messages %}
            <div class="flash">{{ message }}</div>
            {% endfor %}
        </div>
        {% endif %}
    {% endwith %}
    <main>
        {% block header %}{% endblock %}
        {% block content %}{% endblock %}
    </main>
</body>
</html>
```

Files:
* app/templates/base.html - Base template with nav, flash messages, 3 blocks

Success criteria:
* Template renders without Jinja2 errors
* Navigation links resolve to correct URLs
* Flash messages display when present

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 86-92) - Template structure

Dependencies:
* None (template is static until rendered by routes)

### Step 3.3: Create users/list.html template

Create `app/templates/users/list.html` extending base.html.

Displays an HTML table with columns: Username, First Name, Last Name, Email, Location, Department, Actions. Each row has Edit and Delete buttons. Show a message when no users exist.

```html
{% extends "base.html" %}
{% block title %}Users{% endblock %}
{% block header %}<h1>Users</h1>{% endblock %}
{% block content %}
{% if users %}
<table>
    <thead>
        <tr>
            <th>Username</th>
            <th>First Name</th>
            <th>Last Name</th>
            <th>Email</th>
            <th>Location</th>
            <th>Department</th>
            <th>Actions</th>
        </tr>
    </thead>
    <tbody>
        {% for user in users %}
        <tr>
            <td>{{ user.username }}</td>
            <td>{{ user.first_name }}</td>
            <td>{{ user.last_name }}</td>
            <td>{{ user.email }}</td>
            <td>{{ user.location }}</td>
            <td>{{ user.department }}</td>
            <td>
                <a href="{{ url_for('users.edit_user', user_id=user.id) }}">Edit</a>
                <form method="post" action="{{ url_for('users.delete_user', user_id=user.id) }}" style="display:inline">
                    <button type="submit" onclick="return confirm('Delete this user?')">Delete</button>
                </form>
            </td>
        </tr>
        {% endfor %}
    </tbody>
</table>
{% else %}
<p>No users found. <a href="{{ url_for('users.add_user') }}">Add a user</a>.</p>
{% endif %}
{% endblock %}
```

Files:
* app/templates/users/list.html - User list table with edit/delete actions

Success criteria:
* Displays table with all user fields when users exist
* Shows "no users" message with add link when empty
* Edit links point to correct edit URLs
* Delete forms POST to correct delete URLs

Dependencies:
* Step 3.2 completion (base.html exists)

### Step 3.4: Create users/add.html template

Create `app/templates/users/add.html` extending base.html with a form for creating new users.

Form fields: username (required), first_name (required), last_name (required), email (required, type="email"), location (optional), department (optional). Submit button labeled "Add User". Cancel link back to user list.

```html
{% extends "base.html" %}
{% block title %}Add User{% endblock %}
{% block header %}<h1>Add User</h1>{% endblock %}
{% block content %}
<form method="post">
    <div class="form-group">
        <label for="username">Username</label>
        <input type="text" id="username" name="username" required>
    </div>
    <div class="form-group">
        <label for="first_name">First Name</label>
        <input type="text" id="first_name" name="first_name" required>
    </div>
    <div class="form-group">
        <label for="last_name">Last Name</label>
        <input type="text" id="last_name" name="last_name" required>
    </div>
    <div class="form-group">
        <label for="email">Email</label>
        <input type="email" id="email" name="email" required>
    </div>
    <div class="form-group">
        <label for="location">Location</label>
        <input type="text" id="location" name="location">
    </div>
    <div class="form-group">
        <label for="department">Department</label>
        <input type="text" id="department" name="department">
    </div>
    <button type="submit">Add User</button>
    <a href="{{ url_for('users.list_users') }}">Cancel</a>
</form>
{% endblock %}
```

Files:
* app/templates/users/add.html - Add user form with all fields

Success criteria:
* Form renders with all 6 fields
* Required fields enforce HTML5 validation
* Form POSTs to the add_user route
* Cancel link returns to user list

Dependencies:
* Step 3.2 completion (base.html exists)

### Step 3.5: Create users/edit.html template

Create `app/templates/users/edit.html` extending base.html with a pre-populated edit form.

Same fields as add.html but pre-populated with `user` dict values via `value="{{ user.field }}"`. Submit button labeled "Save Changes".

```html
{% extends "base.html" %}
{% block title %}Edit User{% endblock %}
{% block header %}<h1>Edit User</h1>{% endblock %}
{% block content %}
<form method="post">
    <div class="form-group">
        <label for="username">Username</label>
        <input type="text" id="username" name="username" value="{{ user.username }}" required>
    </div>
    <div class="form-group">
        <label for="first_name">First Name</label>
        <input type="text" id="first_name" name="first_name" value="{{ user.first_name }}" required>
    </div>
    <div class="form-group">
        <label for="last_name">Last Name</label>
        <input type="text" id="last_name" name="last_name" value="{{ user.last_name }}" required>
    </div>
    <div class="form-group">
        <label for="email">Email</label>
        <input type="email" id="email" name="email" value="{{ user.email }}" required>
    </div>
    <div class="form-group">
        <label for="location">Location</label>
        <input type="text" id="location" name="location" value="{{ user.location }}">
    </div>
    <div class="form-group">
        <label for="department">Department</label>
        <input type="text" id="department" name="department" value="{{ user.department }}">
    </div>
    <button type="submit">Save Changes</button>
    <a href="{{ url_for('users.list_users') }}">Cancel</a>
</form>
{% endblock %}
```

Files:
* app/templates/users/edit.html - Edit user form with pre-populated values

Success criteria:
* Form renders with existing user values filled in
* Changes POST to the edit_user route
* Cancel link returns to user list

Dependencies:
* Step 3.2 completion (base.html exists)

### Step 3.6: Create static/style.css

Create `app/static/style.css` with minimal custom CSS (~70 lines). No CSS frameworks.

Style targets:
* Body: clean font stack (system-ui, sans-serif), max-width container, centered
* Nav: flex layout, background color, links styled
* Tables: full width, borders, alternating row colors, padding
* Forms: stacked layout, label+input pairs, consistent spacing
* Buttons: styled submit buttons, distinct colors for add vs delete
* Flash messages: styled notification bar
* Responsive: basic mobile-friendly via max-width

Files:
* app/static/style.css - Minimal custom CSS (~70 lines)

Success criteria:
* Page is visually clean and readable
* Table, form, and nav elements are styled
* No external CSS dependencies

Dependencies:
* None

## Implementation Phase 4: Test Infrastructure and Route Tests

<!-- parallelizable: false -->

### Step 4.1: Create tests/__init__.py and tests/conftest.py with fixtures

Create `tests/conftest.py` with pytest fixtures for Flask test client. Use `tmp_path` for test isolation.

```python
import pytest
from app import create_app


@pytest.fixture
def app(tmp_path):
    data_file = tmp_path / "test_users.json"
    app = create_app(test_config={
        "TESTING": True,
        "DATA_FILE": str(data_file),
    })
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_users(app):
    """Pre-populate the data file with sample users for testing."""
    import json
    sample = [
        {
            "id": "test-id-1",
            "username": "jdoe",
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "location": "Seattle, WA",
            "department": "Engineering",
        },
        {
            "id": "test-id-2",
            "username": "bsmith",
            "first_name": "Bob",
            "last_name": "Smith",
            "email": "bob@example.com",
            "location": "Portland, OR",
            "department": "Design",
        },
    ]
    data_file = app.config["DATA_FILE"]
    with open(data_file, "w") as f:
        json.dump(sample, f)
    return sample
```

Discrepancy references:
* Addresses DD-02: Uses `tmp_path` fixture instead of `tempfile.mkstemp()`

Files:
* tests/__init__.py - Empty package init (may already exist from Phase 2)
* tests/conftest.py - pytest fixtures: app, client, sample_users

Success criteria:
* `client` fixture produces a working Flask test client
* `sample_users` fixture pre-populates test data
* Each test gets an isolated temporary data file

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 143-156) - Testing strategy
* .copilot-tracking/research/subagents/2026-03-25/flask-verification-research.md - tmp_path correction

Dependencies:
* Phase 1 completion (app factory exists)

### Step 4.2: Create tests/test_routes.py with CRUD endpoint tests

Create `tests/test_routes.py` with integration tests for all route handlers using Flask's test client.

Test cases:

```python
# Index route:
# - GET / redirects to /users (status 302, Location header)

# List users:
# - GET /users with no users shows "No users found"
# - GET /users with sample_users shows user data in table

# Add user:
# - GET /users/add renders form with all fields
# - POST /users/add with valid data redirects to /users
# - POST /users/add creates user in storage
# - Flash message "User added successfully" appears

# Edit user:
# - GET /users/<id>/edit renders form with pre-populated values
# - GET /users/<nonexistent>/edit redirects with flash
# - POST /users/<id>/edit updates user data
# - POST /users/<id>/edit redirects to /users
# - POST /users/<nonexistent>/edit redirects with flash

# Delete user:
# - POST /users/<id>/delete removes user and redirects
# - POST /users/<nonexistent>/delete redirects with flash
# - Flash message "User deleted successfully" appears
```

Each test uses `client` fixture (and `sample_users` where applicable). Tests verify status codes, response content (via `response.data`), redirect locations, and flash messages.

Files:
* tests/test_routes.py - Route integration tests (~15-18 test functions)

Success criteria:
* All route tests pass
* Tests cover GET and POST for every route
* Tests verify redirects, flash messages, and template rendering
* Tests cover error cases (nonexistent user IDs)

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 143-156) - Testing strategy

Dependencies:
* Step 4.1 completion (conftest.py with fixtures)
* Phase 2 and Phase 3 completion (storage and routes exist)

## Implementation Phase 5: Documentation

<!-- parallelizable: true -->

### Step 5.1: Create README.md with YAML frontmatter and full documentation

Create `README.md` at the project root following HVE Core markdown conventions.

Structure:

```yaml
---
title: MyPythonTestApp
description: A Flask web application demonstrating user CRUD operations with JSON file storage, built for HVE Core workflow demonstrations
ms.date: 2026-03-25
ms.topic: overview
---
```

No H1 heading (frontmatter `title` serves as document title per MD025/MD041).

Sections (all H2):

1. **Overview** — 2-3 sentences: Flask CRUD app, JSON storage, HVE Core demo purpose
2. **Prerequisites** — Python 3.11+, uv package manager
3. **Quick Start** — `uv sync`, `uv run flask --app app run --debug`, open browser URL
4. **Running Tests** — `uv run pytest --cov=app --cov-report=term-missing`
5. **Project Structure** — File tree with one-line descriptions
6. **How It Works** — Application factory, storage layer, routes, templates (brief subsections)
7. **Routes** — Markdown table: Method, URL, Description
8. **User Data Format** — Example JSON showing all fields
9. **Extending the App** — 3-location pattern for adding new user fields

Writing style: "you"/"your" for instructions, no self-referential writing, no `$` prefix on shell commands. Use `> [!TIP]` for helpful callouts.

Files:
* README.md - Project documentation with YAML frontmatter

Success criteria:
* YAML frontmatter contains `title` and `description`
* No H1 heading in document body
* All shell commands are copy-pasteable (no `$` prefix)
* File tree matches actual project structure
* Extending section clearly describes the 3-location pattern

Context references:
* .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 120-175) - Documentation strategy

Dependencies:
* None (can be written in parallel, updated during validation if needed)

## Implementation Phase 6: Validation

<!-- parallelizable: false -->

### Step 6.1: Install dependencies and run full project validation

Execute all validation commands for the project:

```bash
# Install dependencies
uv sync

# Verify app starts (quick check, then Ctrl+C)
uv run flask --app app run

# Run tests with coverage
uv run pytest --cov=app --cov-report=term-missing

# Run linter
uv run ruff check app/ tests/
```

### Step 6.2: Fix minor validation issues

Iterate on lint errors, test failures, and coverage gaps. Apply fixes directly when corrections are straightforward and isolated:
* Fix ruff lint warnings (import ordering, unused imports, style)
* Fix test assertions that fail due to implementation details
* Add missing test cases if coverage is below 80%

### Step 6.3: Report blocking issues

When validation failures require changes beyond minor fixes:
* Document the issues and affected files
* Provide the user with next steps
* Recommend additional research and planning rather than inline fixes

## Dependencies

* Python 3.11+
* uv package manager
* Flask >= 3.1
* pytest >= 8.0
* pytest-cov >= 7.0
* ruff >= 0.9

## Success Criteria

* Application starts and serves on localhost
* All CRUD operations work (list, add, edit, delete)
* Data persists in JSON file
* pytest achieves 80%+ coverage
* ruff check passes clean
* README documents the project fully
