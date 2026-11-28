from actions.tools import find_files

result = find_files("physics")

print("\n========== FILE SEARCH ==========")

if result["success"]:
    for file in result["results"]:
        print("Name:", file["name"])
        print("Path:", file["path"])
        print("----------------------")

    print(result["message"])
else:
    print(result["error"])
    