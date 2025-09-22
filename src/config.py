"""
Конфигурация бота для интернет-магазина
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения")

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///ecommerce_bot.db')

# Admin Configuration
ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', '0'))
SUPER_ADMIN_USER_ID = int(os.getenv('SUPER_ADMIN_USER_ID', '0'))

# Bot Configuration
BOT_NAME = os.getenv('BOT_NAME', 'E-Commerce Bot')
BOT_DESCRIPTION = os.getenv('BOT_DESCRIPTION', 'Telegram bot for online store')

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'bot.log')

# Order Configuration
ORDER_NUMBER_PREFIX = "ORD"
ORDER_NUMBER_LENGTH = 8

# Delivery Options
DELIVERY_OPTIONS = {
    'pickup': 'Самовывоз (бесплатно)',
    'courier': 'Курьерская доставка (300 руб.)',
    'post': 'Почтовая доставка (200 руб.)'
}
