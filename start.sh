#!/bin/bash
# Скрипт для быстрого запуска E-Commerce Bot

echo "🚀 Запуск E-Commerce Bot через Docker..."

# Проверяем наличие .env файла
if [ ! -f .env ]; then
    echo "⚠️  Файл .env не найден. Создаем из примера..."
    cp env.example .env
    echo "📝 Пожалуйста, отредактируйте файл .env с вашими настройками"
    echo "   Особенно важно указать BOT_TOKEN и ADMIN_USER_ID"
    exit 1
fi

# Создаем директории если их нет
mkdir -p data logs

# Запускаем контейнеры
echo "🐳 Запуск Docker контейнеров..."
docker-compose up -d

# Проверяем статус
echo "📊 Статус контейнеров:"
docker-compose ps

echo "✅ Бот запущен!"
echo "📋 Полезные команды:"
echo "   Просмотр логов: docker-compose logs -f bot"
echo "   Остановка: docker-compose down"
echo "   Перезапуск: docker-compose restart bot"
