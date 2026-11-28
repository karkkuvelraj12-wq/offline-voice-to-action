from pathlib import Path

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

POPPLER_PATH = r"C:\Users\Karkkuvel\OneDrive\hackthon\Release-26.09.0-0\poppler-26.09.0\Library\bin"


def extract_text(file_path):
    """Extract text from PDF, DOCX and TXT.
    Uses OCR on PDF pages with insufficient extracted text.
    """

    path = Path(file_path)
    extension = path.suffix.lower()

    try:

        # PDF extraction
        if extension == ".pdf":

            from pypdf import PdfReader

            reader = PdfReader(str(path))
            text = ""

            for page_number, page in enumerate(reader.pages, 1):

                page_text = page.extract_text() or ""

                # OCR pages with little or no extractable text
                if len(page_text.strip()) < 40:

                    print(
                        f"Page {page_number}: Low text content. "
                        "Starting OCR..."
                    )

                    try:

                        from pdf2image import convert_from_path
                        import pytesseract

                        pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

                        images = convert_from_path(
                            str(path),
                            first_page=page_number,
                            last_page=page_number,
                            poppler_path=POPPLER_PATH,
                            dpi=250
                        )

                        if images:

                            ocr_text = pytesseract.image_to_string(
                                images[0]
                            )

                            if len(ocr_text.strip()) > len(page_text.strip()):
                                page_text = ocr_text

                    except Exception as ocr_error:
                        print(
                            f"OCR failed on page {page_number}: "
                            f"{ocr_error}"
                        )

                text += page_text + "\n"

            return text

        # DOCX extraction
        elif extension == ".docx":

            from docx import Document

            document = Document(str(path))

            return "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            )

        # TXT extraction
        elif extension == ".txt":

            return path.read_text(
                encoding="utf-8",
                errors="ignore"
            )

        return ""

    except Exception as error:

        print(f"Document extraction error: {error}")
        return ""