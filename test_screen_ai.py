import time
import json

from perception.ocr import read_screen
from planner.llm import analyze_screen

print("\nSwitch to the application you want to analyse.")
print("You have 7 seconds...")
time.sleep(7)

print("\nCapturing screen...")

screen = read_screen()

if not screen["success"]:
    print("OCR Error:", screen["error"])

else:
    print("\n===== EXTRACTED SCREEN TEXT =====")
    print(screen["screen_text"])

    print("\nAI is analyzing your screen...")

    result = analyze_screen(screen["screen_text"])

    if result["success"]:
        print("\n===== STRUCTURED SCREEN ANALYSIS =====")
        print(json.dumps(result["analysis"], indent=4))

    else:
        print("\nAnalysis Error:", result["error"])