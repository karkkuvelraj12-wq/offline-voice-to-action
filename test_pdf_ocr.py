import pytesseract
import cv2
import numpy as np

from pdf2image import convert_from_path

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

POPPLER_PATH = r"C:\Users\Karkkuvel\OneDrive\hackthon\Release-26.09.0-0\poppler-26.09.0\Library\bin"

PDF_PATH = r"C:\Users\Karkkuvel\OneDrive\physics homework.pdf"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

print("Converting PDF page 4...")

images = convert_from_path(
    PDF_PATH,
    poppler_path=POPPLER_PATH,
    dpi=300,
    first_page=4,
    last_page=4
)

image = np.array(images[0])

image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

image = cv2.resize(
    image,
    None,
    fx=2,
    fy=2,
    interpolation=cv2.INTER_CUBIC
)

image = cv2.GaussianBlur(image, (3, 3), 0)

image = cv2.adaptiveThreshold(
    image,
    255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    31,
    11
)

print("\n===== PREPROCESSED OCR =====\n")

text = pytesseract.image_to_string(
    image,
    config="--oem 3 --psm 6"
)

print(text if text.strip() else "No OCR text detected.")