from actions.indexer import index_documents, search_index

print("\n===== BUILDING DOCUMENT INDEX =====\n")

result = index_documents(
    custom_folders=[
        r"C:\Users\Karkkuvel\OneDrive\hackthon"
    ]
)

print("\nIndexing result:")
print(result)

print("\n===== SEARCH TEST =====\n")

query = input("Search for a document: ")

results = search_index(query)

for item in results:
    print("\nFile:", item["name"])
    print("Score:", item["score"])
    print("Path:", item["path"])

if not results:
    print("No matching documents found.")