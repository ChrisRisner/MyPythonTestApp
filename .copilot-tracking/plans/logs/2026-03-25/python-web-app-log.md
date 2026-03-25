<!-- markdownlint-disable-file -->
# Planning Log: Python Web Application for HVE Core Demo

## Discrepancy Log

Gaps and differences identified between research findings and the implementation plan.

### Unaddressed Research Items

* DR-01: Input validation strategy (required fields, email format)
  * Source: .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 238-241) - Potential Next Research
  * Reason: Excluded from scope — basic HTML5 validation (required, type="email") is sufficient for a demo app. Flask-WTF forms add unnecessary complexity.
  * Impact: low

* DR-02: Seed data CLI command to populate sample users
  * Source: .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 238-241) - Potential Next Research
  * Reason: Excluded from scope — users can add data through the UI. Seed data would be useful but is a nice-to-have.
  * Impact: low

* DR-03: Makefile for common commands
  * Source: .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 238-241) - Potential Next Research
  * Reason: Excluded from scope — README Quick Start section provides all needed commands. Makefile adds negligible value for a demo.
  * Impact: low

* DR-04: Screenshots or visual walkthrough for README
  * Source: .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 238-241) - Potential Next Research
  * Reason: Excluded from scope — low priority, app is simple enough to understand from text description.
  * Impact: low

### Plan Deviations from Research

* DD-01: Dependency management uses [dependency-groups] instead of [project.optional-dependencies]
  * Research recommends: `[project.optional-dependencies]` with `dev` key
  * Plan implements: `[dependency-groups]` with `dev` key (PEP 735)
  * Rationale: Subagent verification confirmed `[dependency-groups]` is the modern uv standard. `uv add --dev` generates this format by default.

* DD-02: Test fixtures use tmp_path instead of tempfile.mkstemp()
  * Research recommends: `tempfile.mkstemp()` for isolated JSON data files
  * Plan implements: pytest's `tmp_path` fixture
  * Rationale: Subagent verification identified `tmp_path` as the modern pytest standard. Avoids file descriptor leak risk from `mkstemp()`, provides automatic cleanup, and produces cleaner fixture code.

## Implementation Paths Considered

### Selected: Flask + Plain JSON File Storage with Pure Functions

* Approach: Flask application factory, pure-function storage layer with `data_file` parameter, Jinja2 templates, pytest with `tmp_path` isolation
* Rationale: Minimal dependencies, transparent storage, inherently testable without mocking, field-agnostic storage requires zero changes when adding new fields. Best fit for a demo/learning application.
* Evidence: .copilot-tracking/research/2026-03-25/python-web-app-research.md (Lines 192-234) - Detailed scenario analysis

### IP-01: TinyDB Document Storage

* Approach: Replace plain JSON with TinyDB for automatic ID management and query DSL
* Trade-offs: Slightly cleaner queries but adds external dependency; `doc_id` separation from user data adds mapping complexity; less transparent for learning
* Rejection rationale: Plain JSON is more educational and transparent; TinyDB adds dependency with minimal benefit for this demo's complexity level

### IP-02: Repository Pattern with Abstract Class

* Approach: UserRepository ABC with JsonUserRepository and InMemoryUserRepository implementations
* Trade-offs: More formal separation of concerns, easier to swap backends. But adds boilerplate (abstract class + two implementations) for a demo that won't swap backends.
* Rejection rationale: Pure-function approach with `data_file` parameter achieves same testability with less code. Over-engineering for demo scope.

### IP-03: FastAPI + Starlette Templates

* Approach: Modern async framework with server-side templates
* Trade-offs: Better API/docs support, async-ready. But templates are second-class, form handling is verbose, no built-in flash/redirect convenience.
* Rejection rationale: More boilerplate for server-rendered HTML; Flask is purpose-built for this use case.

### IP-04: Django Full-Stack Framework

* Approach: Full-stack framework with ORM, admin, and migrations
* Trade-offs: Rich ecosystem, built-in admin interface, mature template engine. But `startproject` + `startapp` generate 12+ files before writing a view; ORM/migrations unnecessary for file-based storage.
* Rejection rationale: Over-engineered for a minimal demo application; file-based storage conflicts with Django's ORM-centric design.

## Suggested Follow-On Work

Items identified during planning that fall outside current scope.

* WI-01: Input validation with Flask-WTF — Add server-side form validation for required fields and email format (low priority)
  * Source: Research potential next research section
  * Dependency: Application implementation complete

* WI-02: Seed data CLI command — Flask CLI command to populate sample users for demo purposes (low priority)
  * Source: Research potential next research section
  * Dependency: Storage layer complete

* WI-03: HVE Core demo: Add new user field — Use this app to demonstrate the HVE Core research/plan/implement workflow by adding a new field (e.g., "phone_number") (medium priority)
  * Source: User requirement — app structure should support future HVE Core demonstrations
  * Dependency: Full application implementation and validation complete

* WI-04: Ruff configuration in pyproject.toml — Add ruff configuration section for line length, target version, and rule selection (low priority)
  * Source: Subagent research recommendation
  * Dependency: None
