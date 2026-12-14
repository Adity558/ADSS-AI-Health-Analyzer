import io
import fitz
import pytesseract
from PIL import Image

def extract_text_from_pdf(file_bytes: bytes) -> tuple[str, str]:
    
    # extract text from a pdf 

    document = fitz.open(
        stream = file_bytes,
        filetype="pdf"
    )

    try: 

        #method 1 : native pdf text extraction

        native_text = []

        for page in document:
            page_text = page.get_text("text")

            if page_text:
                native_text.append(page_text)

        final_native_text = "\n".join(native_text).strip()

        if final_native_text:

            return(
                final_native_text,
                "native"
            )

        
        #method 2 : OCR

        ocr_text = []

        for page in document:

            matrix = fitz.Matrix(2,2)

            pixmap = page.get_pixmap(
                matrix = matrix,
                alpha = False
            )

            image_bytes = pixmap.tobytes("png")

            image = Image.open(
                io.BytesIO(image_bytes)
            )

            page_text = pytesseract.image_to_string(
                image,
                lang = "eng"
            )

            if page_text:
                ocr_text.append(page_text)

        final_ocr_text = "\n".join(ocr_text).strip()

        return(
            final_ocr_text,
            "ocr"
        )

    finally:
        document.close