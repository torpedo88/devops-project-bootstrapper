.PHONY: build run test lint docker-build docker-push

APP_NAME := {{ project_name }}
IMAGE    := $(APP_NAME):latest

build:
	go build -o bin/$(APP_NAME) .

run: build
	./bin/$(APP_NAME)

test:
	go test -v -race -cover ./...

lint:
	golangci-lint run ./...

docker-build:
	docker build -t $(IMAGE) .

docker-push: docker-build
	docker push $(IMAGE)

helm-template:
	helm template $(APP_NAME) ./helm

helm-install:
	helm upgrade --install $(APP_NAME) ./helm --namespace {{ namespace }}
