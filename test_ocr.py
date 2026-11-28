import time
from perception.ocr import read_screen

print("\n===== SCREEN OCR =====")
print("Switch to Notepad within 5 seconds!")

time.sleep(5)

result = read_screen()

if result["success"]:
    print("\nDetected Screen Text:\n")
    print(result["screen_text"])
else:
    print("OCR Error:", result["error"])