.PHONY: help deploy dry-run check setup status

help:  ## Show this help message
	@echo "Beehive deployment commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup:  ## Install Python dependencies
	pip install -r requirements.txt

check:  ## Check if .env file exists
	@test -f .env || (echo "Error: .env file not found. Copy .env.example to .env and configure." && exit 1)

dry-run: check  ## Run deployment in dry-run mode (no changes)
	pyinfra inventory.py deploy.py --dry

deploy: check  ## Deploy banner to Raspberry Pi
	pyinfra inventory.py deploy.py

status:  ## Check deployment status
	pyinfra inventory.py exec -- /usr/local/bin/banner.py
