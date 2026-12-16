.PHONY: up down logs build test fe-dev be-dev

up:
	docker compose -f docker/docker-compose.yml up -d --build

down:
	docker compose -f docker/docker-compose.yml down

logs:
	docker compose -f docker/docker-compose.yml logs -f

build:
	docker compose -f docker/docker-compose.yml build

test:
	cd backend && pytest -v

fe-dev:
	cd frontend && npm install && npm run dev

be-dev:
	cd backend && uvicorn app.main:app --reload
