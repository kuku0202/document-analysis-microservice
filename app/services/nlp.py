import asyncio
from typing import List

from transformers import pipeline

from app.core.config import settings
from app.models.schemas import Entity


_summarizer = None
_ner = None


def _get_summarizer():
	global _summarizer
	if _summarizer is None:
		_summarizer = pipeline("summarization", model=settings.hf_model_summarization)
	return _summarizer


def _get_ner():
	global _ner
	if _ner is None:
		_ner = pipeline("ner", model=settings.hf_model_ner, aggregation_strategy="simple")
	return _ner


async def summarize_text(text: str, max_new_tokens: int = 128) -> str:
	if not settings.nlp_enable:
		return ""
	pipe = _get_summarizer()
	loop = asyncio.get_running_loop()
	res = await loop.run_in_executor(None, lambda: pipe(text, max_new_tokens=max_new_tokens, truncation=True))
	if isinstance(res, list) and res:
		return res[0].get("summary_text", "")
	return ""


async def extract_entities(text: str) -> List[Entity]:
	if not settings.nlp_enable:
		return []
	pipe = _get_ner()
	loop = asyncio.get_running_loop()
	items = await loop.run_in_executor(None, lambda: pipe(text))
	entities: List[Entity] = []
	for it in items:
		entities.append(
			Entity(
				label=it.get("entity_group", it.get("entity", "")),
				text=it.get("word", ""),
				start=int(it.get("start", 0)),
				end=int(it.get("end", 0)),
				score=float(it.get("score", 0.0)),
			)
		)
	return entities


