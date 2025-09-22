# Makefile для E-Commerce Bot

.PHONY: help build up down logs shell test clean

# Показать справку
help:
	@echo "Доступные команды:"
	@echo "  build     - Собрать Docker образы"
	@echo "  up        - Запустить контейнеры"
	@echo "  down      - Остановить контейнеры"
	@echo "  logs      - Показать логи"
	@echo "  shell     - Подключиться к контейнеру бота"
	@echo "  test      - Запустить тесты"
	@echo "  clean     - Очистить контейнеры и образы"

# Собрать образы
build:
	docker-compose build

# Запустить контейнеры
up:
	docker-compose up -d

# Остановить контейнеры
down:
	docker-compose down

# Показать логи
logs:
	docker-compose logs -f bot

# Подключиться к контейнеру бота
shell:
	docker-compose exec bot bash

# Запустить тесты
test:
	docker-compose exec bot python -m pytest tests/

# Очистить контейнеры и образы
clean:
	docker-compose down -v
	docker system prune -f

# Создать резервную копию базы данных SQLite
backup:
	docker-compose exec bot cp /app/data/ecommerce_bot.db /app/data/backup_$(shell date +%Y%m%d_%H%M%S).db

# Восстановить базу данных из резервной копии
restore:
	docker-compose exec bot cp /app/data/$(BACKUP_FILE) /app/data/ecommerce_bot.db
