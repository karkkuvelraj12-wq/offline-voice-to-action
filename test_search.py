from actions.tools import find_files

queries = [
    "physics",
    "lab",
    "report",
    "Physics lab report"
]

for query in queries:
    print(f"\n{'=' * 40}")
    print("QUERY:", query)

    result = find_files(query)

    for item in result["results"]:
        print(item["name"], "| Score:", item["score"])