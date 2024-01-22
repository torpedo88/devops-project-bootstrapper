.PHONY: install run test lint docker-build

APP_NAME := {{ project_name }}
IMAGE    := $(APP_NAME):latest

install:
	npm ci

run:
	npm run dev

test:
	npm test

lint:
	npm run lint

docker-build:
	docker build -t $(IMAGE) .

helm-template:
	helm template $(APP_NAME) ./helm

helm-install:
	helm upgrade --install $(APP_NAME) ./helm --namespace {{ namespace }}
