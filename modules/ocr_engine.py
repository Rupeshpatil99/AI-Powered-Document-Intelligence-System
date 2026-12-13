
import pytesseract
from PIL import Image
import io
import shutil
import os


# Detect Tesseract installation automatically
tesseract_path = shutil.which("tesseract")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

elif os.name == "nt":
    # Windows fallback path
    windows_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    if os.path.exists(windows_path):
        pytesseract.pytesseract.tesseract_cmd = windows_path


def extract_text_from_image(file_bytes):
    """
    Extract text from an image using Tesseract OCR.
    Supports Windows and Streamlit Cloud (Linux).
    """

    try:
        image = Image.open(io.BytesIO(file_bytes))
        image = image.convert("RGB")

        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        return extracted_text.strip()

    except Exception as e:
        raise RuntimeError(f"Image OCR failed: {e}")
