"""
Основной файл Telegram бота для интернет-магазина
"""
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from loguru import logger

from .config import BOT_TOKEN, LOG_LEVEL, LOG_FILE
from .database import init_database
from .handlers import BotMessageHandler
from admin.admin_commands import AdminCommands

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, LOG_LEVEL.upper())
)

# Настройка loguru
logger.add(LOG_FILE, rotation="1 day", retention="30 days", level=LOG_LEVEL.upper())

class ECommerceBot:
    """Основной класс бота для интернет-магазина"""
    
    def __init__(self):
        self.application = Application.builder().token(BOT_TOKEN).build()
        self.message_handler = BotMessageHandler()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков команд и сообщений"""
        
        # Обработчики команд
        self.application.add_handler(CommandHandler("start", self.message_handler.start_command))
        self.application.add_handler(CommandHandler("help", self.message_handler.help_command))
        
        # Административные команды
        self.application.add_handler(CommandHandler("add_product", AdminCommands.add_product_command))
        self.application.add_handler(CommandHandler("list_products", AdminCommands.list_products_command))
        self.application.add_handler(CommandHandler("delete_product", AdminCommands.delete_product_command))
        self.application.add_handler(CommandHandler("edit_product", AdminCommands.edit_product_command))
        self.application.add_handler(CommandHandler("add_category", AdminCommands.add_category_command))
        self.application.add_handler(CommandHandler("list_categories", AdminCommands.list_categories_command))
        self.application.add_handler(CommandHandler("stats", AdminCommands.stats_command))
        self.application.add_handler(CommandHandler("broadcast", AdminCommands.broadcast_command))
        self.application.add_handler(CommandHandler("set_product_status", AdminCommands.set_product_status_command))
        self.application.add_handler(CommandHandler("set_category_status", AdminCommands.set_category_status_command))
        self.application.add_handler(CommandHandler("set_user_type", AdminCommands.set_user_type_command))
        self.application.add_handler(CommandHandler("list_users", AdminCommands.list_users_command))
        self.application.add_handler(CommandHandler("my_role", AdminCommands.my_role_command))
        self.application.add_handler(CommandHandler("set_order_status", AdminCommands.set_order_status_command))
        self.application.add_handler(CommandHandler("list_orders_by_status", AdminCommands.list_orders_by_status_command))
        
        # Обработчик callback запросов (inline кнопки)
        self.application.add_handler(CallbackQueryHandler(self.message_handler.handle_callback_query))
        
        # Обработчик текстовых сообщений
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.message_handler.handle_text_message))
        
        # Обработчик ошибок
        self.application.add_error_handler(self.error_handler)
    
    async def error_handler(self, update: Update, context):
        """Обработчик ошибок"""
        logger.error(f"Ошибка при обработке обновления: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "Произошла ошибка. Попробуйте позже или обратитесь в поддержку."
            )
    
    async def post_init(self, application):
        """Выполняется после инициализации бота"""
        logger.info("Бот инициализирован и готов к работе")
        
        # Инициализация базы данных
        try:
            init_database()
            logger.info("База данных инициализирована")
        except Exception as e:
            logger.error(f"Ошибка при инициализации базы данных: {e}")
    
    def run(self):
        """Запуск бота"""
        logger.info("Запуск бота...")
        
        # Добавляем post_init обработчик
        self.application.post_init = self.post_init
        
        # Запускаем бота
        self.application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )

def main():
    """Главная функция"""
    try:
        bot = ECommerceBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")

if __name__ == "__main__":
    main()
