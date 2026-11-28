import ctypes
from ctypes import wintypes

import pytesseract
import pyautogui

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def read_screen():

    try:
        user32 = ctypes.windll.user32

        # Get active foreground window
        hwnd = user32.GetForegroundWindow()

        if not hwnd:
            return {
                "success": False,
                "error": "No active window found."
            }

        # Get active window title
        length = user32.GetWindowTextLengthW(hwnd)
        buffer = ctypes.create_unicode_buffer(length + 1)

        user32.GetWindowTextW(
            hwnd,
            buffer,
            length + 1
        )

        window_title = buffer.value

        print("\n[DEBUG] Active window:", window_title)

        # Get window coordinates
        rect = wintypes.RECT()

        result = user32.GetWindowRect(
            hwnd,
            ctypes.byref(rect)
        )

        if not result:
            raise RuntimeError("Could not retrieve window coordinates.")

        left = rect.left
        top = rect.top
        right = rect.right
        bottom = rect.bottom

        width = right - left
        height = bottom - top

        print("[DEBUG] Window coordinates:", left, top, right, bottom)

        if width <= 0 or height <= 0:
            raise ValueError("Invalid window dimensions.")

        # Capture active window
        screenshot = pyautogui.screenshot(
            region=(left, top, width, height)
        )

        # Extract text
        text = pytesseract.image_to_string(
            screenshot,
            config="--psm 6"
        )

        return {
            "success": True,
            "window_title": window_title,
            "screen_text": text.strip()
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }