"""
Build the client package: SmartStudyPlanner_Client.zip (next to the project folder)
----------------------------------------------------------------------------------
Usage:  python build_client_zip.py

The package includes the .env file with the Gemini API key so live AI works
immediately. Share the ZIP ONLY with the intended client (the key can be read).
The build stops if .env has no Gemini key, or if a key appears in any other file.
"""

import os
import re
import sys
import zipfile
from dotenv import dotenv_values

ROOT = os.path.abspath(os.path.dirname(__file__))
OUTPUT = os.path.join(os.path.dirname(ROOT), "SmartStudyPlanner_Client.zip")

# Folders and files that are not part of the client package
EXCLUDE_DIRS = {".git", ".venv", "venv", "__pycache__", "instance", ".ai", ".claude", ".vscode", ".idea"}
EXCLUDE_FILES = {"AGENTS.md", "build_client_zip.py", "database.sqlite"}
EXCLUDE_EXTENSIONS = {".pyc", ".zip", ".log"}

# Patterns that look like real API keys (Google "AIza..."/"AQ...", OpenAI "sk-...")
KEY_PATTERN = re.compile(rb"AIza[0-9A-Za-z_\-]{30,}|AQ\.[0-9A-Za-z_\-]{30,}|sk-[A-Za-z0-9_\-]{30,}")


def main():
    env_path = os.path.join(ROOT, ".env")
    if not os.path.exists(env_path) or not (dotenv_values(env_path).get("GEMINI_API_KEY") or "").strip():
        sys.exit("STOPPED: put the Gemini key in .env (GEMINI_API_KEY=...) first.")

    files = []
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for name in names:
            if name in EXCLUDE_FILES or os.path.splitext(name)[1] in EXCLUDE_EXTENSIONS:
                continue
            path = os.path.join(folder, name)
            # The key may only be inside .env, never in source code or docs
            if path != env_path:
                with open(path, "rb") as f:
                    if KEY_PATTERN.search(f.read()):
                        sys.exit(f"STOPPED: {os.path.relpath(path, ROOT)} looks like it contains an API key.")
            files.append(path)

    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            zf.write(path, os.path.join("SmartStudyPlanner", os.path.relpath(path, ROOT)))

    print(f"Created {OUTPUT} with {len(files)} files (includes .env with the Gemini key).")
    print("Share it ONLY with the intended client.")


if __name__ == "__main__":
    main()
