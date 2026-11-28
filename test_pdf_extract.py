from pypdf import PdfReader

path = r"C:\Users\Karkkuvel\OneDrive\physics homework.pdf"

reader = PdfReader(path)

print("Pages:", len(reader.pages))

for i, page in enumerate(reader.pages):
    text = page.extract_text()
    print(f"\n===== PAGE {i + 1} =====")
    print(text[:1000] if text else "No text extracted")