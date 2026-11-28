import time
from perception.uia import get_active_window_info

print("Switch to Notepad now...")
print("Capturing in 5 seconds...")

for i in range(5, 0, -1):
    print(i)
    time.sleep(1)

app_info = get_active_window_info()

if not app_info["success"]:
    print("ERROR:", app_info["error"])

else:
    print("\nAPPLICATION:", app_info["application"])
    print("WINDOW:", app_info["window_title"])

    print("\n========== RAW DOCUMENT TEXT ==========")

    found = False

    for item in app_info["visible_elements"]:
        if item["type"] == "Document":
            found = True
            print(repr(item["name"]))

    if not found:
        print("No Document element found.")