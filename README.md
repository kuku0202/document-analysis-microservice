## Document Analysis Service

Production-style FastAPI microservice reflecting the Meituan internship experience. It extracts layout+text from PDFs and exposes NLP utilities (summarization, entity extraction), with Docker/Kubernetes deploy and GitLab CI/CD.

### Assumptions
- Inputs are native PDFs (not scanned). For speed, set `OCR_ENABLE=false`.

### Quickstart (conda)
```bash
conda create -n docsvc python=3.11 -y
conda activate docsvc
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open `http://localhost:8000/docs`.

### Environment variables
- `ENV` (dev|staging|prod), default: dev
- `LOG_LEVEL` (DEBUG|INFO|...), default: INFO
- `OCR_ENABLE` (true|false), default: true
- `LAYOUT_DETECTRON2_ENABLE` (true|false), default: false
- `NLP_ENABLE` (true|false), default: true
- `METRICS_ENABLE` (true|false), default: true
- `MAX_PAGES_PER_REQUEST`, default: 50
- `MAX_CONCURRENT_PAGES`, default: 4
- `HF_MODEL_SUMMARIZATION`, `HF_MODEL_NER`

### Run with Docker
```bash
docker build -t doc-analysis:local .
docker run --rm -e OCR_ENABLE=false -p 8000:8000 doc-analysis:local
```

### Run with docker-compose
```bash
docker compose up --build
# or
docker-compose up --build
```

### Kubernetes (basic)
1) Build and push your image
```bash
REG=registry.example.com/your-namespace/document-analysis
docker build -t $REG:latest . && docker push $REG:latest
```
2) Point Deployment to your image in `k8s/deployment.yaml` (`spec.template.spec.containers[0].image`).
3) Apply manifests:
```bash
kubectl apply -f k8s/
kubectl rollout status deploy/doc-analysis
```
4) Port-forward to test:
```bash
kubectl port-forward svc/doc-analysis 8000:80
```

### APIs (examples)
Health and metrics:
```bash
curl -s http://localhost:8000/health | jq
curl -s http://localhost:8000/metrics | head
```

Analyze PDF (layout + text):
```bash
curl -s -X POST "http://localhost:8000/v1/analyze/pdf" \
  -F "file=@sample.pdf;type=application/pdf" | jq '.num_pages,.pages[0].blocks[0]'
```

Summarize text:
```bash
curl -s -X POST "http://localhost:8000/v1/nlp/summarize" \
  -H 'Content-Type: application/json' \
  -d '{"text":"Meituan built a scalable document analysis system...","max_new_tokens":128}' | jq
```

Extract entities:
```bash
curl -s -X POST "http://localhost:8000/v1/nlp/entities" \
  -H 'Content-Type: application/json' \
  -d '{"text":"Meituan is a company in China."}' | jq
```

### Benchmark
```bash
python tools/benchmark.py sample.pdf
```

### Notes
- First call to NLP endpoints downloads Hugging Face models; internet required on first run.
- Tesseract is included in the Docker image; disabled when `OCR_ENABLE=false`.


