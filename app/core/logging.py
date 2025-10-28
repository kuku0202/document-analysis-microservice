import logging
import sys

from app.core.config import settings


def configure_logging() -> None:
	root = logging.getLogger()
	if root.handlers:
		return

	handler = logging.StreamHandler(sys.stdout)
	formatter = logging.Formatter(
		"%(asctime)s | %(levelname)s | %(name)s | %(message)s",
		datefmt="%Y-%m-%d %H:%M:%S",
	)
	handler.setFormatter(formatter)
	root.addHandler(handler)
	root.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))


