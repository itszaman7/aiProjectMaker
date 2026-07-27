import os
import re
from ollama_client import OllamaClient


def _strip_preamble(text: str, filename: str) -> str:
    """
    Strip any prose/explanation the model prepended before the actual code.
    Handles: <think>...</think> reasoning blocks, markdown fences, stray trailing fences.
    """
    # 1. Remove <think>...</think> reasoning block (the entire block or just the close tag)
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL).strip()
    # If </think> appears without an opening tag (partial block), strip up to and including it
    if '</think>' in text:
        text = text[text.index('</think>') + len('</think>'):].strip()

    # 2. Strip markdown fences if the response is wrapped in them
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]  # drop the opening fence line (```python etc.)
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    else:
        # Strip any stray trailing ``` the model added
        lines = text.split("\n")
        while lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    ext = os.path.splitext(filename)[1].lower()
    lines = text.split("\n")

    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        # For HTML files, start at DOCTYPE or <html
        if ext == ".html" and re.match(r'<!DOCTYPE|<html', stripped, re.IGNORECASE):
            return "\n".join(lines[i:])
        # For Python files, start at import / def / class / decorator / shebang
        if ext == ".py" and re.match(r'^(import |from |def |class |@|#!)', stripped):
            return "\n".join(lines[i:])
        # For JS/CSS files, start at common code tokens (must be a keyword, not prose)
        if ext in [".js", ".jsx", ".ts", ".css"] and re.match(
            r'^(import |export |const |let |var |function |class |/\*|// |React\.)', stripped
        ):
            return "\n".join(lines[i:])

    # Fallback: return as-is
    return text


def generate_file_content(
    client: OllamaClient,
    project_type: str,
    architecture: dict,
    file_plan: list,
    file_info: dict,
    error_msg: str = None,
) -> str:
    system_prompt = (
        "You are an expert software developer. Your goal is to write concise, complete, runnable code.\n"
        "Constraints:\n"
        "- Keep each file UNDER 150 lines. Be concise — no redundant helper functions.\n"
        "- No placeholder comments like `// TODO: implement` — every file must be complete and runnable.\n"
        "- Output ONLY the raw file content. No explanations, no preamble, no markdown fences.\n"
        "- Start your response with the very first line of code.\n"
    )

    plan_str = "\n".join([f"- {f.get('filename')}: {f.get('purpose')}" for f in file_plan])

    prompt = (
        f"Project: {project_type}\n"
        f"Architecture: {architecture['name']} ({architecture['stack']})\n"
        f"Overall File Plan:\n{plan_str}\n\n"
        f"Generate the complete content for: {file_info.get('filename')}\n"
        f"Purpose: {file_info.get('purpose')}\n"
    )

    if error_msg:
        prompt += (
            f"\n\nPrevious attempt failed with this error:\n{error_msg}\n"
            "Fix the error and output the complete corrected file. Start with the first line of code."
        )
    else:
        prompt += "\nOutput ONLY the raw file content. Start with the first line of code."

    content = client.generate(prompt, system=system_prompt)
    filename = file_info.get("filename", "")
    return _strip_preamble(content, filename)
