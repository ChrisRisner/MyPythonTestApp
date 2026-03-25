# Web Framework Research: Flask vs FastAPI vs Django

## Research Topics

- Compare Flask, FastAPI, and Django for a simple CRUD web application
- Server-side rendered HTML templates (not REST API)
- User list, add, edit functionality
- Simplicity, minimal boilerplate, demo suitability
- Template support, testing, community adoption

## Status: Complete

---

## 1. Flask

### Description

Flask is a lightweight WSGI micro-framework (current stable: 3.1.x). It provides routing, request handling, and Jinja2 templating out of the box while leaving database, forms, and other concerns to extensions or manual implementation. For a CRUD user app, you define routes as decorated functions, render Jinja2 templates, and handle form data via `request.form`.

### Pros (for this use case)

- **Minimal boilerplate**: A working app can be ~30 lines of Python plus a few templates.
- **Native Jinja2**: Jinja2 is a first-class dependency; `render_template()` is built-in with auto-escaping enabled.
- **Full control**: No ORM, admin, or migrations forced on you — use SQLite directly or add SQLAlchemy if needed.
- **Excellent testing**: Built-in test client via `app.test_client()`, works seamlessly with pytest.
- **Huge ecosystem**: Largest community of the three for traditional server-rendered web apps. Extensive docs, tutorials, and Stack Overflow answers.
- **Simple mental model**: Request in, response out. No async complexity to reason about.
- **Message flashing**: Built-in `flash()` for user-facing feedback (e.g., "User added successfully").

### Cons (for this use case)

- **No built-in ORM**: You must bring your own database layer (raw SQL, SQLAlchemy, etc.).
- **No built-in form validation**: No CSRF protection by default; requires Flask-WTF or manual handling.
- **No auto admin**: No admin panel like Django.
- **Manual migrations**: Need Alembic or similar if using SQLAlchemy.

### Minimal project structure

```
my_app/
├── app.py              # Application factory + routes
├── templates/
│   ├── base.html       # Base layout template
│   ├── users.html      # User list page
│   ├── add_user.html   # Add user form
│   └── edit_user.html  # Edit user form
├── static/
│   └── style.css
└── requirements.txt    # flask
```

### Route organization

```python
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

@app.route("/")
def user_list():
    users = get_all_users()
    return render_template("users.html", users=users)

@app.route("/add", methods=["GET", "POST"])
def add_user():
    if request.method == "POST":
        create_user(request.form["name"], request.form["email"])
        return redirect(url_for("user_list"))
    return render_template("add_user.html")

@app.route("/edit/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    user = get_user(user_id)
    if request.method == "POST":
        update_user(user_id, request.form["name"], request.form["email"])
        return redirect(url_for("user_list"))
    return render_template("edit_user.html", user=user)
```

---

## 2. FastAPI

### Description

FastAPI is a modern ASGI framework (current: 0.135.x, ~96.6k GitHub stars) optimized for building APIs with automatic OpenAPI docs. It supports Jinja2 templates via Starlette's `Jinja2Templates` utility, but templates are an "advanced" feature — not the primary design goal. For a CRUD user app, you define path operations, manually pass a `Request` object to templates, and handle form data with `python-multipart`.

### Pros (for this use case)

- **Modern Python**: Type hints, Pydantic models, async/await support.
- **Jinja2 support**: Uses Starlette's Jinja2Templates — same Jinja2 engine as Flask.
- **Built-in testing**: Uses HTTPX-based TestClient, works with pytest.
- **Performance**: Fastest of the three (ASGI + Uvicorn), though irrelevant for a small demo.
- **Auto API docs**: If you also expose JSON endpoints, you get Swagger UI for free.

### Cons (for this use case)

- **Templates are second-class**: Templates are in the "Advanced User Guide," not the quickstart. The developer experience for server-rendered HTML is noticeably less polished than Flask.
- **Extra boilerplate for forms**: Must explicitly accept `Request` parameter, install `python-multipart`, use `Form()` annotations for each field.
- **No built-in `redirect` helper**: Must import and construct `RedirectResponse` manually.
- **No `flash()` equivalent**: No built-in message flashing; requires manual session/cookie management.
- **No built-in ORM**: Same database situation as Flask.
- **Async complexity**: Async is powerful but unnecessary for a simple demo; adds mental overhead.
- **Most tutorials/examples are API-focused**: Fewer SSR-specific resources and patterns.

### Minimal project structure

```
my_app/
├── main.py             # App + routes
├── templates/
│   ├── base.html
│   ├── users.html
│   ├── add_user.html
│   └── edit_user.html
├── static/
│   └── style.css
└── requirements.txt    # fastapi[standard]
```

### Route organization

```python
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def user_list(request: Request):
    users = get_all_users()
    return templates.TemplateResponse(
        request=request, name="users.html", context={"users": users}
    )

@app.get("/add", response_class=HTMLResponse)
async def add_user_form(request: Request):
    return templates.TemplateResponse(request=request, name="add_user.html")

@app.post("/add")
async def add_user(name: str = Form(...), email: str = Form(...)):
    create_user(name, email)
    return RedirectResponse(url="/", status_code=303)

@app.get("/edit/{user_id}", response_class=HTMLResponse)
async def edit_user_form(request: Request, user_id: int):
    user = get_user(user_id)
    return templates.TemplateResponse(
        request=request, name="edit_user.html", context={"user": user}
    )

@app.post("/edit/{user_id}")
async def edit_user(user_id: int, name: str = Form(...), email: str = Form(...)):
    update_user(user_id, name, email)
    return RedirectResponse(url="/", status_code=303)
```

Note the extra verbosity: explicit `Request` parameter, `Form(...)` annotations, `RedirectResponse` with `status_code=303`, separate GET/POST decorators, and `response_class=HTMLResponse` on every template route.

---

## 3. Django

### Description

Django is a "batteries included" full-stack framework (current: 5.1.x). It provides an ORM, migrations, admin panel, form handling with CSRF protection, and its own template engine (Django Template Language). For a CRUD user app, you define a model, create views (function or class-based), configure URL patterns, and write templates.

### Pros (for this use case)

- **Built-in ORM + migrations**: Define a `User` model, run `makemigrations`/`migrate`, done.
- **Admin panel for free**: Register the model and get a full CRUD admin interface immediately.
- **Built-in form handling**: ModelForm generates HTML forms from models with validation and CSRF protection.
- **Built-in template engine**: Django Template Language with template inheritance, auto-escaping, and filters.
- **Easiest to add fields later**: Add a field to the model, run `makemigrations`, `migrate`, update templates — Django handles schema changes.
- **Best security defaults**: CSRF, XSS protection, clickjacking middleware all enabled by default.
- **Excellent testing**: `django.test.TestCase`, `Client`, and pytest-django plugin.

### Cons (for this use case)

- **Heavy boilerplate for a demo**: `django-admin startproject` + `startapp` produces many files (settings.py, wsgi.py, asgi.py, apps.py, admin.py, models.py, views.py, urls.py, migrations/).
- **Steep initial setup**: Settings file, INSTALLED_APPS, database configuration, URL includes — substantial ceremony before writing the first view.
- **Overpowered for a simple demo**: ORM, middleware stack, auth system, admin — much of Django goes unused in a minimal CRUD app.
- **Django Template Language vs Jinja2**: DTL is less flexible than Jinja2 (no arbitrary Python expressions). Jinja2 can be configured but is not the default.
- **Opinionated structure**: Django expects apps, projects, and specific directory conventions.

### Minimal project structure

```
myproject/
├── manage.py
├── myproject/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── users/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── forms.py
    ├── migrations/
    │   └── __init__.py
    └── templates/
        └── users/
            ├── user_list.html
            ├── user_form.html
            └── user_confirm_delete.html
```

### Route/view organization

```python
# users/models.py
from django.db import models

class User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()

# users/views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import User
from .forms import UserForm

def user_list(request):
    users = User.objects.all()
    return render(request, "users/user_list.html", {"users": users})

def add_user(request):
    form = UserForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("user_list")
    return render(request, "users/user_form.html", {"form": form})

def edit_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserForm(request.POST or None, instance=user)
    if form.is_valid():
        form.save()
        return redirect("user_list")
    return render(request, "users/user_form.html", {"form": form})

# users/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.user_list, name="user_list"),
    path("add/", views.add_user, name="add_user"),
    path("edit/<int:pk>/", views.edit_user, name="edit_user"),
]
```

---

## Comparison Summary

| Criterion | Flask | FastAPI | Django |
|---|---|---|---|
| **Simplicity / minimal boilerplate** | Best — fewest files, minimal setup | Good — but verbose for SSR forms | Worst — many generated files |
| **Template support** | Jinja2 built-in, first-class | Jinja2 via Starlette, second-class | DTL built-in, first-class |
| **Demo suitability** | Excellent — designed for this scale | Acceptable — but optimized for APIs | Over-engineered for a demo |
| **Adding model fields** | Manual (raw SQL or SQLAlchemy) | Manual (same as Flask) | Best — ORM + migrations |
| **Testing** | Excellent (test client + pytest) | Excellent (HTTPX TestClient + pytest) | Excellent (django.test + pytest-django) |
| **Community / docs** | Largest for SSR web apps | Largest for APIs (96.6k stars) | Largest overall (full-stack) |
| **Security defaults** | Manual CSRF (needs Flask-WTF) | Manual CSRF | CSRF + XSS + clickjacking built-in |
| **Form handling** | Manual or Flask-WTF | Manual with Form() annotations | ModelForm auto-generates from model |
| **Lines of code for CRUD demo** | ~40-60 Python + templates | ~60-80 Python + templates | ~80-120 Python + config + templates |

---

## Recommendation

**Flask is the best choice for this use case.**

### Rationale

1. **Lowest barrier to entry**: A complete CRUD app with Flask requires a single Python file, a few Jinja2 templates, and `pip install flask`. No project scaffolding, no settings files, no app registration.

2. **Jinja2 is native**: `render_template()`, `url_for()`, `flash()`, template inheritance — all work out of the box with no extra imports or configuration.

3. **Right-sized for a demo**: Flask's micro-framework philosophy matches the "simple and minimal for demonstration purposes" requirement precisely. You write only what you need.

4. **SSR is the primary use case**: Unlike FastAPI (API-first) or Django (full-stack), Flask was designed for exactly this kind of server-rendered HTML application.

5. **Easy to extend**: When the app grows (add SQLAlchemy, Flask-WTF for forms, Flask-Login for auth), each addition is opt-in and incremental.

6. **Best documentation for this pattern**: Flask's official tutorial builds a complete blog app with SSR, database, auth, and tests — directly applicable to a user CRUD app.

For a SQLite-backed demo, Flask with raw SQL (or SQLAlchemy) and Jinja2 templates delivers the simplest, most readable, and most maintainable solution.

### When to choose the others

- **Choose Django** if the demo needs to evolve into a production app with user auth, admin panel, complex models with relationships, and automated migrations.
- **Choose FastAPI** if the app will eventually expose a JSON API alongside the HTML views, or if async I/O performance is a requirement.

---

## Follow-on Questions (out of scope, recorded for reference)

- Should the app use raw SQLite or SQLAlchemy for the data layer?
- Is Flask-WTF needed for CSRF protection, or is this strictly a local demo with no security concerns?
- Should the project use a virtual environment manager like `uv` or stick with `venv`?

---

## References

- Flask documentation: https://flask.palletsprojects.com/en/stable/
- FastAPI documentation: https://fastapi.tiangolo.com/
- FastAPI templates (advanced): https://fastapi.tiangolo.com/advanced/templates/
- Django overview: https://docs.djangoproject.com/en/5.1/intro/overview/
- Flask GitHub: https://github.com/pallets/flask/
- FastAPI GitHub: https://github.com/fastapi/fastapi (96.6k stars)
- Django GitHub: https://github.com/django/django
