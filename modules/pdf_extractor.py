
import fitz
import io

from PIL import Image
from .ocr_engine import extract_text_from_image


def extract_text_from_pdf(file_bytes):

    """
    Extract text from PDF documents.
    Uses OCR for scanned PDF pages.
    """

    extracted_text = ""

    try:

        # Open PDF from uploaded bytes
        pdf = fitz.open(
            stream=file_bytes,
            filetype="pdf"
        )

        # Read every page
        for page_number, page in enumerate(pdf):

            # Extract normal PDF text
            text = page.get_text("text")

            # If page has no selectable text, use OCR
            if not text.strip():

                pix = page.get_pixmap(
                    dpi=200,
                    alpha=False
                )

                image_bytes = pix.tobytes("png")

                text = extract_text_from_image(
                    image_bytes
                )

            extracted_text += (
                f"\n--- Page {page_number + 1} ---\n"
                f"{text}\n"
            )

        pdf.close()

        return extracted_text.strip()

    except Exception as e:

        raise RuntimeError(
            f"PDF extraction failed: {e}"
        )
