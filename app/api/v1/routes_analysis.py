from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.pipeline import analyze_pdf


router = APIRouter(prefix="/analyze", tags=["analysis"])


@router.post("/pdf")
async def analyze_pdf_endpoint(file: UploadFile = File(...)):
	if not file.filename.lower().endswith(".pdf"):
		raise HTTPException(status_code=400, detail="Only PDF files are supported")
	file_bytes = await file.read()
	result = await analyze_pdf(file_bytes)
	return result.model_dump()


