<!-- markdownlint-disable-file -->
# Task Research: GitHub Issue for Adding Preferred Spoken Language to User

Research the MyPythonTestApp codebase and define the content for a GitHub issue that proposes adding a "Preferred Spoken Language" field to the user record. The issue should include motivation, acceptance criteria, implementation scope, and a verification checklist.

## Task Implementation Requests

* Draft a comprehensive GitHub issue for the ChrisRisner/MyPythonTestApp repository
* Define success criteria, feature rationale, implementation scope, and a verification checklist
* Identify every file and layer affected by the new field

## Scope and Success Criteria

* Scope: The issue covers adding a single optional field (`preferred_language`) across the full stack (storage, routes, templates, tests, documentation). No database migration is needed because storage is flat JSON. No server-side validation beyond treating the field as optional text.
* Assumptions:
  * The field is optional (users may leave it blank)
  * The field stores a human-readable language name (e.g., "English", "Spanish", "French") rather than a locale code
  * No server-side behavioral changes (e.g., i18n/l10n) are driven by this field in the initial implementation
  * The field follows the same pattern as existing optional fields (`location`, `department`)
* Success Criteria:
  * The issue clearly explains *why* the field is being added
  * The issue defines *what* the feature includes and excludes
  * The issue contains an actionable verification checklist
  * All affected files are enumerated with specific guidance

## Outline

1. Issue title
2. Feature summary / motivation
3. Detailed description (what the field is, how it behaves)
4. Acceptance criteria (definition of done)
5. Implementation scope (files affected, changes per layer)
6. Verification checklist
7. Out of scope / future enhancements

## Research Executed

### File Analysis

* `app/storage.py` (lines 1-56)
  * Pure-function storage layer; stateless; accepts `data_file` path as first arg
  * `add_user()` merges incoming `user_data` dict with a generated UUID `id` — any keys in the dict are persisted automatically
  * `update_user()` replaces the entire user record (not a patch), so the new field must be included in the form POST data
  * No schema validation; any key-value pairs are accepted
  * **No changes required** in storage.py for adding a new optional field

* `app/routes.py` (lines 1-75)
  * `add_user()` (line 23-36): builds `user_data` dict from `request.form`; optional fields use `.get()` with `""` default
  * `edit_user()` (line 39-63): same pattern; builds `user_data` dict from `request.form`
  * **Change required**: add `"preferred_language": request.form.get("preferred_language", "")` to both `user_data` dicts

* `app/templates/users/add.html` (lines 1-34)
  * Form with `div.form-group` blocks per field; optional fields (`location`, `department`) have no `required` attribute
  * **Change required**: add a new `div.form-group` with label and text input for `preferred_language`

* `app/templates/users/edit.html` (lines 1-34)
  * Same structure as add.html; uses `value="{{ user.<field> }}"` for pre-population
  * **Change required**: add matching `div.form-group` with `value="{{ user.preferred_language }}"`

* `app/templates/users/list.html` (lines 1-40)
  * Table with explicit `<th>` headers and `<td>` cells per field
  * **Change required**: add `<th>Preferred Language</th>` in thead and `<td>{{ user.preferred_language }}</td>` in tbody

* `app/templates/base.html` (lines 1-31)
  * Shared layout; no field-specific content
  * **No changes required**

* `app/static/style.css` (lines 1-50+)
  * Generic styles; no field-specific selectors
  * **No changes required** (table already auto-adjusts to new columns)

* `app/__init__.py` (lines 1-22)
  * App factory; registers blueprint; no field-specific logic
  * **No changes required**

* `tests/conftest.py` (lines 1-48)
  * `sample_users` fixture: hardcoded list of two user dicts with all current fields
  * **Change required**: add `"preferred_language"` key to both sample user dicts

* `tests/test_routes.py` (lines 1-165)
  * Integration tests for all CRUD routes
  * Tests that POST form data include all fields; optional fields are sometimes omitted
  * **Change required**: add `preferred_language` to POST data in add/edit tests; optionally add a test verifying the field appears in the list view

* `tests/test_storage.py` (lines 1-154)
  * Unit tests for storage functions; use minimal user dicts (`{"name": "Alice"}`)
  * **No changes strictly required** (storage is schema-agnostic), but adding `preferred_language` to at least one test improves coverage confidence

* `instance/users.json`
  * Live data file with two user records
  * Existing records will display empty/missing `preferred_language` until edited — the list template should handle missing keys gracefully

* `pyproject.toml` (lines 1-15)
  * Project metadata and dependencies
  * **No changes required**

* `README.md`
  * Documents project structure, user data format, routes, and extension guide
  * **Change required**: update "User Data Format" JSON example and "Extending the App" section

### Project Conventions

* Optional fields use `request.form.get("field_name", "")` (default empty string)
* All form inputs live in `div.form-group` with a `<label>` and `<input>`
* Optional form inputs omit the `required` attribute
* Test naming: `test_given_<precondition>_when_<action>_then_<expected>`
* Post-Redirect-Get pattern for all form submissions
* Flash messages confirm success/failure

## Key Discoveries

### Implementation Pattern for New Optional Fields

The README itself documents the three-location pattern for adding new fields (routes, add template, edit template). The list template also needs a column header and cell. The pattern is uniform and well-established: `location` and `department` serve as exact models.

### Backward Compatibility

Existing user records in `users.json` will not have a `preferred_language` key. The Jinja2 template will render an empty cell for missing keys (no error), and the storage layer persists whatever keys exist. Editing an existing user will add the field going forward. No migration is needed.

### Template Handles Missing Keys

Jinja2's `{{ user.preferred_language }}` will raise `UndefinedError` by default if the key is missing from the dict. The template should use `{{ user.get('preferred_language', '') }}` or Jinja2's `default` filter: `{{ user.preferred_language | default('') }}` to handle existing records that lack the field.

## Technical Scenarios

### Scenario: Adding Preferred Spoken Language as an Optional Text Field

A new optional `preferred_language` field is added to user records following the same pattern as `location` and `department`. The field stores a human-readable language name as free text.

**Requirements:**

* Field is optional (empty string default)
* Visible on add form, edit form, and user list table
* Persisted in JSON storage alongside all other fields
* Backward compatible with existing records missing the key
* Covered by automated tests
* Documented in README

**Preferred Approach:**

* Follow the established pattern exactly: add the field to routes, both form templates, and the list template
* Use `| default('')` Jinja2 filter in templates for backward compatibility with existing records

```text
Modified files:
├── app/
│   ├── routes.py              # Add preferred_language to user_data dicts
│   └── templates/users/
│       ├── add.html           # Add form input
│       ├── edit.html          # Add form input with pre-population
│       └── list.html          # Add table column header and cell
├── tests/
│   ├── conftest.py            # Add field to sample_users fixture
│   └── test_routes.py         # Include field in POST data, verify display
└── README.md                  # Update data format example and extension guide
```

**Implementation Details:**

Seven files require modification. The storage layer (`storage.py`) and app factory (`__init__.py`) need no changes because they are schema-agnostic.

#### Considered Alternatives

* **Dropdown/select with ISO 639-1 codes**: More structured but adds complexity (maintaining a language list, mapping codes to names). Better suited for a future enhancement when the field drives i18n behavior.
* **Autocomplete input with language database**: Over-engineered for the current scope. The app uses no JavaScript and adding a client-side library deviates from the project's minimal approach.

## Proposed GitHub Issue Content

### Title

Add Preferred Spoken Language field to User records

### Labels

`enhancement`, `good first issue`

### Body

#### Summary

Add a "Preferred Spoken Language" optional field to user records so organizations can track each user's preferred language for communication. This lays groundwork for future localization, accessibility, and communication-preference features while enriching the user profile with practical workforce data.

#### Motivation

* Organizations with multilingual teams need to know each person's preferred language for meetings, documentation, and support interactions
* The field enables future features such as language-based filtering, locale-aware email templates, and accessibility improvements
* Adds realistic depth to the user profile, making the demo application more representative of real-world HR/directory tools

#### Feature Description

Add a new optional text field called **Preferred Language** to the user model. The field:

* Stores a human-readable language name (e.g., "English", "Spanish", "Mandarin")
* Defaults to an empty string when not provided
* Appears on the Add User form, Edit User form, and Users list table
* Follows the same implementation pattern as the existing `location` and `department` optional fields
* Is backward compatible: existing user records without the field display an empty value with no errors

#### Acceptance Criteria

- [ ] Users can enter a preferred language when creating a new user
- [ ] Users can view the preferred language in the user list table
- [ ] Users can edit the preferred language on an existing user
- [ ] The field is optional — omitting it does not cause errors
- [ ] Existing user records without the field render correctly (no template errors)
- [ ] The JSON data format includes `preferred_language` for new and edited records
- [ ] Automated tests cover the new field in add, edit, and list flows
- [ ] README documentation reflects the updated data format

#### Implementation Scope

Seven files require changes:

| File | Change |
|---|---|
| `app/routes.py` | Add `"preferred_language": request.form.get("preferred_language", "")` to `user_data` dict in both `add_user()` and `edit_user()` |
| `app/templates/users/add.html` | Add `div.form-group` with label and text input for `preferred_language` (no `required` attribute) |
| `app/templates/users/edit.html` | Add matching `div.form-group` with `value="{{ user.preferred_language \| default('') }}"` |
| `app/templates/users/list.html` | Add `<th>Preferred Language</th>` column header and `<td>{{ user.preferred_language \| default('') }}</td>` cell |
| `tests/conftest.py` | Add `"preferred_language"` key to both sample user dicts in the `sample_users` fixture |
| `tests/test_routes.py` | Include `preferred_language` in POST data for add/edit tests; add assertion verifying the field appears in the list |
| `README.md` | Update the "User Data Format" JSON example and "Extending the App" section |

No changes needed in `app/storage.py`, `app/__init__.py`, `app/static/style.css`, or `app/templates/base.html`.

#### Verification Checklist

- [ ] Feature tested locally: new user can be created with a preferred language value
- [ ] Feature tested locally: existing user can be edited to add/change preferred language
- [ ] Feature tested locally: preferred language column appears in the user list table
- [ ] Feature tested locally: omitting the field still works (field is optional)
- [ ] Feature tested locally: existing records without the field display without errors
- [ ] Automated tests updated: `conftest.py` sample data includes `preferred_language`
- [ ] Automated tests updated: add/edit POST tests include `preferred_language` in form data
- [ ] Automated tests updated: all tests pass (`uv run pytest --cov=app --cov-report=term-missing`)
- [ ] UI/UX updates made: add form has Preferred Language input
- [ ] UI/UX updates made: edit form has Preferred Language input with pre-populated value
- [ ] UI/UX updates made: list table has Preferred Language column
- [ ] UI/UX updates made: form input placement is consistent with other optional fields
- [ ] Documentation updated: README "User Data Format" JSON example includes `preferred_language`
- [ ] Documentation updated: README field description or extension notes updated if applicable
- [ ] Code follows existing patterns: `request.form.get()` with empty string default
- [ ] Code follows existing patterns: Jinja2 `| default('')` filter for backward compatibility
- [ ] No regressions: all existing tests continue to pass

#### Out of Scope (Future Enhancements)

* Dropdown/select input with a curated language list
* ISO 639-1 language codes instead of free text
* Server-side locale switching based on preferred language
* Language-based filtering or search on the user list
* Client-side autocomplete for language names
