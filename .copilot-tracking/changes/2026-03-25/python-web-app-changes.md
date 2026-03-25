<!-- markdownlint-disable-file -->
# Release Changes: Python Web Application for HVE Core Demo

**Related Plan**: python-web-app-plan.instructions.md
**Implementation Date**: 2026-03-25

## Summary

Build a Flask web application with user CRUD operations, JSON file-based storage, Jinja2 templates, and comprehensive pytest coverage.

## Changes

### Added

* pyproject.toml - Project configuration with Flask runtime and pytest/pytest-cov/ruff dev dependencies via [dependency-groups]
* uv.lock - Lock file for reproducible dependency resolution
* .python-version - Python version pinning (3.13)
* app/__init__.py - Application factory with create_app(test_config=None)
* app/routes.py - Blueprint stub (placeholder for Phase 3)
* app/storage.py - JSON file CRUD operations (5 public functions, 2 private helpers)
* tests/__init__.py - Empty package init for test discovery
* tests/test_storage.py - 18 unit tests covering all storage functions and edge cases
* app/templates/base.html - Base template with nav, flash messages, and 3 content blocks
* app/templates/users/list.html - User list table with edit/delete actions and empty state
* app/templates/users/add.html - Add user form with required/optional fields
* app/templates/users/edit.html - Edit user form with pre-populated values
* app/static/style.css - Minimal responsive CSS (~120 lines)
* tests/conftest.py - pytest fixtures (app, client, sample_users) with tmp_path isolation
* tests/test_routes.py - 18 route integration tests covering all CRUD endpoints

### Modified

* app/routes.py - Replaced stub with full Blueprint containing 5 CRUD route handlers
* README.md - Replaced uv init boilerplate with full documentation (YAML frontmatter, 9 sections)

### Removed

## Additional or Deviating Changes

* tests/test_routes.py had unused `json` import flagged by ruff (F401) — removed during validation
  * Ruff lint now passes clean
* .python-version created by `uv init` with Python 3.13 (plan referenced 3.11+)
  * No impact — 3.13 satisfies >=3.11 requirement

## Release Summary

Total files affected: 14 files created/modified

Files created:
* pyproject.toml — Project config with Flask + dev dependencies via [dependency-groups]
* uv.lock — Reproducible dependency lock file
* .python-version — Python 3.13 version pin
* app/__init__.py — Flask application factory with create_app(test_config)
* app/routes.py — Blueprint with 5 CRUD route handlers (index, list, add, edit, delete)
* app/storage.py — JSON file CRUD operations (5 public + 2 private functions)
* app/templates/base.html — Base template with nav, flash messages, content blocks
* app/templates/users/list.html — User list table with edit/delete actions
* app/templates/users/add.html — Add user form with required/optional fields
* app/templates/users/edit.html — Edit user form with pre-populated values
* app/static/style.css — Minimal responsive CSS
* tests/__init__.py — Package init for test discovery
* tests/conftest.py — pytest fixtures (app, client, sample_users) with tmp_path isolation
* tests/test_storage.py — 18 storage unit tests
* tests/test_routes.py — 18 route integration tests

Files modified:
* README.md — Replaced uv init boilerplate with full documentation (YAML frontmatter, 9 sections)

Validation results:
* uv sync: 17 packages resolved, 15 audited — PASS
* Flask routes: 6 endpoints registered — PASS
* pytest: 36/36 tests passed, 100% coverage — PASS
* ruff check: 0 errors — PASS
