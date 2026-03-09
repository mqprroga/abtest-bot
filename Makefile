.PHONY: help build up down logs clean

help:
	@echo "Available commands:"
	@echo "  make build  - Build all containers"
	@echo "  make up     - Start all services"
	@echo "  make down   - Stop all services"
	@echo "  make logs   - Show logs"
	@echo "  make clean  - Clean up containers and volumes"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	docker-compose down -v
	docker system prune -f