from fastapi import APIRouter

from app.models.schemas import EntitiesRequest, EntitiesResponse, SummarizeRequest, SummarizeResponse
from app.services.nlp import extract_entities, summarize_text


router = APIRouter(prefix="/nlp", tags=["nlp"])


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize(req: SummarizeRequest) -> SummarizeResponse:
	text = req.text[:100_000]
	summary = await summarize_text(text=text, max_new_tokens=req.max_new_tokens)
	return SummarizeResponse(summary=summary)


@router.post("/entities", response_model=EntitiesResponse)
async def entities(req: EntitiesRequest) -> EntitiesResponse:
	text = req.text[:100_000]
	entities = await extract_entities(text)
	return EntitiesResponse(entities=entities)


