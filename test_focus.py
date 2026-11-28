import ctypes
import time

user32 = ctypes.windll.user32

print("Switch to Notepad within 7 seconds...")

for i in range(7, 0, -1):
    print(i)
    time.sleep(1)

hwnd = user32.GetForegroundWindow()

length = user32.GetWindowTextLengthW(hwnd)
buffer = ctypes.create_unicode_buffer(length + 1)
user32.GetWindowTextW(hwnd, buffer, length + 1)

print("\n========== ACTIVE WINDOW ==========")
print("Window handle:", hwnd)
print("Window title:", buffer.value)