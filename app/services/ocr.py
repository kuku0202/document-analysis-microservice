import io
import logging
import os
import shutil
import subprocess
import tempfile

from app.core.config import settings


logger = logging.getLogger(__name__)


def _ensure_tesseract_path() -> None:
	if settings.tesseract_cmd:
		os.environ["TESSERACT_CMD"] = settings.tesseract_cmd
	return


def ocr_image(png_bytes: bytes) -> str:
	"""Run Tesseract OCR on a PNG image. Kept minimal to avoid heavy deps.

	This is a pragmatic baseline; can be swapped with PaddleOCR/Cloud OCR.
	"""
	_ensure_tesseract_path()
	if not shutil.which("tesseract") and not settings.tesseract_cmd:
		logger.warning("tesseract not found; skipping OCR")
		return ""

	with tempfile.TemporaryDirectory() as td:
		in_path = os.path.join(td, "page.png")
		out_base = os.path.join(td, "out")
		with open(in_path, "wb") as f:
			f.write(png_bytes)
		try:
			subprocess.run([
				settings.tesseract_cmd or "tesseract",
				in_path,
				out_base,
				"--oem", "1",
				"--psm", "6",
			], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
		except subprocess.CalledProcessError as e:
			logger.warning("tesseract failed: %s", e)
			return ""
		out_txt = out_base + ".txt"
		if os.path.exists(out_txt):
			with open(out_txt, "r", encoding="utf-8", errors="ignore") as f:
				return f.read()
	return ""


