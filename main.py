import os
import json
import uuid
from ollama_client import OllamaClient
from spec_generator import generate_spec
from file_planner import get_file_plan
from code_generator import generate_file_content
from validator import validate_file

NUM_PROJECTS = 1

def main():
    client = OllamaClient()
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    for i in range(NUM_PROJECTS):
        project_id = str(uuid.uuid4())[:8]
        project_type, architecture = generate_spec()

        # Clean folder name
        safe_type = project_type.replace(' ', '-').replace('/', '-').replace('(', '').replace(')', '')
        folder_name = f"project_{i+1:02d}_{architecture['name']}_{safe_type}_{project_id}"
        project_path = os.path.join(output_dir, folder_name)
        os.makedirs(project_path, exist_ok=True)

        print(f"Generating project: {project_type} with architecture: {architecture['name']}", flush=True)

        # 1. File Plan
        file_plan = get_file_plan(client, project_type, architecture)
        if not file_plan:
            print("Failed to generate file plan. Skipping.", flush=True)
            continue

        print(f"File plan generated: {len(file_plan)} files", flush=True)

        meta = {
            "project_type": project_type,
            "architecture": architecture,
            "model": client.model,
            "file_plan": file_plan,
            "files": {},
            "status": "success"
        }

        # 2. Per-file generation & validation
        project_failed = False
        for file_info in file_plan:
            filename = file_info.get("filename")
            if not filename:
                continue

            print(f"  Generating {filename}...", flush=True)
            content = generate_file_content(client, project_type, architecture, file_plan, file_info)

            filepath = os.path.join(project_path, filename)
            # Ensure subdirectories exist if filename contains slashes
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

            # 3. Validation
            passed, err = validate_file(filepath, architecture["name"])
            retry_count = 0

            if not passed:
                print(f"  Validation failed for {filename}. Retrying...", flush=True)
                retry_count = 1
                content = generate_file_content(client, project_type, architecture, file_plan, file_info, error_msg=err)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(content)

                passed, err = validate_file(filepath, architecture["name"])
                if not passed:
                    print(f"  Validation failed again for {filename}. Aborting project.", flush=True)
                    project_failed = True
                    meta["status"] = "failed"
                    meta["files"][filename] = {"status": "failed", "error": err, "retries": 1}
                    break

            meta["files"][filename] = {"status": "passed", "retries": retry_count}

        with open(os.path.join(project_path, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=4)

        if project_failed:
            print(f"Project {folder_name} failed.", flush=True)
        else:
            print(f"Project {folder_name} completed successfully.", flush=True)

if __name__ == "__main__":
    main()