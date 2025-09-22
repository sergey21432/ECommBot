# 🐳 Docker развертывание E-Commerce Bot

Этот документ описывает, как развернуть E-Commerce Telegram Bot с помощью Docker с использованием SQLite базы данных.

## 📋 Предварительные требования

- Docker 20.10+
- Docker Compose 2.0+
- Git

## 🚀 Быстрый старт

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd E-COM
```

### 2. Настройка переменных окружения
```bash
# Копируем пример конфигурации
cp env.example .env

# Редактируем .env файл
nano .env
```

### 3. Запуск контейнеров
```bash
# Собираем и запускаем все сервисы
make build
make up

# Или используем docker-compose напрямую
docker-compose up -d
```

## 🔧 Конфигурация

### Переменные окружения (.env)

```env
# Обязательные
BOT_TOKEN=your_bot_token_here
ADMIN_USER_ID=your_telegram_user_id

# База данных (SQLite)
DATABASE_URL=sqlite:///data/ecommerce_bot.db

# Опциональные
LOG_LEVEL=INFO
```

### Структура сервисов

- **bot** - Основной сервис Telegram бота с SQLite
- **admin** - Админ-панель (опционально)

## 📊 Управление

### Основные команды

```bash
# Запуск
make up

# Остановка
make down

# Просмотр логов
make logs

# Подключение к контейнеру
make shell

# Запуск тестов
make test
```

### Docker Compose команды

```bash
# Запуск всех сервисов
docker-compose up -d

# Запуск только бота
docker-compose up -d bot

# Запуск с админ-панелью
docker-compose --profile admin up -d

# Просмотр логов
docker-compose logs -f bot

# Остановка
docker-compose down
```

## 🗄️ База данных (SQLite)

### Преимущества SQLite

- **Простота развертывания** - не требует отдельного сервера базы данных
- **Легкость резервного копирования** - один файл базы данных
- **Низкое потребление ресурсов** - идеально для небольших проектов
- **Встроенная поддержка** - работает "из коробки" с Python

### Подключение к базе данных

```bash
# Через Docker
docker-compose exec bot sqlite3 /app/data/ecommerce_bot.db

# Или скопировать файл БД на хост
docker cp ecommerce_bot:/app/data/ecommerce_bot.db ./ecommerce_bot.db
sqlite3 ecommerce_bot.db
```

### Резервное копирование

```bash
# Создание резервной копии
make backup

# Восстановление
make restore BACKUP_FILE=backup_20240101_120000.db
```

## 🔍 Мониторинг

### Логи

```bash
# Все сервисы
docker-compose logs

# Только бот
docker-compose logs bot

# Следить за логами в реальном времени
docker-compose logs -f bot
```

### Статус контейнеров

```bash
docker-compose ps
```

## 🛠️ Разработка

### Подключение к контейнеру

```bash
make shell
```

### Запуск тестов

```bash
make test
```

### Пересборка после изменений

```bash
make build
make up
```

## 🚨 Устранение неполадок

### Проблемы с базой данных

```bash
# Перезапуск бота
docker-compose restart bot

# Очистка и пересоздание
docker-compose down -v
docker-compose up -d
```

### Проблемы с ботом

```bash
# Перезапуск бота
docker-compose restart bot

# Просмотр логов
docker-compose logs bot
```

### Очистка системы

```bash
# Остановка и удаление контейнеров
make clean

# Полная очистка Docker
docker system prune -a
```

## 📁 Структура файлов

```
E-COM/
├── Dockerfile              # Образ для бота
├── docker-compose.yml      # Конфигурация сервисов
├── .dockerignore           # Исключения для Docker
├── env.example             # Пример переменных окружения
├── Makefile                # Команды для управления
├── data/                   # Директория для SQLite БД
├── logs/                   # Директория для логов
└── DOCKER.md               # Эта документация
```

## 🔐 Безопасность

- Не коммитьте файл `.env` в репозиторий
- Регулярно обновляйте образы Docker
- Используйте HTTPS для webhook (в продакшене)
- Регулярно создавайте резервные копии SQLite базы данных
- Ограничьте доступ к директории `data/` с базой данных

## 📈 Масштабирование

### Горизонтальное масштабирование

```yaml
# В docker-compose.yml
services:
  bot:
    deploy:
      replicas: 3
```

### Мониторинг производительности

```bash
# Использование ресурсов
docker stats

# Логи производительности
docker-compose logs bot | grep "performance"
```

## 🔄 Миграция с PostgreSQL на SQLite

Если у вас уже есть данные в PostgreSQL, вы можете экспортировать их:

```bash
# Экспорт данных из PostgreSQL
pg_dump -U bot_user -d ecommerce_bot --data-only --inserts > data_export.sql

# Импорт в SQLite (требует дополнительных инструментов)
# Рекомендуется использовать pgloader или аналогичные инструменты
```

## 🆘 Поддержка

При возникновении проблем:

1. Проверьте логи: `make logs`
2. Убедитесь, что все переменные окружения настроены
3. Проверьте статус контейнеров: `docker-compose ps`
4. Проверьте файл базы данных: `ls -la data/`
5. Создайте issue в репозитории
