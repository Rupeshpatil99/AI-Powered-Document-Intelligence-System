
import pytesseract
from PIL import Image
import io


# Tesseract installation path (Windows)
# Change this if Tesseract is installed elsewhere.

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_from_image(file_bytes):

    """
    Extract text from an image using OCR.
    """

    try:

        # Convert bytes into an image
        image = Image.open(
            io.BytesIO(file_bytes)
        )

        # Convert image into RGB
        image = image.convert("RGB")

        # Extract text using Tesseract
        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        return extracted_text.strip()

    except Exception as e:

        raise RuntimeError(
            f"Image OCR failed: {e}"
        )
