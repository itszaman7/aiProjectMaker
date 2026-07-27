import subprocess
import os
import re

def validate_file(filepath: str, architecture_name: str) -> tuple[bool, str]:
    """
    Validates a file based on the architecture.
    Returns (True, "") if passed, (False, error_message) if failed.
    """
    ext = os.path.splitext(filepath)[1].lower()
    
    if architecture_name in ["flask-crud", "fastapi-crud", "django-crud"]:
        if ext == ".py":
            result = subprocess.run(["python", "-m", "py_compile", filepath], capture_output=True, text=True)
            if result.returncode != 0:
                return False, result.stderr
                
    elif architecture_name in ["vanilla-js", "express-node"]:
        if ext in [".js"]:
            result = subprocess.run(["node", "--check", filepath], capture_output=True, text=True)
            if result.returncode != 0:
                return False, result.stderr

    elif architecture_name == "react-frontend":
        # JSX is not valid plain JS — node --check will always fail.
        # We do a basic sanity check: file must be non-empty and start with a code token.
        with open(filepath, encoding="utf-8") as f:
            content = f.read()
            first_line = content.splitlines()[0].strip() if content else ""
        # For JS/CSS files, start at common code tokens (must start keyword, not prose)
        if ext in [".js", ".jsx", ".ts", ".css"] and not re.match(
            r'^(import |export |const |let |var |function |class |/\*|// |React)', first_line
        ):
            return False, f"File appears to start with non-code content: {first_line[:80]}"
                
    elif architecture_name == "html-css-static":
        if ext == ".html":
            try:
                import html5lib
                with open(filepath, "rb") as f:
                    html5lib.parse(f)
            except ImportError:
                print("html5lib not installed, skipping strict HTML validation.")
            except Exception as e:
                return False, str(e)
                
    return True, ""
