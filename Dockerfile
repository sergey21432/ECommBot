# Используем официальный Python образ
FROM python:3.13-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости (минимальные для SQLite)
RUN apt-get update && apt-get install -y \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Копируем файлы зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Создаем пользователя для безопасности
RUN useradd --create-home --shell /bin/bash app

# Создаем директории для данных и логов с правильными правами
RUN mkdir -p /app/data /app/logs && \
    chown -R app:app /app

# Копируем исходный код
COPY --chown=app:app . .

USER app

# Открываем порт (если понадобится для веб-интерфейса)
EXPOSE 8000

# Команда по умолчанию
CMD ["python", "run_bot.py"]
