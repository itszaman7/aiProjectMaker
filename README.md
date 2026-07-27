# AI Project Maker

An autonomous AI coding agent script that generates small, complete, and runnable software projects from scratch with **zero human authorship of code**. 

By communicating with a local LLM (via [Ollama](https://ollama.com/)), the script randomly selects a project idea and a web architecture, generates a file structure plan, writes the code for each file, and validates the output. It saves the resulting verifiably "100% AI-generated" projects directly to your disk for research or testing purposes.

## Features
- **Fully Autonomous Generation**: Runs end-to-end without any human intervention.
- **Auto-Validation & Self-Healing**: Checks generated Python scripts, HTML, and JS/React files for syntax errors. If a syntax error is found, it feeds the error back to the LLM for an automatic one-time retry.
- **Constrained Output**: Enforces strict constraints on the LLM (maximum 5 files per project, SQLite or in-memory data only, no external APIs).
- **Reasoning Model Support**: Robustly handles advanced chain-of-thought models (e.g. models emitting `<think>...</think>` tags) and extracts clean code effortlessly.

## Supported Architectures

The project pool forces variety across the following web-centric frameworks:
- **Python**: Flask (HTML rendering), FastAPI (REST API), Django (HTML rendering)
- **Web**: Plain HTML/CSS, Vanilla JS, React (single-file/CRA-style)

*Note: All data storage uses either SQLite or in-memory storage.*

## Prerequisites

To run the generator, you need the following installed:
1. **Python 3.8+**
2. **Ollama**: Running locally at `http://localhost:11434`. By default, the script looks for a highly capable reasoning model (e.g. `kwangsuklee/Qwen3.5-9B.Q4_K_M-Claude-4.6-Opus-Reasoning-Distilled-v2`), but this can be adjusted in `main.py`.
3. **Node.js**: Required solely for the auto-validation phase of generated JavaScript/React files (`node --check`).
4. *(Optional)* **html5lib**: For validating HTML files (`pip install html5lib`).

## How it Works

The pipeline executes the following steps:
1. **Randomization** (`spec_generator.py`): Picks a random app idea (e.g. "todo list", "expense tracker") and pairs it with a random architecture (e.g. "flask-crud").
2. **File Planning** (`file_planner.py`): The LLM generates a JSON structure containing filenames and their specific purposes.
3. **Code Generation** (`code_generator.py`): The LLM generates the raw source code for each file individually, sharing the overall plan as context.
4. **Validation** (`validator.py`): Files are validated for syntax correctness using local compilers/linters.
5. **Output**: The project is saved to a timestamped folder inside the `output/` directory alongside a `meta.json` logging the exact prompt and run trace.

## Usage

Run the orchestrator:

```bash
python main.py
```

By default, this will generate one project. You can change the batch size by modifying `NUM_PROJECTS` in `main.py`. The resulting apps will appear inside the `output/` folder, ready to be run independently.
