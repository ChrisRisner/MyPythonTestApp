<!-- markdownlint-disable-file -->
# Flask Verification Research

Verification of Flask application factory conventions and pyproject.toml configuration for a uv-managed Python project.

## Research Topics

1. Correct pyproject.toml structure for a uv-managed Flask project
2. Flask application factory CLI invocation (`flask --app app run --debug`)
3. Correct pytest fixture approach for test isolation (`tempfile.mkstemp()` vs `tmp_path`)
4. Workspace file inventory beyond `.gitignore` and `.copilot-tracking/`
5. Workspace-level copilot-instructions.md or project conventions

## Findings

### Q1: pyproject.toml Structure for uv-Managed Flask Project

**Does `uv init` create a pyproject.toml automatically?**

Yes. `uv init` creates a `pyproject.toml` with basic metadata. For a non-packaged application (the default), it produces:

```toml
[project]
name = "example-app"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.11"
dependencies = []
```

No `[build-system]` is included for application projects (only for `--package` or `--lib`). It also creates `main.py`, `README.md`, and `.python-version`.

**How to specify dev dependencies?**

uv now uses the standardized `[dependency-groups]` table (PEP 735), not `[project.optional-dependencies]`. The `--dev` flag adds to a `dev` group:

```bash
uv add --dev pytest pytest-cov ruff
```

Produces:

```toml
[dependency-groups]
dev = [
  "pytest>=8.0",
  "pytest-cov>=7.0",
  "ruff>=0.9"
]
```

**Important correction**: The existing research document at `.copilot-tracking/research/2026-03-25/python-web-app-research.md` uses `[project.optional-dependencies] dev = [...]` which is the *older* approach. While still valid in `uv`, the modern convention is `[dependency-groups]`. The `--dev` flag targets `dependency-groups.dev` by default unless a legacy `tool.uv.dev-dependencies` field already exists.

**Recommended pyproject.toml for this project:**

```toml
[project]
name = "my-python-test-app"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.11"
dependencies = ["flask>=3.1"]

[dependency-groups]
dev = ["pytest>=8.0", "pytest-cov>=7.0", "ruff>=0.9"]
```

No `[build-system]` needed — this is a non-packaged application.

**Source**: https://docs.astral.sh/uv/concepts/projects/init/, https://docs.astral.sh/uv/concepts/projects/dependencies/

### Q2: Flask Application Factory CLI Invocation

**Does `flask --app app run --debug` work when the factory is in `app/__init__.py`?**

Yes, confirmed. Flask CLI auto-discovery works as follows:

1. `--app app` imports the `app` package (i.e., `app/__init__.py`).
2. Flask looks for an application instance named `app` or `application`, then any instance.
3. If no instance is found, it looks for a factory function named `create_app` or `make_app`.
4. If the factory is found, Flask calls it automatically.

So `flask --app app run --debug` will:
- Import the `app` package
- Find `create_app()` in `app/__init__.py`
- Call it with no arguments
- Start the development server with debug mode enabled

**If `--app` is not set at all**, Flask tries to import "app" or "wsgi" automatically. Since the package is named `app`, even `flask run --debug` would work without `--app`. However, explicitly using `--app app` is clearer and recommended for documentation.

**Debug mode flag position**: Both of these are equivalent:
```bash
flask --app app run --debug
flask --app app --debug run
```

**Source**: https://flask.palletsprojects.com/en/stable/cli/, https://flask.palletsprojects.com/en/stable/patterns/appfactories/

### Q3: Test Isolation — `tempfile.mkstemp()` vs `tmp_path`

**Which approach should be used for test isolation with Flask's test client?**

**Recommendation: Use pytest's `tmp_path` fixture, not `tempfile.mkstemp()`.**

Reasons:

1. **`tmp_path` is the modern pytest standard** — pytest docs explicitly state `tmp_path` (returning `pathlib.Path`) is preferred over `tmpdir` (legacy `py.path.local`). Using `tempfile.mkstemp()` bypasses pytest's temp directory management entirely.

2. **Automatic per-test isolation** — `tmp_path` provides a unique temporary directory per test function. No manual cleanup needed — pytest handles retention.

3. **No file descriptor leak risk** — `tempfile.mkstemp()` returns `(fd, path)` and the file descriptor must be closed manually with `os.close(fd)`, which is easy to forget and can leak file descriptors. `tmp_path` avoids this entirely.

4. **Cleaner fixture code** — With `tmp_path`:

```python
@pytest.fixture()
def app(tmp_path):
    data_file = tmp_path / "users.json"
    app = create_app({"DATA_FILE": str(data_file)})
    app.config.update({"TESTING": True})
    yield app
```

Compared to the `tempfile.mkstemp()` approach which requires:

```python
@pytest.fixture()
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".json")
    app = create_app({"DATA_FILE": db_path})
    app.config.update({"TESTING": True})
    yield app
    os.close(db_fd)
    os.unlink(db_path)
```

5. **Flask's own testing docs** show fixtures using `yield app` with setup/teardown, which aligns with `tmp_path`'s design.

**Correction to existing research**: The plan document references `tempfile.mkstemp()` for test fixtures. This works but `tmp_path` is simpler, safer, and more idiomatic.

**Source**: https://docs.pytest.org/en/stable/how-to/tmp_path.html, https://flask.palletsprojects.com/en/stable/testing/

### Q4: Workspace File Inventory

**Result**: The workspace at `/Users/chrisner/code/MyPythonTestApp` contains only:

- `.gitignore` — Standard Python/macOS/VS Code ignore file (generated via gitignore.io)
- `.git/` — Git repository (initialized)
- `.copilot-tracking/` — Contains only `research/` directory with the planning research

**No application code, no pyproject.toml, no tests, no templates exist yet.** This is a greenfield workspace ready for project initialization.

### Q5: Copilot Instructions and Project Conventions

**No workspace-level copilot-instructions.md exists.** No `.github/copilot-instructions.md` file found. No `.github/` directory at all.

The HVE Core extension provides instructions via its installed extension path at `/Users/chrisner/.vscode-insiders/extensions/ise-hve-essentials.hve-core-all-3.3.10/`. Relevant conventions from those instructions include:

- **uv for dependency management** — Referenced in `uv-projects.instructions.md`
- **Markdown frontmatter required** — Per `markdown.instructions.md`
- **Writing style conventions** — Per `writing-style.instructions.md`
- **Python coding standards** — Per `python-script.instructions.md`
- **Python testing standards** — Per `python-tests.instructions.md`

No project-specific overrides exist in the workspace.

## Follow-On Discoveries

- **`uv init` creates `main.py`** (not `hello.py` as of uv v0.6.0+). Since Flask uses `app/` package, the generated `main.py` should be removed or replaced.
- **`dependency-groups` vs `optional-dependencies`**: The existing planning research uses `[project.optional-dependencies]` for dev deps. This is technically valid but `[dependency-groups]` is now the standard approach with `uv add --dev`. Either works; `dependency-groups` is preferred for new projects.
- **No build system needed**: For a non-packaged Flask application, omitting `[build-system]` is correct. uv will not attempt to build/install the project itself, only its dependencies.

## References

| Source | URL |
|---|---|
| Flask Application Factories | https://flask.palletsprojects.com/en/stable/patterns/appfactories/ |
| Flask CLI / Application Discovery | https://flask.palletsprojects.com/en/stable/cli/ |
| Flask Testing | https://flask.palletsprojects.com/en/stable/testing/ |
| pytest tmp_path | https://docs.pytest.org/en/stable/how-to/tmp_path.html |
| uv Creating Projects | https://docs.astral.sh/uv/concepts/projects/init/ |
| uv Managing Dependencies | https://docs.astral.sh/uv/concepts/projects/dependencies/ |
| uv Project Configuration | https://docs.astral.sh/uv/concepts/projects/config/ |
