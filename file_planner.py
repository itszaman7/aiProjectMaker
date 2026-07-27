import json
from ollama_client import OllamaClient


def _find_file_list(obj):
    """
    Recursively walks a JSON object to find the first list that contains
    objects with a 'filename' key. Used as a fallback when the primary
    extraction returns something malformed/nested.
    """
    if isinstance(obj, list):
        if obj and isinstance(obj[0], dict) and "filename" in obj[0]:
            return obj
    if isinstance(obj, dict):
        for v in obj.values():
            result = _find_file_list(v)
            if result is not None:
                return result
    return None


def get_file_plan(client: OllamaClient, project_type: str, architecture: dict, max_retries: int = 1) -> list:
    arch_name = architecture.get("name", "unknown")
    arch_stack = architecture.get("stack", "unspecified stack")

    system_prompt = (
        "You are an expert software architect. Your goal is to plan a small, complete, runnable project.\n"
        "Constraints:\n"
        "- Maximum 5 files per project, except if the chosen framework requires more (e.g. React).\n"
        "- No authentication, no external/live API calls, no secrets.\n"
        "- Data storage limited to SQLite or in-memory only.\n"
        "- No Docker, no microservices — single deployable unit only.\n"
        "- The output MUST be a valid JSON array of objects, each with 'filename' and 'purpose' keys.\n"
        "- Output ONLY the JSON array, no explanations or extra keys.\n"
    )

    prompt = (
        f"Create a file plan for a '{project_type}' project.\n"
        f"Architecture name: {arch_name}\n"
        f"Tech stack constraints: {arch_stack}\n\n"
        "Return ONLY a JSON array like: [{\"filename\": \"index.html\", \"purpose\": \"...\"}]"
    )

    # Some architectures (e.g. React) legitimately need more files than the default cap.
    max_files = 8 if arch_name == "react-frontend" else 5

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            file_list = client.extract_json_array(prompt, system=system_prompt)

            # Fallback: if the primary extractor returned something nested/malformed,
            # try to recover a valid file list from within it.
            if file_list is not None and not (
                isinstance(file_list, list)
                and file_list
                and isinstance(file_list[0], dict)
                and "filename" in file_list[0]
            ):
                file_list = _find_file_list(file_list)

            if not file_list:
                raise ValueError("Empty or unrecoverable file list returned.")

            # Validate shape — each item must have a 'filename' key
            file_list = [f for f in file_list if isinstance(f, dict) and "filename" in f]
            if not file_list:
                raise ValueError("No valid file entries found in returned list.")

            return file_list[:max_files]

        except Exception as e:
            last_error = e
            print(f"[file_planner] Attempt {attempt + 1} failed for '{project_type}' "
                  f"({arch_name}): {e}")

    print(f"[file_planner] Giving up on file plan for '{project_type}' ({arch_name}): {last_error}")
    return []