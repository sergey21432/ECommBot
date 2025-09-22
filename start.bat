@echo off
REM Скрипт для быстрого запуска E-Commerce Bot на Windows

echo 🚀 Запуск E-Commerce Bot через Docker...

REM Проверяем наличие .env файла
if not exist .env (
    echo ⚠️  Файл .env не найден. Создаем из примера...
    copy env.example .env
    echo 📝 Пожалуйста, отредактируйте файл .env с вашими настройками
    echo    Особенно важно указать BOT_TOKEN и ADMIN_USER_ID
    pause
    exit /b 1
)

REM Создаем директории если их нет
if not exist data mkdir data
if not exist logs mkdir logs

REM Запускаем контейнеры
echo 🐳 Запуск Docker контейнеров...
docker-compose up -d

REM Проверяем статус
echo 📊 Статус контейнеров:
docker-compose ps

echo ✅ Бот запущен!
echo 📋 Полезные команды:
echo    Просмотр логов: docker-compose logs -f bot
echo    Остановка: docker-compose down
echo    Перезапуск: docker-compose restart bot

pause
