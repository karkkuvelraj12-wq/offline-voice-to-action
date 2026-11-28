from actions.content_search import search_files_by_content

query = input("What file are you looking for? ")

result = search_files_by_content(query)

print("\n========== SEARCH RESULTS ==========\n")

if result["success"]:

    for item in result["results"]:
        print("File:", item["name"])
        print("Filename score:", item["score"])
        print("Content score:", item["content_score"])
        print("Combined score:", item["combined_score"])
        print("Matched content:", item["content_matches"])
        print("Path:", item["path"])
        print("-" * 50)

    print(result["message"])

else:
    print(result["message"])