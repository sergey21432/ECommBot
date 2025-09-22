# 🚀 Быстрый старт E-Commerce Bot

## 📋 Предварительные требования

- Docker и Docker Compose установлены
- Telegram Bot Token (получить у @BotFather)
- Ваш Telegram User ID

## ⚡ Запуск за 3 шага

### 1. Настройка
```bash
# Клонируйте репозиторий
git clone <your-repo-url>
cd E-COM

# Скопируйте файл конфигурации
cp env.example .env
```

### 2. Конфигурация
Отредактируйте файл `.env`:
```env
BOT_TOKEN=your_bot_token_here
ADMIN_USER_ID=your_telegram_user_id
```

### 3. Запуск

**На Windows:**
```cmd
start.bat
```

**На Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

**Или вручную:**
```bash
docker-compose up -d
```

## 🔍 Проверка работы

```bash
# Просмотр логов
docker-compose logs -f bot

# Статус контейнеров
docker-compose ps
```

## 🛠️ Полезные команды

```bash
# Остановка
docker-compose down

# Перезапуск
docker-compose restart bot

# Подключение к контейнеру
docker-compose exec bot bash

# Резервная копия БД
make backup
```

## 📁 Структура проекта

```
E-COM/
├── src/                    # Исходный код бота
├── admin/                  # Админ-панель
├── data/                   # SQLite база данных
├── logs/                   # Логи
├── docker-compose.yml      # Docker конфигурация
├── Dockerfile              # Образ бота
├── .env                    # Переменные окружения
└── start.sh/start.bat      # Скрипты запуска
```

## 🆘 Проблемы?

1. **Бот не запускается** - проверьте `.env` файл
2. **Ошибки в логах** - `docker-compose logs bot`
3. **Проблемы с БД** - проверьте права на папку `data/`

## 📚 Подробная документация

См. [DOCKER.md](DOCKER.md) для полной документации по Docker развертыванию.
