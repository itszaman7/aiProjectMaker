# AI-Generated Project Generator — Spec

## What we're building

A Python script that uses a local LLM (via Ollama) to generate small, complete, runnable software projects with **zero human authorship of code**. The script is the only thing that writes files — no manual edits between LLM output and saving to disk. This gives us a dataset of verifiably "100% AI-generated" projects for research.

Initial test batch: **10–20 projects.** No GitHub hosting for now — just generate and save locally.

## Model

- Local model served via Ollama, called through its local API (`http://localhost:11434/api/generate` or OpenAI-compatible endpoint).
- Log which model/version generated each project.

## Pipeline

```
random project idea + architecture
        ↓
LLM generates file plan (JSON: filenames + purpose)
        ↓
LLM generates each file individually (one call per file)
        ↓
Validation pass per file (compile/syntax check, one retry on failure)
        ↓
Write files to disk (organized in a folder per project)
```

## Randomization

Don't let the model freely invent idea + architecture together — randomize from fixed pools instead, to keep a small model reliable.

### Project ideas (simple, well-known app types)
```python
PROJECT_TYPES = [
    "calculator", "todo list", "notes app", "expense tracker",
    "unit converter", "quiz app", "contact book",
    "weather display (static/mock data)", "simple blog",
    "inventory tracker", "polling/voting app", "recipe organizer",
    "habit tracker"
]
```

### Architectures (forces variety across languages/frameworks)
```python
ARCHITECTURES = [
    {"name": "flask-crud", "stack": "Flask + SQLite, server-rendered HTML"},
    {"name": "fastapi-crud", "stack": "FastAPI + SQLite, REST API only, no frontend"},
    {"name": "django-crud", "stack": "Django + SQLite, server-rendered HTML"},
    {"name": "html-css-static", "stack": "Plain HTML + CSS only, static page, no JS logic"},
    {"name": "vanilla-js", "stack": "HTML + CSS + plain JavaScript, no framework, runs in browser only"},
    {"name": "react-frontend", "stack": "React (single-file/CRA-style), in-memory state, no backend"},
]
```

Each run picks `random.choice(PROJECT_TYPES)` × `random.choice(ARCHITECTURES)`.

## Scope constraints (hardcoded into every prompt)

- Maximum 5 files per project
- No authentication, no external/live API calls, no secrets
- Data storage limited to SQLite or in-memory only
- No placeholder comments like `// TODO: implement` — every file must be complete and runnable
- No Docker, no microservices — single deployable unit only

## Generation steps

1. **File plan** — small call, model returns JSON list of filenames + one-line purpose each.
2. **Per-file generation** — one API call per file, using the file plan as shared context so files stay consistent with each other.
3. **Validation** — check each file compiles/parses correctly (see tooling below). On failure, feed the error back to the model once for a fix. If it still fails, discard the project and log why.

## Do you need Node/compilers installed? Yes, per language, only for validation — not for hosting anything.

You don't need to "run" these as live apps, just confirm they're not broken. Minimum tooling per architecture used:

| Architecture | Validation tool | Install needed |
|---|---|---|
| flask-crud, fastapi-crud, django-crud | `python -m py_compile` | Already have Python |
| html-css-static | HTML/CSS parser (e.g. `html5lib` or just a basic parse check) | `pip install html5lib` (optional, light) |
| vanilla-js, express-node | `node --check file.js` | Yes — install Node.js |
| react-frontend (JSX) | Babel parse check (`@babel/parser`) or just `node --check` if not using JSX syntax | Node.js + optionally `@babel/parser` via npm |

So: skip Node only if you drop vanilla-js/express-node/react from the architecture pool. Since you want variety, plan to install Node. It's a one-time free install, no ongoing runtime needed since you're only compiling/checking, not deploying.

## Output

Each project saved to its own folder, e.g. `output/project_01_flask-crud_todo-list/`, containing generated files plus a small `meta.json` log with: project type, architecture, model used, full prompt history, validation results, retry count, and pass/fail status.

## Build order (for Cursor)

1. `ollama_client.py` — wrapper to call local Ollama API and parse JSON responses safely
2. `spec_generator.py` — random project type + architecture picker
3. `file_planner.py` — Step 1: get file plan from model
4. `code_generator.py` — Step 2: generate each file
5. `validator.py` — Step 3: per-language syntax/compile check + one retry
6. `main.py` — loop for N projects, save output folders + meta logs