# AI GENERATED
import io
import multiprocessing
import os
import subprocess

import pymupdf
from pdf2docx import Converter
from pptx import Presentation
from pptx.util import Inches


def pdf_to_docx(pdf_path, docx_path):
    """Converts PDF to editable Word Document."""
    print(f"Converting PDF to DOCX: {pdf_path}")
    # convert pdf to docx
    cv = Converter(pdf_path)
    cv.convert(docx_path, multiprocessing=True)  # all pages by default
    cv.close()


def pdf_to_pptx(pdf_path, pptx_path):
    """Converts PDF pages into full-bleed PPTX slides using PyMuPDF."""
    print(f"Converting PDF to PPTX: {pdf_path}")
    doc = pymupdf.open(pdf_path)
    prs = Presentation()
    blank_layout = prs.slide_layouts[6]  # Blank slide layout

    for i, page in enumerate(doc):
        # 1. Render PDF page to crisp PNG byte-stream
        pix = page.get_pixmap(dpi=150)
        img_data = pix.tobytes("png")

        # 2. Match PPTX slide dimensions to the PDF page exactly (72 points = 1 inch)
        if i == 0:
            prs.slide_width = Inches(page.rect.width / 72)
            prs.slide_height = Inches(page.rect.height / 72)

        slide = prs.slides.add_slide(blank_layout)
        img_stream = io.BytesIO(img_data)

        # 3. Add picture full-bleed
        slide.shapes.add_picture(
            img_stream, 0, 0, width=prs.slide_width, height=prs.slide_height
        )

    prs.save(pptx_path)


def office_to_pdf(input_path, output_dir):
    """Converts DOCX or PPTX to PDF using system LibreOffice."""
    print(f"Converting Office file to PDF via LibreOffice: {input_path}")
    try:
        # Calls the headless LibreOffice binary to do a high-fidelity conversion
        subprocess.run(
            [
                "soffice",
                "--headless",
                "--convert-to",
                "pdf",
                input_path,
                "--outdir",
                output_dir,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    except FileNotFoundError:
        raise RuntimeError(
            "LibreOffice ('soffice') is not installed or not in your system PATH. It is required for Office-to-PDF conversion."
        )


def universal_converter(source, destination):
    """Router function to handle all combinations of conversion."""
    src_ext = os.path.splitext(source)[1].lower()
    dest_ext = os.path.splitext(destination)[1].lower()
    dest_dir = os.path.dirname(os.path.abspath(destination)) or "."

    # Base conversions from PDF
    if src_ext == ".pdf":
        if dest_ext == ".docx":
            pdf_to_docx(source, destination)
        elif dest_ext == ".pptx":
            pdf_to_pptx(source, destination)

    # Base conversions to PDF
    elif src_ext in [".docx", ".pptx"] and dest_ext == ".pdf":
        office_to_pdf(source, dest_dir)
        # LibreOffice names the file automatically; rename it to match the exact requested destination
        default_output = os.path.join(
            dest_dir, os.path.splitext(os.path.basename(source))[0] + ".pdf"
        )
        if default_output != destination and os.path.exists(default_output):
            os.rename(default_output, destination)

    # Cross Office Conversions (Bridge through a temporary PDF)
    elif src_ext == ".docx" and dest_ext == ".pptx":
        # Safely strip only the final extension and append the bridge tag
        base_path = os.path.splitext(source)[0]
        temp_pdf = f"{base_path}_TEMP_BRIDGE.pdf"

        universal_converter(source, temp_pdf)
        pdf_to_pptx(temp_pdf, destination)
        os.remove(temp_pdf)

    elif src_ext == ".pptx" and dest_ext == ".docx":
        base_path = os.path.splitext(source)[0]
        temp_pdf = f"{base_path}_TEMP_BRIDGE.pdf"

        universal_converter(source, temp_pdf)
        pdf_to_docx(temp_pdf, destination)
        os.remove(temp_pdf)

    print("Conversion Finished Successfully!")


# --- Execution Examples ---
# universal_converter("my_presentation.pptx", "output_document.docx")
# universal_converter("report.pdf", "slideshow.pptx")
