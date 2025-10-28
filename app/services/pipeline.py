import io
import logging
from concurrent.futures import ThreadPoolExecutor

import fitz  # PyMuPDF

from app.core.config import settings
from app.models.schemas import DocumentAnalysisResult, LayoutBlock, PageAnalysis, BoundingBox
from app.services.ocr import ocr_image


logger = logging.getLogger(__name__)


def _pix_to_png_bytes(page: fitz.Page) -> bytes:
	mat = fitz.Matrix(2, 2)  # upscale for better OCR
	pix = page.get_pixmap(matrix=mat, alpha=False)
	return pix.tobytes("png")


def _extract_page_layout(page: fitz.Page) -> tuple[list[LayoutBlock], str]:
	text_blocks: list[LayoutBlock] = []
	full_text_parts: list[str] = []
	for block in page.get_text("blocks"):
		# block: (x0, y0, x1, y1, "text", block_no, block_type)
		x0, y0, x1, y1, text, *_ = block
		bbox = BoundingBox(x0=float(x0), y0=float(y0), x1=float(x1), y1=float(y1))
		text = text or ""
		if text.strip():
			full_text_parts.append(text.strip())
		text_blocks.append(
			LayoutBlock(bbox=bbox, text=text, type="text")
		)
	return text_blocks, "\n".join(full_text_parts)


def _process_single_page(args: tuple[int, bytes]) -> PageAnalysis:
	page_index, doc_bytes = args
	with fitz.open(stream=doc_bytes, filetype="pdf") as doc:
		page = doc.load_page(page_index)
		width, height = int(page.rect.width), int(page.rect.height)
		blocks, text_preview = _extract_page_layout(page)

		ocr_applied = False
		if settings.ocr_enable and not text_preview.strip():
			png_bytes = _pix_to_png_bytes(page)
			ocr_text = ocr_image(png_bytes)
			if ocr_text.strip():
				blocks.append(
					LayoutBlock(
						bbox=BoundingBox(x0=0, y0=0, x1=width, y1=height),
						text=ocr_text,
						type="text",
					)
				)
				ocr_applied = True

	return PageAnalysis(
		page_index=page_index,
		width=width,
		height=height,
		blocks=blocks,
		ocr_applied=ocr_applied,
	)


async def analyze_pdf(pdf_bytes: bytes) -> DocumentAnalysisResult:
	with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
		num_pages = min(len(doc), settings.max_pages_per_request)

	# Process pages in parallel threads (I/O and CPU bound mix)
	with ThreadPoolExecutor(max_workers=settings.max_concurrent_pages) as pool:
		pages = list(pool.map(_process_single_page, [(i, pdf_bytes) for i in range(num_pages)]))

	preview_text_parts: list[str] = []
	for p in pages[:3]:
		for b in p.blocks:
			if b.text:
				preview_text_parts.append(b.text[:500])
				break

	return DocumentAnalysisResult(
		num_pages=num_pages,
		pages=pages,
		extracted_text_preview="\n\n".join(preview_text_parts),
	)


