import math
import os
import re
import subprocess
import sys
import tempfile
from multiprocessing import Pool, cpu_count

import fitz
from tqdm import tqdm


# A4 size in PDF points (1 pt = 1/72 inch)
A4_WIDTH = 595.2756
A4_HEIGHT = 841.8898

OVERLAP_RATIO = 0.10
RENDER_ZOOM = 3.0


def get_page_height(pdf_path):
    info = subprocess.check_output(["pdfinfo", pdf_path]).decode()
    m = re.search(r"Page size:\s+([\d.]+)\s+x\s+([\d.]+)", info)
    if not m:
        raise RuntimeError(f"Cannot read page size: {pdf_path}")
    return float(m.group(2))


def process_page(args):
    page_file, pages_dir, out_dir = args
    page_path = os.path.join(pages_dir, page_file)
    out_page = os.path.join(out_dir, f"{page_file[:-4]}_poster.pdf")

    split_pdf_to_a4(page_path, out_page)
    return out_page


def check_if_a4(page_path):
    height = get_page_height(page_path)
    if abs(height - A4_HEIGHT) > 1.0:
        print(f"Page {page_path} is not A4 size ❌ (height: {height})")
    else:
        print(f"Page {page_path} is A4 size ✅  (height: {height})")


def split_pdf_to_a4(input_pdf, output_pdf):
    doc = fitz.open(input_pdf)
    out = fitz.open()

    for page_index in range(len(doc)):
        page = doc[page_index]

        page_rect = page.rect
        page_width = page_rect.width
        page_height = page_rect.height

        # Scale so original page width fits exactly into A4 width
        scale = A4_WIDTH / page_width

        # Height of each vertical slice in original page coordinates
        slice_height_pts = A4_HEIGHT / scale

        overlap_pts = slice_height_pts * OVERLAP_RATIO
        step_pts = slice_height_pts - overlap_pts

        num_slices = math.ceil((page_height - overlap_pts) / step_pts)

        for i in range(num_slices):
            y0 = i * step_pts
            y1 = y0 + slice_height_pts

            if y1 > page_height:
                y1 = page_height
                y0 = max(0, y1 - slice_height_pts)

            clip_rect = fitz.Rect(0, y0, page_width, y1)

            # Render clipped region at high resolution
            mat = fitz.Matrix(RENDER_ZOOM, RENDER_ZOOM)
            pix = page.get_pixmap(matrix=mat, clip=clip_rect)

            # Create a true A4 page
            new_page = out.new_page(width=A4_WIDTH, height=A4_HEIGHT)

            # Compute scaled image height in A4 coordinates
            rendered_width = pix.width / RENDER_ZOOM
            rendered_height = pix.height / RENDER_ZOOM

            scale_to_a4 = A4_WIDTH / rendered_width
            placed_height = rendered_height * scale_to_a4

            # Insert image aligned to top, remaining area stays white
            img_rect = fitz.Rect(0, 0, A4_WIDTH, placed_height)
            new_page.insert_image(img_rect, pixmap=pix)

    doc.close()
    out.save(output_pdf)
    out.close()

    check_if_a4(output_pdf)
    return output_pdf


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 split_pdf_pdfposter.py input.pdf output.pdf")
        sys.exit(1)

    inp = sys.argv[1]
    out = sys.argv[2]

    tmp = tempfile.mkdtemp()
    pages_dir = os.path.join(tmp, "pages")
    out_dir = os.path.join(tmp, "out")

    os.makedirs(pages_dir)
    os.makedirs(out_dir)

    # Split into one-page PDFs
    print("Separate pages into single PDFS...")
    subprocess.run(["pdfseparate", inp, os.path.join(pages_dir, "page_%03d.pdf")], check=True)

    page_files = sorted(os.listdir(pages_dir))
    tasks = [(pf, pages_dir, out_dir) for pf in page_files]

    outputs = []

    print("Split PDF into A4")
    with Pool(cpu_count()) as pool:
        for result in tqdm(pool.imap(process_page, tasks), total=len(tasks)):
            outputs.append(result)

    outputs.sort()

    print("Combining PDFs efficiently...")
    # Use PyMuPDF to merge PDFs one at a time (memory efficient)
    final_doc = fitz.open()
    for pdf_path in tqdm(outputs, desc="Merging"):
        with fitz.open(pdf_path) as src:
            final_doc.insert_pdf(src)

    print("Compressing and saving...")
    final_doc.save(
        out,
        garbage=4,  # Maximum garbage collection
        deflate=True,  # Compress content streams
        deflate_images=True,  # Compress images
        deflate_fonts=True,  # Compress fonts
        clean=True,  # Clean up unused objects
    )
    final_doc.close()

    print("Saved:", out)
