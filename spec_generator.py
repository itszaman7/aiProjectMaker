import random

PROJECT_TYPES = [
    "calculator", "todo list", "notes app", "expense tracker",
    "unit converter", "quiz app", "contact book",
    "weather display (static/mock data)", "simple blog",
    "inventory tracker", "polling/voting app", "recipe organizer",
    "habit tracker"
]

ARCHITECTURES = [
    {"name": "flask-crud", "stack": "Flask + SQLite, server-rendered HTML"},
    {"name": "fastapi-crud", "stack": "FastAPI + SQLite, REST API only, no frontend"},
    {"name": "django-crud", "stack": "Django + SQLite, server-rendered HTML"},
    {"name": "html-css-static", "stack": "Plain HTML + CSS only, static page, no JS logic"},
    {"name": "vanilla-js", "stack": "HTML + CSS + plain JavaScript, no framework, runs in browser only"},
    {"name": "react-frontend", "stack": "React (single-file/CRA-style), in-memory state, no backend"},
]

def generate_spec():
    """
    Randomly selects a project type and an architecture.
    Returns a tuple (project_type, architecture_dict)
    """
    project_type = random.choice(PROJECT_TYPES)
    architecture = random.choice(ARCHITECTURES)
    return project_type, architecture
