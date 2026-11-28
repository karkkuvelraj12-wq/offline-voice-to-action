import os
import re
import subprocess
import time
from pathlib import Path

import shutil

import winreg
import pyautogui
import pyperclip
MAX_TYPE_CHARS = 2000
def open_folder(folder_name):

    allowed_folders = {
        "documents": Path.home() / "Documents",
        "downloads": Path.home() / "Downloads",
        "desktop": Path.home() / "Desktop",
        "pictures": Path.home() / "Pictures"
    }

    folder = allowed_folders.get(folder_name.lower())

    if not folder:
        return "Folder not allowed."

    if not folder.is_dir():
        return "Folder does not exist."

    os.startfile(str(folder))

    return f"Successfully opened {folder_name}."




def find_files(search_term, search_locations=None):
    """Search approved folders and rank files by keyword relevance."""

    import os
    import re
    from pathlib import Path

    allowed_locations = {
        "documents": Path.home() / "Documents",
        "downloads": Path.home() / "Downloads",
        "desktop": Path.home() / "Desktop",
        "onedrive": Path.home() / "OneDrive"
    }

    SKIP_DIRS = {
        "node_modules",
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "site-packages",
        "dist",
        "build",
        ".idea",
        ".vscode",
        "cache",
        "caches"
    }

    ALLOWED_EXTENSIONS = {
        ".pdf",
        ".docx",
        ".doc",
        ".txt",
        ".pptx",
        ".xlsx",
        ".xls",
        ".csv"
    }

    if not search_term or not search_term.strip():
        return {
            "success": False,
            "results": [],
            "message": "Search term is empty."
        }

    if search_locations is None:
        search_locations = [
            "onedrive",
            "documents",
            "downloads",
            "desktop"
        ]

    query = search_term.lower().strip()
    query_words = list(dict.fromkeys(re.findall(r"[a-z0-9]+", query)))

    if not query_words:
        return {
            "success": False,
            "results": [],
            "message": "Search term contains no searchable words."
        }

    results = []
    scanned = set()

    for location_name in search_locations:

        folder = allowed_locations.get(location_name.lower())

        if not folder or not folder.is_dir():
            continue

        try:
            for root, dirs, files in os.walk(folder):

                # Prune unnecessary folders
                dirs[:] = [
                    directory
                    for directory in dirs
                    if directory.lower() not in SKIP_DIRS
                    and not directory.startswith(".")
                ]

                for filename in files:

                    path = Path(root) / filename

                    # Only search supported document types
                    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
                        continue

                    try:
                        resolved_path = path.resolve()
                    except OSError:
                        continue

                    if resolved_path in scanned:
                        continue

                    scanned.add(resolved_path)

                    # Normalize filename
                    normalized_filename = re.sub(
                        r"[^a-z0-9]+",
                        " ",
                        path.stem.lower()
                    ).strip()

                    filename_words = normalized_filename.split()

                    score = 0
                    matched_keywords = []

                    # Exact filename match
                    if normalized_filename == " ".join(query_words):
                        score += 100

                    # Phrase match
                    elif " ".join(query_words) in normalized_filename:
                        score += 50

                    # Individual keyword matching
                    for keyword in query_words:

                        matched = False

                        # Exact word match
                        if keyword in filename_words:
                            score += 10
                            matched = True

                        # Prefix similarity
                        elif any(
                            word.startswith(keyword)
                            or keyword.startswith(word)
                            for word in filename_words
                            if len(word) >= 3 and len(keyword) >= 3
                        ):
                            score += 5
                            matched = True

                        if matched:
                            matched_keywords.append(keyword)

                    # Reward keyword coverage
                    score += len(matched_keywords) * 5

                    # Penalize missing keywords
                    missing_keywords = (
                        len(query_words) - len(matched_keywords)
                    )

                    score -= missing_keywords * 3

                    # Prefer document files
                    score += 2

                    # Reward complete keyword coverage
                    if len(matched_keywords) == len(query_words):
                        score += 15

                    # Require at least one meaningful match
                    if matched_keywords and score > 0:
                        results.append({
                            "name": path.name,
                            "path": str(path),
                            "extension": path.suffix.lower(),
                            "score": score,
                            "matched_keywords": matched_keywords
                        })

        except (PermissionError, OSError):
            continue

    # Sort by relevance
    results.sort(
        key=lambda item: (
            item["score"],
            len(item["matched_keywords"])
        ),
        reverse=True
    )

    # Return top 10 candidates
    results = results[:10]

    return {
        "success": True,
        "results": results,
        "message": f"Found {len(results)} matching files."
    }

def open_file(file_path):
    allowed_roots = [
        Path.home() / "Documents",
        Path.home() / "Downloads",
        Path.home() / "Desktop",
        Path.home() / "OneDrive",
        Path.home() / "Pictures",
        Path.home() / "Music",
        Path.home() / "Videos"
    ]

    allowed_extensions = {
        ".pdf", ".docx", ".doc",
        ".txt", ".rtf",
        ".xlsx", ".xls", ".csv",
        ".pptx", ".ppt",
        ".png", ".jpg", ".jpeg",
        ".mp3", ".mp4"
    }

    try:
        target = Path(file_path).resolve(strict=True)

        if not any(
            target.is_relative_to(root.resolve())
            for root in allowed_roots
            if root.exists()
        ):
            return "Access denied. Target is outside approved folders."

        if target.is_dir():
            os.startfile(str(target))
            return f"Successfully opened folder: {target.name}."

        if not target.is_file():
            return "Unsupported target."

        if target.suffix.lower() not in allowed_extensions:
            return "Access denied. File type is not permitted."

        os.startfile(str(target))

        return f"Successfully opened file: {target.name}."

    except Exception as error:
        return f"Unable to open target: {error}"
def open_folder(folder_name):

    folder_name = folder_name.lower().strip()

    folder_map = {
        "downloads": Path.home() / "Downloads",
        "desktop": Path.home() / "Desktop",
        "documents": Path.home() / "Documents",
        "pictures": Path.home() / "Pictures",
        "music": Path.home() / "Music",
        "videos": Path.home() / "Videos",
        "onedrive": Path.home() / "OneDrive"
    }

    for name, path in folder_map.items():
        if name in folder_name and path.exists():
            os.startfile(str(path))
            return f"Successfully opened {name}."

    return "Folder not allowed."  
import subprocess

APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "file explorer": "explorer.exe",
    "command prompt": "cmd.exe",
    "powershell": "powershell.exe",
    "task manager": "taskmgr.exe",
    "snipping tool": "SnippingTool.exe",
    "settings": "ms-settings:",
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "vscode": "code.exe",
}
ALIASES = {
    "calc": "calculator",
    "files": "file explorer",
    "explorer": "file explorer",
    "mspaint": "paint",
}

def _normalize(name: str) -> str:
    name = name.lower().strip()
    for filler in ("open ", "launch ", "start ", "the "):
        name = name.replace(filler, "")
    name = name.strip()
    return ALIASES.get(name, name)

def launch_app(app_name: str) -> dict:
    key = _normalize(app_name)

    if key not in APPS:
        return {
            "ok": False,
            "message": f"'{app_name}' is not in the approved list."
        }

    try:
        app = APPS[key]

        if app == "ms-settings:":
            subprocess.Popen(["explorer.exe", app])
            return {"ok": True, "message": "Opened Settings."}

        executable = find_app_path(app)

        if not executable:
            return {
                "ok": False,
                "message": f"Could not locate {key} on this computer."
            }

        subprocess.Popen([executable])

        return {
            "ok": True,
            "message": f"Launched {key} successfully."
        }

    except OSError as e:
        return {
            "ok": False,
            "message": f"Unable to launch {key}: {e}"
        }

def type_text(text: str) -> dict:
    if not text or not text.strip():
        return {"ok": False, "message": "No text provided."}
    if len(text) > MAX_TYPE_CHARS:
        return {"ok": False, "message": "Text too long to type safely."}

    old_clip = None
    try:
        try:
            old_clip = pyperclip.paste()
        except Exception:
            pass
        pyperclip.copy(text)
        time.sleep(0.1)                 # let the clipboard settle
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.2)                 # let the paste finish before restoring
        return {"ok": True, "message": f"Typed {len(text)} characters."}
    except Exception as e:
        return {"ok": False, "message": f"Unable to type text: {e}"}
    finally:
        if old_clip is not None:
            try:
                pyperclip.copy(old_clip)
            except Exception:
                pass
import re
import pyautogui

KEY_ACTIONS = {
    "enter": "enter",
    "escape": "esc",
    "tab": "tab",
    "backspace": "backspace",
    "delete": "delete",
    "undo": ["ctrl", "z"],
    "redo": ["ctrl", "y"],
    "save": ["ctrl", "s"],
    "select_all": ["ctrl", "a"],
    "copy": ["ctrl", "c"],
    "cut": ["ctrl", "x"],
    "paste": ["ctrl", "v"],
}

KEY_ALIASES = {
    "return": "enter", "esc": "escape", "cancel": "escape",
    "select everything": "select_all", "select all": "select_all",
    "erase": "backspace", "remove": "delete",
}

# Require spoken confirmation before running these.
SENSITIVE_KEYS = {"enter", "delete", "backspace", "save", "cut"}
MAX_REPEAT = 10

def normalize_key_action(text: str) -> str:
    t = text.lower().strip()
    t = re.sub(r"^(?:press|hit|push)\s+(?:the\s+)?", "", t)
    t = t.replace(" key", "").strip()
    t = KEY_ALIASES.get(t, t)
    return t.replace(" ", "_")

def is_sensitive(action: str) -> bool:
    return normalize_key_action(action) in SENSITIVE_KEYS

def keyboard_action(action: str, times: int = 1) -> dict:
    action = normalize_key_action(action)
    if action not in KEY_ACTIONS:
        return {"ok": False, "message": "Keyboard action not permitted."}

    times = max(1, min(int(times), MAX_REPEAT))
    try:
        key = KEY_ACTIONS[action]
        for _ in range(times):
            if isinstance(key, list):
                pyautogui.hotkey(*key)
            else:
                pyautogui.press(key)
        return {"ok": True, "message": f"Executed {action} x{times}."}
    except Exception as e:
        return {"ok": False, "message": f"Keyboard action failed: {e}"}            
def find_app_path(app_name):
    # First check Windows PATH
    path = shutil.which(app_name)
    if path:
        return path

    # Check Windows App Paths registry
    try:
        key_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{app_name}"

        for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                with winreg.OpenKey(hive, key_path) as key:
                    path, _ = winreg.QueryValueEx(key, "")
                    if os.path.isfile(path):
                        return path
            except FileNotFoundError:
                continue
    except Exception:
        pass

    # Check common Chrome installation locations
    if app_name.lower() == "chrome.exe":
        locations = [
            os.path.expandvars(
                r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"
            ),
            os.path.expandvars(
                r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
            ),
            os.path.expandvars(
                r"%LocalAppData%\Google\Chrome\Application\chrome.exe"
            )
        ]

        for location in locations:
            if os.path.isfile(location):
                return location

    return None    