.PHONY: help test lint format run site clean

PYTHON ?= python3

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-8s %s\n", $$1, $$2}'

test:  ## Run unit tests
	$(PYTHON) -m unittest discover -s tests -v

lint:  ## Lint with ruff (pip install ruff)
	ruff check .

format:  ## Format with ruff
	ruff format .

run:  ## Run the sample batch through the model
	$(PYTHON) models/copra_unit_economics.py --input examples/sample_batch.json

site:  ## Rebuild the landing page from the research data
	$(PYTHON) scripts/build_site.py --force

clean:  ## Remove Python caches
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
