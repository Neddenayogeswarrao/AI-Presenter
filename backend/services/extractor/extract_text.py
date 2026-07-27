import fitz
import os

reader = None

def get_ocr_reader():
    global reader
    if reader is None:
        try:
            import easyocr
            reader = easyocr.Reader(['en'])
        except ImportError:
            raise ImportError("OCR is disabled on this server instance because PyTorch/EasyOCR is not installed.")
    return reader


def has_text(filepath):
    """
    Returns True if the PDF already contains selectable text.
    Returns False if the PDF is scanned.
    """
    doc = fitz.open(filepath)

    for page in doc:
        text = page.get_text().strip()

        if len(text) > 20:
            doc.close()
            return True

    doc.close()
    return False


def extract_pdf_text(file_path):
    """
    Extract text directly from a digital PDF.
    """
    pdf = fitz.open(file_path)

    text = ""

    for page in pdf:
        text += page.get_text()

    pdf.close()

    return text


def extract_pdf_ocr(file_path):
    """
    Extract text from a scanned PDF using OCR, sampling a max of 5 pages for high performance.
    """
    pdf = fitz.open(file_path)
    total_pages = len(pdf)

    # Decide which page indices to process
    if total_pages <= 5:
        target_indices = list(range(total_pages))
    else:
        # Sample key pages: Page 1, Page 2, Middle Page, Page N-1, Page N
        target_indices = sorted(list(set([
            0, 
            1, 
            total_pages // 2, 
            total_pages - 2, 
            total_pages - 1
        ])))

    text = ""
    for idx in target_indices:
        page_num = idx + 1
        print(f"Running OCR on page {page_num}...")
        page = pdf[idx]

        pix = page.get_pixmap(matrix=fitz.Matrix(2.5, 2.5))
        image_path = f"page_{page_num}.png"
        pix.save(image_path)

        result = get_ocr_reader().readtext(image_path)
        for item in result:
            text += item[1] + " "
        text += "\n"

        try:
            os.remove(image_path)
        except Exception:
            pass

    pdf.close()
    return text


def read_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def read_image(file_path):
    result = get_ocr_reader().readtext(file_path)

    text = ""

    for item in result:
        text += item[1] + " "

    return text


def extract_text(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":

        if has_text(file_path):
            print("\n[INFO] Digital PDF detected")
            return extract_pdf_text(file_path)

        else:
            print("\n[INFO] Scanned PDF detected")
            return extract_pdf_ocr(file_path)

    elif extension == ".txt":
        return read_txt(file_path)

    elif extension in [".jpg", ".jpeg", ".png"]:
        return read_image(file_path)

    else:
        return "Unsupported file format"