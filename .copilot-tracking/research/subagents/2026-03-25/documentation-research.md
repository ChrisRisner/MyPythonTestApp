---
title: Documentation Research for Flask Demo App
description: Best practices for documenting a small Flask CRUD demo application with JSON file storage, managed via uv and pyproject.toml
ms.date: 2026-03-25
---

## Research Topics

1. README.md structure for a sample/demo Flask app
2. How to document "how the site works" (architecture depth)
3. Flask-specific documentation conventions
4. HVE Core markdown requirements (YAML frontmatter)

## Topic 1: README.md Structure for a Sample/Demo Flask App

### Sources Consulted

* makeareadme.com: General README best practices
* Best-README-Template (16k stars on GitHub): Structured template with TOC
* Flask official tutorial example (pallets/flask/examples/tutorial/README.rst)
* Flask official documentation (tutorial sections: layout, factory, views, templates)

### Recommended Sections (in order)

1. YAML frontmatter (`title`, `description` per HVE Core requirements)
2. Project overview: 2-3 sentences stating what the app does and its purpose (HVE Core demo)
3. Prerequisites: Python version, uv package manager
4. Quick Start: `uv sync`, activate venv, `flask --app app run --debug` (copy-pasteable commands)
5. Running Tests: `pytest --cov=app` with expected output hint
6. Project Structure: file tree with brief descriptions
7. How It Works: architecture overview (factory pattern, storage layer, routes, templates)
8. Routes: table of HTTP method, URL, description
9. User Data Format: JSON schema/example
10. Extending the App: how to add a new field (the 3-location pattern)
11. Purpose / HVE Core Demo Context: why this app exists

### Key Findings from Sources

The Flask official tutorial example README (pallets/flask/examples/tutorial/README.rst) uses a minimal structure: Install, Run, Test. Three sections with copy-pasteable commands. No architecture explanation. This is appropriate for code that lives alongside extensive tutorial documentation on flask.palletsprojects.com.

The makeareadme.com recommendations: Name, Description, Badges, Visuals, Installation, Usage, Support, Roadmap, Contributing, License. The site emphasizes "too long is better than too short" and notes that if a README feels too long, consider splitting into separate documentation files rather than removing information.

Best-README-Template: About The Project, Built With, Getting Started (Prerequisites, Installation), Usage, Roadmap, Contributing, License, Contact, Acknowledgments. This template targets open source projects and is more elaborate than needed for a demo app.

### Recommendation for This App

The app is a demo/sample, not a library or open source project. The README serves as both user guide and learning resource. The structure should be more detailed than Flask's minimal tutorial README but simpler than Best-README-Template. Skip Contributing, License, Contact, and Badges sections. Include architecture documentation inline since the app exists to teach.

## Topic 2: Documenting "How the Site Works"

### Question: What level of architectural documentation is appropriate?

For a demo app used to demonstrate workflows, architecture documentation is a teaching tool, not a maintenance reference. The audience learns by reading the README alongside the code.

### Should it explain the application factory pattern?

Yes. The Flask official tutorial dedicates an entire page to explaining the application factory pattern (flask.palletsprojects.com/en/stable/tutorial/factory/). Flask's own documentation states: "Instead of creating a Flask instance globally, you will create it inside a function. This function is known as the application factory." For a demo app, a 2-3 sentence explanation with a pointer to where `create_app()` lives is sufficient. Do not reproduce the Flask tutorial explanation.

### Should it explain the storage layer design and why plain JSON was chosen?

Yes, briefly. Since this is a demo app, the storage choice is intentional and pedagogical. A short explanation (JSON file storage chosen for zero-dependency simplicity; no database setup required) helps readers understand the design decision. Mention where the storage module lives and that it handles read/write with file locking or atomic writes if applicable.

### Should it document the POST-Redirect-GET pattern?

Mention it in passing within the routes section or architecture section. One sentence is enough: "Form submissions use the POST-Redirect-GET pattern to prevent duplicate submissions on browser refresh." This is a Flask convention from the official tutorial (the blog example uses this pattern). Do not over-explain.

### Should it explain how to add a new field (the 3-location pattern)?

Yes, this is high-value documentation for a demo app. A short "Extending the App" section that lists the three locations to modify (model/storage, form template, display template) is practical and actionable. This type of "how to extend" documentation is uncommon in READMEs but appropriate for a learning-focused demo.

### Should there be a separate ARCHITECTURE.md or keep everything in README?

Keep everything in README for this project size. The makeareadme.com guidance says to consider separate documentation only when the README becomes genuinely unwieldy. For a small CRUD app, the architecture overview should be 15-25 lines in the README. A separate ARCHITECTURE.md creates navigation friction for a project this small. If the README exceeds approximately 300 lines, reconsider.

## Topic 3: Flask-Specific Documentation Conventions

### Flask Tutorial Structure

Flask's own tutorial documentation follows this progression:

1. Project Layout (directory structure)
2. Application Setup (factory pattern)
3. Define and Access the Database (storage layer)
4. Blueprints and Views (routes)
5. Templates
6. Static Files
7. Make the Project Installable
8. Test Coverage
9. Deploy to Production

This progression matches how Flask developers think about apps. Mirror this order loosely in the README's architecture section.

### Flask Example READMEs

Flask's own example READMEs (tutorial, javascript, celery) use a consistent minimal pattern:

* 1-2 line description
* Install section with shell commands
* Run section with shell commands
* Test section with shell commands

No architecture explanation, no route tables, no data format documentation. This is because the examples exist alongside comprehensive docs on flask.palletsprojects.com.

For a standalone demo app, more documentation is needed since there is no external tutorial site to link to.

### Flask Command Convention

Flask documents running apps as: `flask --app <module> run --debug`

The `--debug` flag enables the interactive debugger and auto-reload. The `--app` flag is required when the module is not named `app.py` or `wsgi.py`. If the project uses `app.py` as the entry point, the simpler `flask run --debug` may work, but document the explicit form for clarity.

### Testing Convention

Flask's tutorial uses pytest with coverage. The documented pattern is:

```text
pip install '.[test]'
pytest
coverage run -m pytest
coverage report
```

For uv-managed projects, adapt to `uv sync` (which installs dev dependencies) and `pytest --cov=app`.

## Topic 4: HVE Core Markdown Requirements

### YAML Frontmatter

Per the HVE Core markdown instructions, all markdown files require YAML frontmatter. Root community files (README.md) require `title` and `description` fields.

When frontmatter includes a `title` field, do NOT use an H1 heading. Start content with H2 or below. The frontmatter title satisfies MD025 and MD041.

### Frontmatter Example for README.md

```yaml
---
title: MyPythonTestApp
description: A Flask user CRUD demo application for HVE Core workflow demonstrations
ms.date: 2026-03-25
ms.topic: overview
---
```

### Additional Markdown Rules

* Use ATX-style headings (`##`, `###`)
* Surround headings, lists, code blocks with blank lines
* Use `*` for unordered lists consistently
* Fenced code blocks require language specifiers
* Do not prefix shell commands with `$` unless also showing output
* Fragment bullet points: no trailing period. Complete sentences: trailing period.
* No em dashes. Use commas, colons, or periods instead.
* No bolded-prefix list items.
* No hedging phrases ("It's worth noting...", "simply", "just").

### Writing Style

* Use "you" / "your" for instructional content (tutorials, setup guides)
* Avoid self-referential writing ("This document explains...")
* Start with content directly
* Use callouts (`> [!NOTE]`, `> [!TIP]`) for important information

## Key Decisions Summary

| Decision | Recommendation | Rationale |
|---|---|---|
| Separate ARCHITECTURE.md? | No, keep in README | App is too small; avoids navigation friction |
| Explain factory pattern? | Yes, 2-3 sentences | Core Flask concept; audience is learning |
| Explain JSON storage choice? | Yes, 1-2 sentences | Intentional design decision worth documenting |
| Document POST-Redirect-GET? | Mention briefly | Standard Flask pattern; one sentence is enough |
| Include "how to extend" section? | Yes | High value for demo/learning context |
| Route table format? | Markdown table | Clear, scannable; matches common Flask README patterns |
| H1 heading in README? | No | YAML frontmatter `title` field replaces H1 per HVE Core rules |
| Shell command prefix ($)? | No | HVE Core markdown rules say no `$` unless showing output |

## Recommended README Structure

```text
---
title: MyPythonTestApp
description: ...
---

## Overview                    (2-3 sentences: what, why)

## Prerequisites               (Python version, uv)

## Quick Start                 (uv sync, activate, flask run)

## Running Tests               (pytest --cov=app)

## Project Structure           (file tree with descriptions)

## How It Works                (factory, storage, routes, templates)

## Routes                      (table: Method, URL, Description)

## User Data Format            (JSON example)

## Extending the App           (3-location pattern for new fields)

## Purpose                     (HVE Core demo context)
```

## Follow-on Questions

* Does the app currently have a README.md? (The workspace appears empty besides .copilot-tracking and .git.)
* What is the actual project structure? Knowing the file tree is needed to write the Project Structure section accurately.
* Does the app use Blueprints or define routes directly on the app object?
* What fields does the User model include beyond the basics?

## References

* Flask Tutorial: https://flask.palletsprojects.com/en/stable/tutorial/
* Flask Tutorial Layout: https://flask.palletsprojects.com/en/stable/tutorial/layout/
* Flask Application Factory: https://flask.palletsprojects.com/en/stable/tutorial/factory/
* Flask Official README: https://github.com/pallets/flask/blob/main/README.md
* Flask Tutorial Example README: https://github.com/pallets/flask/blob/main/examples/tutorial/README.rst
* Make a README: https://www.makeareadme.com/
* Best-README-Template: https://github.com/othneildrew/Best-README-Template
* HVE Core Markdown Instructions (local): .vscode-insiders/extensions/ise-hve-essentials.hve-core-all-3.3.10/.github/instructions/hve-core/markdown.instructions.md
* HVE Core Writing Style Instructions (local): .vscode-insiders/extensions/ise-hve-essentials.hve-core-all-3.3.10/.github/instructions/hve-core/writing-style.instructions.md
