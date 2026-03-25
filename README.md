---
title: MyPythonTestApp
description: A Flask web application demonstrating user CRUD operations with JSON file storage, built for HVE Core workflow demonstrations
ms.date: 2026-03-25
ms.topic: overview
---

## Overview

MyPythonTestApp is a Flask web application that performs create, read, update, and delete (CRUD)
operations on user records stored in a local JSON file. The app uses no database engine, relying
instead on flat-file storage to keep setup minimal and the codebase approachable. It serves as a
reference project for demonstrating HVE Core agent workflows including planning, research,
implementation, and validation phases.

## Prerequisites

* Python 3.11 or later
* [uv](https://docs.astral.sh/uv/) package manager

## Quick Start

1. Install dependencies:

   ```shell
   uv sync
   ```

2. Start the development server:

   ```shell
   uv run flask --app app run --debug
   ```

3. Open your browser to `http://127.0.0.1:5000` to view the application.

> [!TIP]
> The `--debug` flag enables automatic reloading when you change source files and provides an
> interactive debugger in the browser on errors.

## Running Tests

Run the full test suite with coverage reporting:

```shell
uv run pytest --cov=app --cov-report=term-missing
```

This executes all tests in the `tests/` directory and prints a line-by-line coverage summary
showing which lines in the `app/` package are not exercised by tests.

## Project Structure

```text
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
│       └── style.css        # Minimal custom CSS
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # pytest fixtures (app, client, sample data)
│   ├── test_routes.py       # Route integration tests
│   └── test_storage.py      # Storage unit tests
├── instance/                # Auto-created at runtime, gitignored
│   └── users.json           # Default data file location
├── pyproject.toml           # Project config and dependencies (uv-managed)
└── README.md
```

## How It Works

### Application Factory

The `create_app()` function in `app/__init__.py` constructs and configures the Flask application.
It sets a default `SECRET_KEY`, points `DATA_FILE` at the instance directory, ensures the instance
folder exists, and registers the routes blueprint. Passing a `test_config` dictionary overrides
default settings, which the test suite uses to supply an isolated data file.

### Storage Layer

All data persistence lives in `app/storage.py` as a set of pure functions that read and write a
JSON file. Each function accepts the data file path as its first argument, making the storage layer
stateless and easy to test in isolation. New user records receive a UUID on creation.

### Routes

The `app/routes.py` module defines a Flask Blueprint containing all user-facing endpoints. Form
submissions follow the Post-Redirect-Get pattern: a successful POST writes data through the
storage layer, sets a flash message, and redirects to the user list.

### Templates

Templates use Jinja2 inheritance. A shared `base.html` provides the HTML skeleton, navigation bar,
flash message rendering, and CSS link. Individual page templates extend this base and fill in
content blocks.

## Routes

| Method | URL                    | Description                    |
|--------|------------------------|--------------------------------|
| GET    | `/`                    | Redirect to `/users`           |
| GET    | `/users`               | List all users                 |
| GET    | `/users/add`           | Display the add user form      |
| POST   | `/users/add`           | Create a new user              |
| GET    | `/users/<id>/edit`     | Display the edit user form     |
| POST   | `/users/<id>/edit`     | Update an existing user        |
| POST   | `/users/<id>/delete`   | Delete a user                  |

## User Data Format

Each user record is stored as a JSON object with the following fields:

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "username": "jdoe",
  "first_name": "Jane",
  "last_name": "Doe",
  "email": "jane@example.com",
  "location": "Seattle, WA",
  "department": "Engineering"
}
```

The `id` field is a UUID assigned automatically when a user is created. The `location` and
`department` fields are optional and default to empty strings when omitted.

## Extending the App

Adding a new field to user records requires changes in three locations:

1. **Routes** (`app/routes.py`): Add the new field to the `user_data` dictionary in both
   `add_user()` and `edit_user()`, pulling the value from `request.form`.

2. **Add template** (`app/templates/users/add.html`): Add a form input for the new field inside
   the form element.

3. **Edit template** (`app/templates/users/edit.html`): Add a matching form input, setting the
   `value` attribute to `{{ user.<field_name> }}` so existing data populates the form.

> [!TIP]
> The list template (`users/list.html`) and storage layer require no modification. The list
> template already renders all fields present in each user dictionary, and the storage layer
> persists whatever keys the route handler provides.
