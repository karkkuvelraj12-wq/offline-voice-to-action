import ctypes
from ctypes import wintypes

import psutil
from pywinauto import Desktop


def get_active_window_info():

    try:
        user32 = ctypes.windll.user32

        hwnd = user32.GetForegroundWindow()

        if not hwnd:
            return {
                "success": False,
                "error": "No active window found."
            }

        desktop = Desktop(backend="uia")
        window = desktop.window(handle=hwnd).wrapper_object()

        title = window.window_text()

        process_id = wintypes.DWORD()

        user32.GetWindowThreadProcessId(
            hwnd,
            ctypes.byref(process_id)
        )

        if process_id.value == 0:
            raise RuntimeError("Could not retrieve process ID.")

        process = psutil.Process(process_id.value)
        process_name = process.name()

        app_name = identify_application(process_name)

        controls = []

        for control in window.descendants():

            try:
                name = control.window_text().strip()

                if not name:
                    continue

                control_type = control.friendly_class_name()

                try:
                    enabled = control.is_enabled()
                except Exception:
                    enabled = False

                try:
                    visible = control.is_visible()
                except Exception:
                    visible = False

                try:
                    rectangle = control.rectangle()

                    bounds = {
                        "left": rectangle.left,
                        "top": rectangle.top,
                        "right": rectangle.right,
                        "bottom": rectangle.bottom
                    }

                except Exception:
                    bounds = None

                try:
                    clickable = control.is_enabled() and control.is_visible()
                except Exception:
                    clickable = False

                controls.append({
                    "name": name,
                    "type": control_type,
                    "enabled": enabled,
                    "visible": visible,
                    "clickable": clickable,
                    "bounds": bounds
                })

            except Exception:
                continue

        return {
            "success": True,
            "application": app_name,
            "process": process_name,
            "window_title": title,
            "visible_elements": controls[:100]
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def identify_application(process_name):

    applications = {
        "notepad.exe": "Notepad",
        "code.exe": "Visual Studio Code",
        "chrome.exe": "Google Chrome",
        "msedge.exe": "Microsoft Edge",
        "firefox.exe": "Mozilla Firefox",
        "winword.exe": "Microsoft Word",
        "excel.exe": "Microsoft Excel",
        "powerpnt.exe": "Microsoft PowerPoint",
        "acrord32.exe": "Adobe Acrobat Reader",
        "sumatrapdf.exe": "Sumatra PDF",
        "explorer.exe": "File Explorer",
        "taskmgr.exe": "Task Manager",
        "mspaint.exe": "Paint",
        "calculator.exe": "Calculator"
    }

    return applications.get(
        process_name.lower(),
        process_name.replace(".exe", "").capitalize()
    )
import ctypes
import re
from pywinauto import Desktop

CLICKABLE_TYPES = ["Button", "Hyperlink", "TabItem", "MenuItem",
                   "CheckBox", "RadioButton", "ListItem"]

SENSITIVE_WORDS = {"send", "delete", "remove", "submit", "pay", "purchase",
                   "buy", "confirm", "install", "uninstall", "overwrite",
                   "replace", "erase", "format", "post", "sign out", "log out"}

CONSOLE_CLASSES = {"ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS"}


def _norm(text: str) -> str:
    t = re.sub(r"[^\w\s]", " ", text.casefold())
    t = re.sub(r"\b(the|a|an|button|link|tab|menu|option)\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _is_sensitive_control(name: str) -> bool:
    n = _norm(name)
    return any(w in n.split() or w in n for w in SENSITIVE_WORDS)


def click_control(control_name: str, confirmed: bool = False) -> dict:
    if not control_name or not control_name.strip():
        return {"ok": False, "message": "Control name cannot be empty."}
    target = _norm(control_name)
    if not target:
        return {"ok": False, "message": "Control name is not usable."}

    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return {"ok": False, "message": "No active window found."}

        window = Desktop(backend="uia").window(handle=hwnd).wrapper_object()
        if window.friendly_class_name() in CONSOLE_CLASSES or \
           window.element_info.class_name in CONSOLE_CLASSES:
            return {"ok": False,
                    "message": "The active window is the terminal. Switch to the target app."}

        candidates = []
        for ctype in CLICKABLE_TYPES:
            for c in window.descendants(control_type=ctype):
                try:
                    if c.is_visible() and c.is_enabled() and c.window_text().strip():
                        candidates.append(c)
                except Exception:
                    continue

        exact = [c for c in candidates if _norm(c.window_text()) == target]
        matches = exact or [c for c in candidates if target in _norm(c.window_text())]

        if not matches:
            return {"ok": False, "message": f"Control '{control_name}' not found."}
        if len(matches) > 1:
            names = sorted({c.window_text().strip() for c in matches})[:5]
            return {"ok": False,
                    "message": f"Multiple matches: {', '.join(names)}. Be more specific."}

        control = matches[0]
        label = control.window_text().strip()

        if _is_sensitive_control(label) and not confirmed:
            return {"ok": False, "needs_confirmation": True,
                    "message": f"Click '{label}'?"}

        try:
            control.invoke()            # no mouse movement
        except Exception:
            control.click_input()       # fallback: real click

        return {"ok": True, "message": f"Clicked '{label}'."}

    except Exception as e:
        return {"ok": False, "message": f"Click failed: {e}"}
def describe_active_controls():

    result = get_active_window_info()

    if not result["success"]:
        return {
            "success": False,
            "message": result["error"]
        }

    controls = result["visible_elements"]

    available = [
        item for item in controls
        if item["visible"] and item["enabled"]
    ]

    if not available:
        return {
            "success": True,
            "message": (
                f"You are using {result['application']}, "
                "but no named active controls were detected."
            )
        }

    control_names = []

    for item in available:
        control_names.append(
            f"{item['name']} ({item['type']})"
        )

    return {
        "success": True,
        "application": result["application"],
        "window_title": result["window_title"],
        "controls": control_names,
        "message": (
            f"You are using {result['application']}. "
            f"Available controls: "
            + ", ".join(control_names[:20])
        )
    }    