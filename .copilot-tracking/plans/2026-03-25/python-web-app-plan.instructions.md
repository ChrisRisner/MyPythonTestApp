---
applyTo: '.copilot-tracking/changes/2026-03-25/python-web-app-changes.md'
---
<!-- markdownlint-disable-file -->
# Implementation Plan: Python Web Application for HVE Core Demo

## Overview

Build a Flask web application with user CRUD operations (list, add, edit, delete), JSON file-based storage, Jinja2 templates, and comprehensive pytest coverage to serve as an HVE Core workflow demonstration.

## Objectives

### User Requirements

* Build a Python web application with user list, add, edit functionality — Source: user request
* User model with fields: username, first name, last name, location, email, and other basic user fields — Source: user request
* Local file-based data storage (no database) — Source: user request
* Comprehensive test coverage for all application capabilities — Source: user request
* Application must run locally — Source: user request
* Structure should support future HVE Core demonstrations (adding new fields) — Source: user request

### Derived Objectives

* Use Flask application factory pattern for testability and clean configuration — Derived from: research finding that factory pattern enables test isolation via config override
* Use `uv` for dependency management with `[dependency-groups]` (PEP 735) — Derived from: HVE Core workspace conventions + subagent verification that `[dependency-groups]` is the modern standard
* Use POST-Redirect-GET pattern for form submissions — Derived from: web best practice to prevent duplicate form submissions
* Use `tmp_path` pytest fixture for test isolation — Derived from: subagent research correcting original `tempfile.mkstemp()` approach
* Include README.md with YAML frontmatter per HVE Core markdown conventions — Derived from: documentation research and HVE Core instruction files
* Achieve 80%+ test coverage — Derived from: research success criteria for comprehensive test coverage

## Context Summary

### Project Files

* .copilot-tracking/research/2026-03-25/python-web-app-research.md - Primary research document with full architecture, patterns, and design decisions
* .copilot-tracking/research/subagents/2026-03-25/flask-verification-research.md - Verification of Flask conventions, uv/pyproject.toml structure, and pytest best practices

### References

* Flask application factory pattern: https://flask.palletsprojects.com/en/stable/patterns/appfactories/
* Flask testing: https://flask.palletsprojects.com/en/stable/testing/
* pytest tmp_path: https://docs.pytest.org/en/stable/how-to/tmp_path.html

### Standards References

* HVE Core markdown instructions - YAML frontmatter, heading structure, writing style
* HVE Core Python script instructions - Python coding standards
* HVE Core Python test instructions - pytest conventions
* HVE Core uv-projects instructions - uv dependency management

## Implementation Checklist

### [x] Implementation Phase 1: Project Scaffolding

<!-- parallelizable: false -->

* [x] Step 1.1: Initialize project with uv and configure pyproject.toml
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 12-54)
* [x] Step 1.2: Create application factory in app/__init__.py
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 56-102)
* [x] Step 1.3: Create .gitignore additions for instance/ directory
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 104-126)

### [x] Implementation Phase 2: Storage Layer

<!-- parallelizable: true -->

* [x] Step 2.1: Implement storage.py with JSON file CRUD functions
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 129-213)
* [x] Step 2.2: Create storage unit tests in tests/test_storage.py
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 215-277)

### [x] Implementation Phase 3: Routes and Templates

<!-- parallelizable: true -->

* [x] Step 3.1: Implement routes.py with Blueprint and all CRUD handlers
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 280-380)
* [x] Step 3.2: Create base.html template with layout, nav, and flash messages
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 382-443)
* [x] Step 3.3: Create users/list.html template
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 445-504)
* [x] Step 3.4: Create users/add.html template
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 506-558)
* [x] Step 3.5: Create users/edit.html template
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 560-611)
* [x] Step 3.6: Create static/style.css
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 613-638)

### [x] Implementation Phase 4: Test Infrastructure and Route Tests

<!-- parallelizable: false -->

* [x] Step 4.1: Create tests/__init__.py and tests/conftest.py with fixtures
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 641-712)
* [x] Step 4.2: Create tests/test_routes.py with CRUD endpoint tests
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 714-767)

### [x] Implementation Phase 5: Documentation

<!-- parallelizable: true -->

* [x] Step 5.1: Create README.md with YAML frontmatter and full documentation
  * Details: .copilot-tracking/details/2026-03-25/python-web-app-details.md (Lines 769-818)

### [x] Implementation Phase 6: Validation

<!-- parallelizable: false -->

* [x] Step 6.1: Install dependencies and run full project validation
  * Run `uv sync` to install all dependencies
  * Run `uv run flask --app app run` to verify app starts
  * Run `uv run pytest --cov=app --cov-report=term-missing` to validate tests and coverage
  * Run `uv run ruff check app/ tests/` for linting
* [x] Step 6.2: Fix minor validation issues
  * Iterate on lint errors, test failures, and coverage gaps
  * Apply fixes directly when corrections are straightforward
* [x] Step 6.3: Report blocking issues
  * Document issues requiring additional research
  * Provide user with next steps and recommended planning

## Planning Log

See .copilot-tracking/plans/logs/2026-03-25/python-web-app-log.md for discrepancy tracking, implementation paths considered, and suggested follow-on work.

## Dependencies

* Python 3.11+
* uv package manager
* Flask >= 3.1 (runtime)
* pytest >= 8.0 (dev)
* pytest-cov >= 7.0 (dev)
* ruff >= 0.9 (dev)

## Success Criteria

* Application starts via `uv run flask --app app run --debug` and serves on localhost — Traces to: user requirement (run locally)
* `/users` displays a list of all users — Traces to: user requirement (user list)
* `/users/add` form creates new users with all fields — Traces to: user requirement (add functionality)
* `/users/<id>/edit` form updates existing user details — Traces to: user requirement (edit functionality)
* `/users/<id>/delete` removes users — Traces to: research design (delete via POST)
* Data persists in `instance/users.json` — Traces to: user requirement (file-based storage)
* `pytest --cov=app` achieves 80%+ coverage — Traces to: user requirement (comprehensive test coverage)
* `ruff check` passes with no errors — Traces to: derived objective (code quality)
* Adding a new user field requires changes in exactly 3 files: routes.py, add.html, edit.html — Traces to: user requirement (support future HVE Core demos)
