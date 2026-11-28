import ctypes
from ctypes import wintypes

import cv2
import numpy as np
import pytesseract
import pyautogui


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def read_screen():

    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()

        if not hwnd:
            raise RuntimeError("No active window found.")

        # Get application client area
        rect = wintypes.RECT()

        if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
            raise RuntimeError("Cannot get client area.")

        top_left = wintypes.POINT(0, 0)

        if not user32.ClientToScreen(hwnd, ctypes.byref(top_left)):
            raise RuntimeError("Cannot determine screen position.")

        width = rect.right - rect.left
        height = rect.bottom - rect.top

        if width <= 0 or height <= 0:
            raise ValueError("Invalid window dimensions.")

        # Capture client area only
        screenshot = pyautogui.screenshot(
            region=(
                top_left.x,
                top_left.y,
                width,
                height
            )
        )

        # Convert to grayscale
        image = cv2.cvtColor(
            np.array(screenshot),
            cv2.COLOR_RGB2GRAY
        )

        # Upscale without aggressive thresholding
        image = cv2.resize(
            image,
            None,
            fx=3,
            fy=3,
            interpolation=cv2.INTER_CUBIC
        )

        # Extract text
        text = pytesseract.image_to_string(
            image,
            config="--oem 3 --psm 6"
        )

        return {
            "success": True,
            "screen_text": text.strip()
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }