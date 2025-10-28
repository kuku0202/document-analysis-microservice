from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Gauge, generate_latest
from starlette.requests import Request
from starlette.responses import Response, JSONResponse

from app.core.config import settings
from app.core.logging import configure_logging
from app.api.v1.routes_analysis import router as analysis_router
from app.api.v1.routes_nlp import router as nlp_router


configure_logging()

app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


# Metrics
registry = CollectorRegistry()
REQUEST_COUNT = Counter(
	"http_requests_total",
	"Total HTTP requests",
	["method", "path", "status_code"],
	registry=registry,
)
IN_PROGRESS = Gauge(
	"http_requests_in_progress",
	"Number of HTTP requests in progress",
	["method", "path"],
	registry=registry,
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
	if not settings.metrics_enable:
		return await call_next(request)

	labels_in_progress = {"method": request.method, "path": request.url.path}
	IN_PROGRESS.labels(**labels_in_progress).inc()
	try:
		response: Response = await call_next(request)
		REQUEST_COUNT.labels(
			method=request.method,
			path=request.url.path,
			status_code=str(response.status_code),
		).inc()
		return response
	finally:
		IN_PROGRESS.labels(**labels_in_progress).dec()


@app.get("/health")
async def health() -> JSONResponse:
	return JSONResponse({
		"status": "ok",
		"ocr": settings.ocr_enable,
		"layout_detectron2": settings.layout_detectron2_enable,
		"nlp": settings.nlp_enable,
	})


@app.get("/metrics")
async def metrics() -> Response:
	if not settings.metrics_enable:
		return Response(status_code=404)
	return Response(generate_latest(registry), media_type=CONTENT_TYPE_LATEST)


app.include_router(analysis_router, prefix="/v1")
app.include_router(nlp_router, prefix="/v1")


if __name__ == "__main__":
	import uvicorn
	uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)


