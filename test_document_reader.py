from actions.document_reader import extract_text

file_path = input("Enter the full path of a PDF or DOCX file: ")

text = extract_text(file_path)

if text.strip():
    print("\n========== EXTRACTED TEXT ==========\n")
    print(text[:5000])
    print("\n===================================")
else:
    print("No text extracted. Check the file path or file type.")