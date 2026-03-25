# Research: File-Based Storage & Testing Strategy for Flask CRUD App

**Date**: 2026-03-25
**Status**: Complete

## Research Topics

### Topic 1: File-Based Storage for User Data

- JSON file storage patterns
- TinyDB as a lightweight document DB
- Plain JSON with repository pattern abstraction
- User fields: id, username, first_name, last_name, email, location, and extensible

### Topic 2: Testing Strategy for Flask Application

- pytest with Flask test client
- Test fixtures for file-based storage
- Test organization and structure
- Coverage targets
- pytest-cov and recommended plugins

---

## Topic 1: File-Based Storage for User Data

### User Data Model

```python
# Common user fields across all approaches
user = {
    "id": "unique-string-or-int",
    "username": "jdoe",
    "first_name": "John",
    "last_name": "Doe",
    "email": "jdoe@example.com",
    "location": "Seattle, WA"
}
```

---

### Approach 1: Plain JSON File Storage

Single JSON file containing all user records. Read entire file into memory, modify, write back.

#### Data Format

```json
{
  "users": [
    {
      "id": 1,
      "username": "jdoe",
      "first_name": "John",
      "last_name": "Doe",
      "email": "jdoe@example.com",
      "location": "Seattle, WA"
    }
  ],
  "next_id": 2
}
```

#### Storage Layer Code Example

```python
import json
import os
from pathlib import Path

DATA_FILE = Path("data/users.json")


def _read_db():
    """Read the entire JSON database from disk."""
    if not DATA_FILE.exists():
        return {"users": [], "next_id": 1}
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def _write_db(data):
    """Write the entire JSON database to disk."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_all_users():
    return _read_db()["users"]


def get_user_by_id(user_id):
    for user in _read_db()["users"]:
        if user["id"] == user_id:
            return user
    return None


def create_user(user_data):
    db = _read_db()
    user_data["id"] = db["next_id"]
    db["next_id"] += 1
    db["users"].append(user_data)
    _write_db(db)
    return user_data


def update_user(user_id, user_data):
    db = _read_db()
    for i, user in enumerate(db["users"]):
        if user["id"] == user_id:
            user_data["id"] = user_id
            db["users"][i] = user_data
            _write_db(db)
            return user_data
    return None


def delete_user(user_id):
    db = _read_db()
    db["users"] = [u for u in db["users"] if u["id"] != user_id]
    _write_db(db)
```

#### Pros

- Zero dependencies beyond Python stdlib
- Human-readable data file (easy to inspect and debug)
- Trivially simple to implement
- Adding new fields is just adding keys to the dict (no schema migration needed)

#### Cons

- Reads/writes the entire file on every operation (inefficient for large datasets)
- No built-in concurrency protection (simultaneous writes can corrupt data)
- No query capabilities beyond manual iteration
- Manual ID management needed
- No data validation at the storage layer

---

### Approach 2: TinyDB

TinyDB is a lightweight document-oriented database that stores data in JSON files. It provides query capabilities, automatic ID management, and a clean API. Install: `pip install tinydb`

#### Data Format

TinyDB manages the JSON file structure internally. Each document gets an auto-incremented `doc_id`. The JSON file looks like:

```json
{"_default": {"1": {"username": "jdoe", "first_name": "John", ...}, "2": {...}}}
```

#### Storage Layer Code Example

```python
from tinydb import TinyDB, Query

db = TinyDB("data/users.json", indent=2)
User = Query()


def get_all_users():
    users = db.all()
    # TinyDB documents have a doc_id attribute
    return [{"id": doc.doc_id, **doc} for doc in users]


def get_user_by_id(user_id):
    doc = db.get(doc_id=user_id)
    if doc:
        return {"id": doc.doc_id, **doc}
    return None


def create_user(user_data):
    doc_id = db.insert(user_data)
    return {"id": doc_id, **user_data}


def update_user(user_id, user_data):
    db.update(user_data, doc_ids=[user_id])
    return get_user_by_id(user_id)


def delete_user(user_id):
    db.remove(doc_ids=[user_id])


# TinyDB also supports queries
def find_users_by_location(location):
    return db.search(User.location == location)


def find_user_by_username(username):
    return db.get(User.username == username)
```

#### Key TinyDB Features (from official docs)

- **Querying**: `db.search(User.name == 'John')`, supports `==`, `<`, `>`, `exists()`, `matches(regex)`, `test(func)`, `any()`, `all()`
- **Logical operators**: `&` (AND), `|` (OR), `~` (NOT) for combining queries
- **Upsert**: `db.upsert(doc, query)` — update if exists, insert if not
- **Update operations**: `delete(key)`, `increment(key)`, `set(key, value)`
- **Document IDs**: Auto-assigned, accessible via `doc.doc_id`; also `db.get(doc_id=N)`, `db.remove(doc_ids=[...])`
- **Tables**: Multiple tables in one file via `db.table('name')`
- **In-memory storage**: `TinyDB(storage=MemoryStorage)` for testing
- **CachingMiddleware**: Reduces disk I/O by batching writes
- **Query caching**: Built-in, configurable via `cache_size`

#### Pros

- Built-in query language (no need to iterate manually)
- Automatic document ID management
- Multiple tables in a single file
- `MemoryStorage` for testing (no temp files needed)
- CachingMiddleware for better performance
- Still human-readable JSON file
- Adding fields requires no migration (schemaless)
- MyPy type checking plugin available
- Active project, latest stable version 4.8.2

#### Cons

- External dependency (`pip install tinydb`)
- Not suitable for high-concurrency scenarios (same caveat as plain JSON)
- Opening multiple TinyDB instances on the same file can cause issues with query caching
- `doc_id` is separate from user data (requires mapping)
- Still reads/writes entire JSON file (but CachingMiddleware helps)

---

### Approach 3: Plain JSON with Repository Pattern

An abstraction layer (repository) separates the storage mechanism from the business logic. The repository defines an interface; the JSON implementation is one concrete backend.

#### Storage Layer Code Example

```python
import json
import uuid
from abc import ABC, abstractmethod
from pathlib import Path


class UserRepository(ABC):
    """Abstract interface for user storage."""

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def get_by_id(self, user_id):
        pass

    @abstractmethod
    def create(self, user_data):
        pass

    @abstractmethod
    def update(self, user_id, user_data):
        pass

    @abstractmethod
    def delete(self, user_id):
        pass


class JsonUserRepository(UserRepository):
    """JSON file-backed implementation of UserRepository."""

    def __init__(self, file_path="data/users.json"):
        self.file_path = Path(file_path)

    def _read(self):
        if not self.file_path.exists():
            return {"users": [], "next_id": 1}
        with open(self.file_path, "r") as f:
            return json.load(f)

    def _write(self, data):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, "w") as f:
            json.dump(data, f, indent=2)

    def get_all(self):
        return self._read()["users"]

    def get_by_id(self, user_id):
        for user in self._read()["users"]:
            if user["id"] == user_id:
                return user
        return None

    def create(self, user_data):
        db = self._read()
        user_data["id"] = db["next_id"]
        db["next_id"] += 1
        db["users"].append(user_data)
        self._write(db)
        return user_data

    def update(self, user_id, user_data):
        db = self._read()
        for i, user in enumerate(db["users"]):
            if user["id"] == user_id:
                user_data["id"] = user_id
                db["users"][i] = user_data
                self._write(db)
                return user_data
        return None

    def delete(self, user_id):
        db = self._read()
        db["users"] = [u for u in db["users"] if u["id"] != user_id]
        self._write(db)


class InMemoryUserRepository(UserRepository):
    """In-memory implementation for testing."""

    def __init__(self):
        self.users = []
        self.next_id = 1

    def get_all(self):
        return list(self.users)

    def get_by_id(self, user_id):
        for user in self.users:
            if user["id"] == user_id:
                return user
        return None

    def create(self, user_data):
        user_data["id"] = self.next_id
        self.next_id += 1
        self.users.append(user_data)
        return user_data

    def update(self, user_id, user_data):
        for i, user in enumerate(self.users):
            if user["id"] == user_id:
                user_data["id"] = user_id
                self.users[i] = user_data
                return user_data
        return None

    def delete(self, user_id):
        self.users = [u for u in self.users if u["id"] != user_id]
```

#### Flask Integration with Repository Pattern

```python
from flask import Flask

def create_app(repo=None):
    app = Flask(__name__)
    app.config["USER_REPO"] = repo or JsonUserRepository()
    # register routes that use app.config["USER_REPO"]
    return app
```

#### Pros

- Clean separation of concerns
- Trivially swappable backends (JSON, in-memory, future database)
- `InMemoryUserRepository` for fast, isolated testing without temp files
- Follows SOLID principles (dependency inversion)
- Adding fields requires no code changes in the storage layer (just pass new dict keys)

#### Cons

- More boilerplate code upfront (abstract class + two implementations)
- Overkill for a simple demo app that won't change storage backends
- Same underlying read/write-entire-file limitation as Approach 1

---

### Approach Comparison Summary

| Criteria | Plain JSON | TinyDB | Repository Pattern |
|---|---|---|---|
| Dependencies | None | tinydb | None |
| Setup complexity | Low | Low | Medium |
| Query capabilities | Manual iteration | Built-in query DSL | Manual (per impl) |
| ID management | Manual | Automatic (doc_id) | Manual (per impl) |
| Testing ease | Need tmp files | MemoryStorage built-in | InMemoryRepo built-in |
| Adding new fields | Just add keys | Just add keys | Just add keys |
| Concurrency safety | None | None | None |
| Code readability | High | High | High (structured) |
| Best for demo app | Yes | Yes (recommended) | If extensibility matters |

### Recommended Approach

**TinyDB** is the recommended approach for this demo app because:

1. Zero schema management — just insert dicts with whatever fields you need
2. Built-in query language eliminates manual list iteration
3. Automatic ID management via `doc_id`
4. `MemoryStorage` provides a clean testing story without temp files
5. Minimal dependency (single pip package, no C extensions)
6. Human-readable JSON storage file for debugging

**If future extensibility is a priority**, combine TinyDB with the repository pattern — use TinyDB as the concrete implementation behind a `UserRepository` interface. This gives you TinyDB's query power with the option to swap to a real database later.

---

## Topic 2: Testing Strategy for Flask Application

### 1. pytest with Flask Test Client

Flask's official testing docs (source: flask.palletsprojects.com/en/stable/testing/) recommend pytest and provide a test client that simulates HTTP requests without running a live server.

#### App Fixture Setup (conftest.py)

```python
# tests/conftest.py
import pytest
from app import create_app

@pytest.fixture()
def app():
    app = create_app()
    app.config.update({"TESTING": True})
    # setup resources here
    yield app
    # teardown resources here

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def runner(app):
    return app.test_cli_runner()
```

#### Testing Routes

```python
def test_list_users(client):
    response = client.get("/users")
    assert response.status_code == 200
    assert b"Users" in response.data

def test_create_user_form(client):
    response = client.post("/users/create", data={
        "username": "jdoe",
        "first_name": "John",
        "last_name": "Doe",
        "email": "jdoe@example.com",
        "location": "Seattle"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"jdoe" in response.data

def test_create_user_redirect(client):
    response = client.post("/users/create", data={
        "username": "jdoe",
        "first_name": "John",
        "last_name": "Doe",
        "email": "jdoe@example.com",
        "location": "Seattle"
    })
    # Should redirect after creation
    assert response.status_code in (301, 302)
    assert len(response.history) == 0  # no redirect yet
```

#### Following Redirects

```python
def test_delete_user_redirects_to_list(client):
    # Create a user first
    client.post("/users/create", data={"username": "temp", ...})
    response = client.post("/users/1/delete", follow_redirects=True)
    assert len(response.history) == 1
    assert response.request.path == "/users"
```

#### Form Data vs JSON Data

- **Form submissions**: pass `data={"key": "value"}` — sets Content-Type to `multipart/form-data` or `application/x-www-form-urlencoded`
- **JSON APIs**: pass `json={"key": "value"}` — sets Content-Type to `application/json`; response available via `response.json`

---

### 2. Test Fixtures for File-Based Storage

#### Option A: pytest tmp_path fixture (recommended for JSON file storage)

pytest provides `tmp_path` (a `pathlib.Path` object) that creates a unique temporary directory for each test function. This is the preferred approach per official pytest docs.

```python
# tests/conftest.py
import pytest
from app import create_app

@pytest.fixture()
def app(tmp_path):
    """Create app with storage pointing to a temp directory."""
    db_path = tmp_path / "test_users.json"
    app = create_app(db_path=str(db_path))
    app.config.update({"TESTING": True})
    yield app
    # tmp_path is cleaned up automatically

@pytest.fixture()
def client(app):
    return app.test_client()
```

Key facts about tmp_path (source: docs.pytest.org):

- Provides a `pathlib.Path` unique per test function
- pytest retains the last 3 tmp directories for debugging
- `tmp_path_factory` (session-scoped) for shared test data
- Prefer `tmp_path` over deprecated `tmpdir`

#### Option B: TinyDB MemoryStorage (recommended for TinyDB approach)

```python
import pytest
from tinydb import TinyDB
from tinydb.storages import MemoryStorage
from app import create_app

@pytest.fixture()
def app():
    db = TinyDB(storage=MemoryStorage)
    app = create_app(db=db)
    app.config.update({"TESTING": True})
    yield app
    db.close()
```

#### Option C: InMemoryUserRepository (for repository pattern)

```python
import pytest
from app import create_app
from storage import InMemoryUserRepository

@pytest.fixture()
def app():
    repo = InMemoryUserRepository()
    app = create_app(repo=repo)
    app.config.update({"TESTING": True})
    yield app
```

#### Pre-populating Test Data

```python
@pytest.fixture()
def seeded_client(app):
    """Client with pre-existing test data."""
    repo = app.config["USER_REPO"]
    repo.create({
        "username": "alice",
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice@example.com",
        "location": "Portland"
    })
    repo.create({
        "username": "bob",
        "first_name": "Bob",
        "last_name": "Jones",
        "email": "bob@example.com",
        "location": "Denver"
    })
    return app.test_client()
```

---

### 3. Test Organization

#### Recommended File Structure

```
tests/
├── conftest.py          # Shared fixtures (app, client, seeded data)
├── test_routes.py       # HTTP route/view tests (CRUD endpoints)
├── test_storage.py      # Storage layer unit tests (repository/TinyDB)
├── test_models.py       # User model validation tests (if applicable)
└── test_templates.py    # Template rendering tests (optional)
```

#### Naming Conventions

- Test files: `test_*.py` or `*_test.py` (pytest auto-discovers both)
- Test functions: `test_<what_is_being_tested>`
- Test classes (optional grouping): `TestUserCRUD`, `TestUserStorage`
- Fixtures: descriptive names like `client`, `seeded_client`, `app`

#### Example Test Module Structure

```python
# tests/test_routes.py

class TestUserList:
    def test_empty_list(self, client):
        response = client.get("/users")
        assert response.status_code == 200

    def test_list_shows_users(self, seeded_client):
        response = seeded_client.get("/users")
        assert b"alice" in response.data
        assert b"bob" in response.data


class TestUserCreate:
    def test_create_form_renders(self, client):
        response = client.get("/users/create")
        assert response.status_code == 200

    def test_create_user_success(self, client):
        response = client.post("/users/create", data={...}, follow_redirects=True)
        assert response.status_code == 200

    def test_create_user_missing_fields(self, client):
        response = client.post("/users/create", data={"username": ""})
        assert response.status_code == 400  # or re-renders form with errors


class TestUserUpdate:
    def test_update_existing_user(self, seeded_client):
        response = seeded_client.post("/users/1/edit", data={
            "username": "alice_updated", ...
        }, follow_redirects=True)
        assert b"alice_updated" in response.data

    def test_update_nonexistent_user(self, client):
        response = client.post("/users/999/edit", data={...})
        assert response.status_code == 404


class TestUserDelete:
    def test_delete_user(self, seeded_client):
        response = seeded_client.post("/users/1/delete", follow_redirects=True)
        assert b"alice" not in response.data

    def test_delete_nonexistent_user(self, client):
        response = client.post("/users/999/delete")
        assert response.status_code == 404
```

---

### 4. Coverage Targets

#### What to Test

| Layer | Priority | Examples |
|---|---|---|
| Routes/Views | High | All CRUD endpoints, redirects, error pages (404), form validation |
| Storage layer | High | get_all, get_by_id, create, update, delete; edge cases (not found, empty store) |
| Templates | Medium | Key elements render (user list table, form fields, flash messages) |
| Error handling | Medium | 404 pages, invalid input handling |
| Model/validation | Medium | Required fields, email format, username uniqueness |

#### Recommended Coverage Thresholds

- **Demo app target**: 80-90% line coverage
- Focus on route handlers and storage layer (highest business value)
- Template testing can be lighter (check key elements render, not pixel-perfect)

---

### 5. pytest-cov: Code Coverage Reporting

**Current version**: 7.1.0 (released 2026-03-21)

#### Installation

```bash
pip install pytest-cov
```

#### Usage

```bash
# Basic coverage report
pytest --cov=app tests/

# With terminal report showing missing lines
pytest --cov=app --cov-report=term-missing tests/

# With HTML report
pytest --cov=app --cov-report=html tests/

# Fail if coverage drops below threshold
pytest --cov=app --cov-fail-under=80 tests/

# Multiple report formats
pytest --cov=app --cov-report=term-missing --cov-report=html tests/
```

#### Configuration in pyproject.toml

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=app --cov-report=term-missing"

[tool.coverage.run]
source = ["app"]

[tool.coverage.report]
fail_under = 80
show_missing = true
```

#### Features

- Automatic `.coverage` file management
- Terminal, HTML, XML, JSON, LCOV, and markdown report formats
- `--cov-fail-under=N` to enforce minimum coverage
- `--cov-branch` for branch coverage
- `--cov-context=test` for per-test coverage context
- Compatible with pytest-xdist for parallel test execution
- `no_cover` marker/fixture to exclude specific tests from coverage measurement

---

### 6. Recommended pytest Plugins

| Plugin | Purpose | Install |
|---|---|---|
| **pytest-cov** | Coverage measurement and reporting | `pip install pytest-cov` |
| **pytest-flask** | Flask-specific fixtures and helpers (optional, Flask's built-in is sufficient) | `pip install pytest-flask` |
| **pytest-xdist** | Parallel test execution (useful as test suite grows) | `pip install pytest-xdist` |

For a demo app, `pytest` + `pytest-cov` is sufficient. Flask's built-in test client and pytest's `tmp_path` cover all testing needs without additional plugins.

---

### Complete Example: Test for CRUD Operations with TinyDB + MemoryStorage

```python
# tests/conftest.py
import pytest
from tinydb import TinyDB
from tinydb.storages import MemoryStorage
from app import create_app


@pytest.fixture()
def app():
    db = TinyDB(storage=MemoryStorage)
    app = create_app(db=db)
    app.config.update({"TESTING": True})
    yield app
    db.close()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def seeded_app(app):
    db = app.config["DB"]
    db.insert({
        "username": "alice",
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice@example.com",
        "location": "Portland"
    })
    return app


@pytest.fixture()
def seeded_client(seeded_app):
    return seeded_app.test_client()
```

```python
# tests/test_storage.py
"""Unit tests for the storage layer directly."""
from tinydb import TinyDB
from tinydb.storages import MemoryStorage


def test_insert_and_retrieve():
    db = TinyDB(storage=MemoryStorage)
    doc_id = db.insert({"username": "jdoe", "email": "jdoe@example.com"})
    doc = db.get(doc_id=doc_id)
    assert doc["username"] == "jdoe"
    assert doc["email"] == "jdoe@example.com"
    db.close()


def test_update_document():
    db = TinyDB(storage=MemoryStorage)
    doc_id = db.insert({"username": "jdoe", "location": "Seattle"})
    db.update({"location": "Portland"}, doc_ids=[doc_id])
    doc = db.get(doc_id=doc_id)
    assert doc["location"] == "Portland"
    db.close()


def test_delete_document():
    db = TinyDB(storage=MemoryStorage)
    doc_id = db.insert({"username": "jdoe"})
    db.remove(doc_ids=[doc_id])
    assert db.get(doc_id=doc_id) is None
    db.close()


def test_get_all():
    db = TinyDB(storage=MemoryStorage)
    db.insert({"username": "alice"})
    db.insert({"username": "bob"})
    assert len(db.all()) == 2
    db.close()
```

```python
# tests/test_routes.py
"""Integration tests for Flask CRUD routes."""


def test_index_redirects_to_users(client):
    response = client.get("/")
    assert response.status_code in (301, 302)


def test_list_users_empty(client):
    response = client.get("/users")
    assert response.status_code == 200


def test_create_user(client):
    response = client.post("/users/create", data={
        "username": "jdoe",
        "first_name": "John",
        "last_name": "Doe",
        "email": "jdoe@example.com",
        "location": "Seattle"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"jdoe" in response.data


def test_view_user(seeded_client):
    response = seeded_client.get("/users/1")
    assert response.status_code == 200
    assert b"alice" in response.data


def test_view_nonexistent_user(client):
    response = client.get("/users/999")
    assert response.status_code == 404


def test_edit_user(seeded_client):
    response = seeded_client.post("/users/1/edit", data={
        "username": "alice_updated",
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice@example.com",
        "location": "Portland"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"alice_updated" in response.data


def test_delete_user(seeded_client):
    response = seeded_client.post("/users/1/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"alice" not in response.data
```

---

## References

- TinyDB Getting Started: https://tinydb.readthedocs.io/en/latest/getting-started.html
- TinyDB Advanced Usage: https://tinydb.readthedocs.io/en/latest/usage.html
- Flask Testing: https://flask.palletsprojects.com/en/stable/testing/
- pytest tmp_path: https://docs.pytest.org/en/stable/how-to/tmp_path.html
- pytest-cov (v7.1.0): https://pypi.org/project/pytest-cov/

---

## Clarifying Questions

None. Both topics are fully answered through documentation research.

## Recommended Next Research (Not Completed)

- [ ] Flask-WTF for form validation (WTForms integration with Flask for CSRF protection and field validation)
- [ ] Flask application factory pattern details (for structuring `create_app()`)
- [ ] Jinja2 template testing specifics (if template-level assertions are desired)
- [ ] Flask flash messages pattern for user feedback after CRUD operations
