import argparse
import os
import time

import httpx


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("pdf", help="Path to a PDF file")
	parser.add_argument("--url", default="http://localhost:8000/v1/analyze/pdf")
	args = parser.parse_args()

	with open(args.pdf, "rb") as f:
		pdf_bytes = f.read()

	N = int(os.environ.get("N", 10))
	latencies = []
	with httpx.Client(timeout=60.0) as client:
		for i in range(N):
			start = time.perf_counter()
			files = {"file": ("sample.pdf", pdf_bytes, "application/pdf")}
			r = client.post(args.url, files=files)
			r.raise_for_status()
			lat = (time.perf_counter() - start) * 1000
			latencies.append(lat)
			print(f"{i+1}/{N} {lat:.1f} ms")

	print(f"min={min(latencies):.1f}ms p50={sorted(latencies)[N//2]:.1f}ms avg={sum(latencies)/N:.1f}ms max={max(latencies):.1f}ms")


if __name__ == "__main__":
	main()


