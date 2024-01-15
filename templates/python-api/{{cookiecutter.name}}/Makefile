.PHONY: run test lint docker-build

APP_NAME := {{ project_name }}
IMAGE    := $(APP_NAME):latest

run:
	uvicorn main:app --reload --port {{ port }}

test:
	pytest -v --cov=.

lint:
	ruff check .
	mypy .

docker-build:
	docker build -t $(IMAGE) .

helm-template:
	helm template $(APP_NAME) ./helm

helm-install:
	helm upgrade --install $(APP_NAME) ./helm --namespace {{ namespace }}
