"""
Административные команды для бота
"""
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy.orm import Session
import logging

from src.database import get_db, Category, Product, Order, User, CategoryStatus, ProductStatus, UserType, OrderStatus
from src.services import ProductService, OrderService, UserService, CategoryService
from src.config import ADMIN_USER_ID
from .admin_text_constants import *

logger = logging.getLogger(__name__)

class AdminCommands:
    """Класс для административных команд"""
    
    @staticmethod
    def is_admin(user_id: int) -> bool:
        """Проверить, является ли пользователь администратором"""
        return user_id == ADMIN_USER_ID
    
    @staticmethod
    def check_permission(db: Session, user_id: int, required_type: str) -> bool:
        """Проверить права доступа пользователя"""
        user_type = UserService.get_user_type(db, user_id)
        
        # Иерархия прав: super_admin > admin > moderator > customer
        hierarchy = {
            UserType.CUSTOMER: 0,
            UserType.MODERATOR: 1,
            UserType.ADMIN: 2,
            UserType.SUPER_ADMIN: 3
        }
        
        required_level = hierarchy.get(required_type, 0)
        user_level = hierarchy.get(user_type, 0)
        
        return user_level >= required_level
    
    @staticmethod
    async def add_product_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда добавления товара"""
        user_id = update.effective_user.id
        
        db = next(get_db())
        try:
            if not AdminCommands.check_permission(db, user_id, UserType.ADMIN):
                await update.message.reply_text(NO_PERMISSION_ADMIN)
                return
            
            if not context.args:
                await update.message.reply_text(ADD_PRODUCT_DOCSTRING)
                return
        
            # Парсим аргументы
            args = " ".join(context.args).split("|")
            if len(args) < 5:
                await update.message.reply_text(ADD_PRODUCT_INSUFFICIENT_ARGS)
                return
            
            name = args[0].strip()
            description = args[1].strip() if len(args) > 1 else ""
            price = float(args[2].strip())
            stock_quantity = int(args[3].strip())
            category_id = int(args[4].strip())
            image_url = args[5].strip() if len(args) > 5 else None
            
            db = next(get_db())
            try:
                # Проверяем, существует ли категория
                category = db.query(Category).filter(Category.id == category_id).first()
                if not category:
                    await update.message.reply_text(ADD_PRODUCT_CATEGORY_NOT_FOUND.format(category_id=category_id))
                    return
                
                # Создаем товар
                product = Product(
                    name=name,
                    description=description,
                    price=price,
                    stock_quantity=stock_quantity,
                    category_id=category_id,
                    image_url=image_url
                )
                
                db.add(product)
                db.commit()
                
                await update.message.reply_text(ADD_PRODUCT_SUCCESS.format(name=name))
                
            except Exception as e:
                db.rollback()
                logger.error(f"Ошибка при добавлении товара: {e}")
                await update.message.reply_text("❌ Ошибка при добавлении товара.")
            finally:
                db.close()
                
        except ValueError as e:
            await update.message.reply_text(ERROR_FORMAT)
        except Exception as e:
            logger.error(f"Ошибка в add_product_command: {e}")
            await update.message.reply_text(ADD_PRODUCT_ERROR)
    
    @staticmethod
    async def list_products_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда списка товаров"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        db = next(get_db())
        try:
            products = db.query(Product).filter(Product.status == ProductStatus.ACTIVE).all()
            
            if not products:
                await update.message.reply_text("📦 Товаров пока нет.")
                return
            
            text = "🛍️ Список товаров:\n\n"
            for product in products:
                text += f"ID: {product.id}\n"
                text += f"Название: {product.name}\n"
                text += f"Цена: {product.price:.0f} руб.\n"
                text += f"Остаток: {product.stock_quantity} шт.\n"
                text += f"Категория: {product.category.name}\n"
                text += "---\n"
            
            # Разбиваем на части, если сообщение слишком длинное
            if len(text) > 4000:
                parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка в list_products_command: {e}")
            await update.message.reply_text(LIST_PRODUCTS_ERROR)
        finally:
            db.close()
    
    @staticmethod
    async def delete_product_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда удаления товара"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        if not context.args:
            await update.message.reply_text(DELETE_PRODUCT_DOCSTRING)
            return
        
        try:
            product_id = int(context.args[0])
            
            db = next(get_db())
            try:
                product = db.query(Product).filter(Product.id == product_id).first()
                
                if not product:
                    await update.message.reply_text(DELETE_PRODUCT_NOT_FOUND.format(product_id=product_id))
                    return
                
                # Мягкое удаление - помечаем как неактивный
                product.status = ProductStatus.INACTIVE
                db.commit()
                
                await update.message.reply_text(DELETE_PRODUCT_SUCCESS.format(name=product.name))
                
            except Exception as e:
                db.rollback()
                logger.error(f"Ошибка при удалении товара: {e}")
                await update.message.reply_text(DELETE_PRODUCT_ERROR)
            finally:
                db.close()
                
        except ValueError:
            await update.message.reply_text(DELETE_PRODUCT_NOT_FOUND.format(product_id="неверный"))
        except Exception as e:
            logger.error(f"Ошибка в delete_product_command: {e}")
            await update.message.reply_text("❌ Произошла ошибка при удалении товара.")
    
    @staticmethod
    async def edit_product_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда редактирования товара"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(EDIT_PRODUCT_DOCSTRING)
            return
        
        try:
            product_id = int(context.args[0])
            field = context.args[1].lower()
            value = " ".join(context.args[2:]) if len(context.args) > 2 else ""
            
            db = next(get_db())
            try:
                product = db.query(Product).filter(Product.id == product_id).first()
                
                if not product:
                    await update.message.reply_text(DELETE_PRODUCT_NOT_FOUND.format(product_id=product_id))
                    return
                
                # Обновляем поле
                if field == "name":
                    product.name = value
                elif field == "description":
                    product.description = value
                elif field == "price":
                    product.price = float(value)
                elif field == "stock_quantity":
                    product.stock_quantity = int(value)
                elif field == "category_id":
                    category_id = int(value)
                    category = db.query(Category).filter(Category.id == category_id).first()
                    if not category:
                        await update.message.reply_text(f"❌ Категория с ID {category_id} не найдена.")
                        return
                    product.category_id = category_id
                else:
                    await update.message.reply_text("❌ Неверное поле. Доступные поля: name, description, price, stock_quantity, category_id")
                    return
                
                db.commit()
                await update.message.reply_text(f"✅ Товар '{product.name}' обновлен.")
                
            except ValueError as e:
                await update.message.reply_text("❌ Неверный формат значения.")
            except Exception as e:
                db.rollback()
                logger.error(f"Ошибка при редактировании товара: {e}")
                await update.message.reply_text("❌ Ошибка при редактировании товара.")
            finally:
                db.close()
                
        except ValueError:
            await update.message.reply_text(DELETE_PRODUCT_NOT_FOUND.format(product_id="неверный"))
        except Exception as e:
            logger.error(f"Ошибка в edit_product_command: {e}")
            await update.message.reply_text("❌ Произошла ошибка при редактировании товара.")
    
    @staticmethod
    async def add_category_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда добавления категории"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        if not context.args:
            await update.message.reply_text(ADD_CATEGORY_DOCSTRING)
            return
        
        try:
            name = context.args[0]
            description = " ".join(context.args[1:]) if len(context.args) > 1 else ""
            
            db = next(get_db())
            try:
                # Проверяем, не существует ли уже такая категория
                existing = db.query(Category).filter(Category.name == name).first()
                if existing:
                    await update.message.reply_text(f"❌ Категория '{name}' уже существует.")
                    return
                
                category = Category(name=name, description=description)
                db.add(category)
                db.commit()
                
                await update.message.reply_text(ADD_CATEGORY_SUCCESS.format(name=name))
                
            except Exception as e:
                db.rollback()
                logger.error(f"Ошибка при добавлении категории: {e}")
                await update.message.reply_text(ADD_CATEGORY_ERROR)
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"Ошибка в add_category_command: {e}")
            await update.message.reply_text("❌ Произошла ошибка при добавлении категории.")
    
    @staticmethod
    async def list_categories_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда списка категорий"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        db = next(get_db())
        try:
            categories = db.query(Category).all()
            
            if not categories:
                await update.message.reply_text("📂 Категорий пока нет.")
                return
            
            text = "📂 Список категорий:\n\n"
            for category in categories:
                status_emoji = {
                    CategoryStatus.ACTIVE: "✅ Активна",
                    CategoryStatus.INACTIVE: "❌ Неактивна", 
                    CategoryStatus.ARCHIVED: "📦 Архивирована"
                }.get(category.status, "❓ Неизвестно")
                text += f"ID: {category.id}\n"
                text += f"Название: {category.name}\n"
                text += f"Описание: {category.description or 'Не указано'}\n"
                text += f"Статус: {status_emoji}\n"
                text += "---\n"
            
            await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка в list_categories_command: {e}")
            await update.message.reply_text(LIST_CATEGORIES_ERROR)
        finally:
            db.close()
    
    @staticmethod
    async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда статистики"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        db = next(get_db())
        try:
            # Статистика
            total_orders = db.query(Order).count()
            pending_orders = db.query(Order).filter(Order.status == "pending").count()
            confirmed_orders = db.query(Order).filter(Order.status == "confirmed").count()
            shipped_orders = db.query(Order).filter(Order.status == "shipped").count()
            delivered_orders = db.query(Order).filter(Order.status == "delivered").count()
            cancelled_orders = db.query(Order).filter(Order.status == "cancelled").count()
            
            total_products = db.query(Product).count()
            active_products = db.query(Product).filter(Product.status == ProductStatus.ACTIVE).count()
            
            total_users = db.query(User).count()
            
            # Общая сумма заказов
            total_revenue = db.query(Order).filter(Order.status.in_(["confirmed", "shipped", "delivered"])).all()
            revenue = sum(order.total_amount for order in total_revenue)
            
            text = f"""
📊 Статистика магазина

📦 Заказы:
• Всего: {total_orders}
• Ожидают подтверждения: {pending_orders}
• Подтверждены: {confirmed_orders}
• Отправлены: {shipped_orders}
• Доставлены: {delivered_orders}
• Отменены: {cancelled_orders}

🛍️ Товары:
• Всего: {total_products}
• Активных: {active_products}

👥 Пользователи: {total_users}

💰 Выручка: {revenue:.0f} руб.
            """
            
            await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка в stats_command: {e}")
            await update.message.reply_text(STATS_ERROR)
        finally:
            db.close()
    
    @staticmethod
    async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда рассылки сообщений всем пользователям"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        if not context.args:
            await update.message.reply_text(BROADCAST_DOCSTRING)
            return
        
        message_text = " ".join(context.args)
        
        db = next(get_db())
        try:
            users = db.query(User).all()
            sent_count = 0
            failed_count = 0
            
            for user in users:
                try:
                    await context.bot.send_message(
                        chat_id=user.telegram_id,
                        text=f"📢 Сообщение от администратора:\n\n{message_text}"
                    )
                    sent_count += 1
                except Exception as e:
                    logger.error(f"Ошибка при отправке сообщения пользователю {user.telegram_id}: {e}")
                    failed_count += 1
            
            await update.message.reply_text(BROADCAST_SUCCESS.format(sent_count=sent_count, failed_count=failed_count))
                
        except Exception as e:
            logger.error(f"Ошибка в broadcast_command: {e}")
            await update.message.reply_text("❌ Ошибка при рассылке сообщений.")
        finally:
            db.close()
    
    @staticmethod
    async def set_product_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда изменения статуса товара"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(SET_PRODUCT_STATUS_DOCSTRING)
            return
        
        try:
            product_id = int(context.args[0])
            status = context.args[1].lower()
            
            # Проверяем валидность статуса
            valid_statuses = [ProductStatus.ACTIVE, ProductStatus.INACTIVE, 
                            ProductStatus.OUT_OF_STOCK, ProductStatus.DISCONTINUED]
            
            if status not in valid_statuses:
                await update.message.reply_text(f"❌ Неверный статус. Доступные: {', '.join(valid_statuses)}")
                return
            
            db = next(get_db())
            try:
                success = ProductService.update_product_status(db, product_id, status)
                
                if success:
                    product = db.query(Product).filter(Product.id == product_id).first()
                    await update.message.reply_text(f"✅ Статус товара '{product.name}' изменен на '{status}'")
                else:
                    await update.message.reply_text(f"❌ Товар с ID {product_id} не найден")
                
            except Exception as e:
                logger.error(f"Ошибка при изменении статуса товара: {e}")
                await update.message.reply_text("❌ Ошибка при изменении статуса товара")
            finally:
                db.close()
                
        except ValueError:
            await update.message.reply_text(DELETE_PRODUCT_NOT_FOUND.format(product_id="неверный"))
        except Exception as e:
            logger.error(f"Ошибка в set_product_status_command: {e}")
            await update.message.reply_text("❌ Произошла ошибка при изменении статуса товара")
    
    @staticmethod
    async def set_category_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда изменения статуса категории"""
        user_id = update.effective_user.id
        
        if not AdminCommands.is_admin(user_id):
            await update.message.reply_text(NO_PERMISSION)
            return
        
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(SET_CATEGORY_STATUS_DOCSTRING)
            return
        
        try:
            category_id = int(context.args[0])
            status = context.args[1].lower()
            
            # Проверяем валидность статуса
            valid_statuses = [CategoryStatus.ACTIVE, CategoryStatus.INACTIVE, CategoryStatus.ARCHIVED]
            
            if status not in valid_statuses:
                await update.message.reply_text(f"❌ Неверный статус. Доступные: {', '.join(valid_statuses)}")
                return
            
            db = next(get_db())
            try:
                success = CategoryService.update_category_status(db, category_id, status)
                
                if success:
                    category = db.query(Category).filter(Category.id == category_id).first()
                    await update.message.reply_text(f"✅ Статус категории '{category.name}' изменен на '{status}'")
                else:
                    await update.message.reply_text(f"❌ Категория с ID {category_id} не найдена")
                
            except Exception as e:
                logger.error(f"Ошибка при изменении статуса категории: {e}")
                await update.message.reply_text("❌ Ошибка при изменении статуса категории")
            finally:
                db.close()
                
        except ValueError:
            await update.message.reply_text("❌ Неверный ID категории")
        except Exception as e:
            logger.error(f"Ошибка в set_category_status_command: {e}")
            await update.message.reply_text("❌ Произошла ошибка при изменении статуса категории")
    
    @staticmethod
    async def set_user_type_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда изменения типа пользователя"""
        user_id = update.effective_user.id
        
        db = next(get_db())
        try:
            if not AdminCommands.check_permission(db, user_id, UserType.SUPER_ADMIN):
                await update.message.reply_text(NO_PERMISSION_SUPER_ADMIN)
                return
            
            if not context.args or len(context.args) < 2:
                await update.message.reply_text(SET_USER_TYPE_DOCSTRING)
                return
            
            try:
                target_telegram_id = int(context.args[0])
                user_type = context.args[1].lower()
                
                # Проверяем валидность типа
                valid_types = [UserType.CUSTOMER, UserType.MODERATOR, UserType.ADMIN, UserType.SUPER_ADMIN]
                
                if user_type not in valid_types:
                    await update.message.reply_text(f"❌ Неверный тип пользователя. Доступные: {', '.join(valid_types)}")
                    return
                
                success = UserService.update_user_type(db, target_telegram_id, user_type)
                
                if success:
                    target_user = db.query(User).filter(User.telegram_id == target_telegram_id).first()
                    await update.message.reply_text(f"✅ Тип пользователя '{target_user.first_name}' изменен на '{user_type}'")
                else:
                    await update.message.reply_text(f"❌ Пользователь с ID {target_telegram_id} не найден")
                
            except ValueError:
                await update.message.reply_text("❌ Неверный Telegram ID")
            except Exception as e:
                logger.error(f"Ошибка при изменении типа пользователя: {e}")
                await update.message.reply_text("❌ Ошибка при изменении типа пользователя")
        finally:
            db.close()
    
    @staticmethod
    async def list_users_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда списка пользователей"""
        user_id = update.effective_user.id
        
        db = next(get_db())
        try:
            if not AdminCommands.check_permission(db, user_id, UserType.ADMIN):
                await update.message.reply_text(NO_PERMISSION_ADMIN)
                return
            
            # Получаем тип пользователя для фильтрации
            user_type_filter = context.args[0] if context.args else None
            
            if user_type_filter:
                users = UserService.get_users_by_type(db, user_type_filter)
                if not users:
                    await update.message.reply_text(f"👥 Пользователей с типом '{user_type_filter}' не найдено.")
                    return
            else:
                users = db.query(User).all()
                if not users:
                    await update.message.reply_text("👥 Пользователей пока нет.")
                    return
            
            text = f"👥 Список пользователей{' (' + user_type_filter + ')' if user_type_filter else ''}:\n\n"
            
            for user in users:
                type_emoji = {
                    UserType.CUSTOMER: "👤",
                    UserType.MODERATOR: "🛡️",
                    UserType.ADMIN: "👑",
                    UserType.SUPER_ADMIN: "⭐"
                }.get(user.user_type, "❓")
                
                text += f"{type_emoji} ID: {user.telegram_id}\n"
                text += f"Имя: {user.first_name} {user.last_name or ''}\n"
                text += f"Username: @{user.username or 'не указан'}\n"
                text += f"Тип: {user.user_type}\n"
                text += f"Дата регистрации: {user.created_at.strftime('%d.%m.%Y')}\n"
                text += "---\n"
            
            # Разбиваем на части, если сообщение слишком длинное
            if len(text) > 4000:
                parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
                for part in parts:
                    await update.message.reply_text(part)
            else:
                await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка в list_users_command: {e}")
            await update.message.reply_text(LIST_USERS_ERROR)
        finally:
            db.close()
    
    @staticmethod
    async def my_role_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда показа текущей роли пользователя"""
        user_id = update.effective_user.id
        
        db = next(get_db())
        try:
            user_type = UserService.get_user_type(db, user_id)
            
            type_info = {
                UserType.CUSTOMER: "👤 Покупатель - может просматривать товары и делать заказы",
                UserType.MODERATOR: "🛡️ Модератор - может управлять заказами и просматривать статистику",
                UserType.ADMIN: "👑 Администратор - может управлять товарами, категориями и пользователями",
                UserType.SUPER_ADMIN: "⭐ Супер-администратор - полный доступ ко всем функциям"
            }
            
            text = f"Ваша роль: {type_info.get(user_type, '❓ Неизвестная роль')}"
            
            await update.message.reply_text(text)
                
        except Exception as e:
            logger.error(f"Ошибка в my_role_command: {e}")
            await update.message.reply_text("❌ Ошибка при получении информации о роли.")
        finally:
            db.close()
    
    @staticmethod
    async def set_order_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Изменить статус заказа"""
        user_id = update.effective_user.id
        db = next(get_db())
        
        try:
            if not AdminCommands.check_permission(db, user_id, UserType.ADMIN):
                await update.message.reply_text(NO_PERMISSION_ADMIN)
                return
            
            if len(context.args) < 2:
                await update.message.reply_text(
                    "❌ Неверный формат команды.\n"
                    "Использование: /set_order_status <номер_заказа> <статус>\n"
                    "Доступные статусы: pending, confirmed, shipped, delivered, cancelled"
                )
                return
            
            order_number = context.args[0]
            status = context.args[1].lower()
            
            # Проверяем валидность статуса
            valid_statuses = [OrderStatus.PENDING, OrderStatus.CONFIRMED, 
                            OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.CANCELLED]
            if status not in valid_statuses:
                await update.message.reply_text(
                    f"❌ Неверный статус. Доступные статусы: {', '.join(valid_statuses)}"
                )
                return
            
            # Находим заказ по номеру
            order = db.query(Order).filter(Order.order_number == order_number).first()
            if not order:
                await update.message.reply_text("❌ Заказ с таким номером не найден.")
                return
            
            # Обновляем статус
            success = OrderService.update_order_status(db, order.id, status)
            if success:
                await update.message.reply_text(
                    f"✅ Статус заказа {order_number} изменен на: {status}"
                )
            else:
                await update.message.reply_text("❌ Ошибка при обновлении статуса заказа.")
                
        except Exception as e:
            logger.error(f"Ошибка в set_order_status_command: {e}")
            await update.message.reply_text("❌ Произошла ошибка при изменении статуса заказа.")
        finally:
            db.close()
    
    @staticmethod
    async def list_orders_by_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Список заказов по статусу"""
        user_id = update.effective_user.id
        db = next(get_db())
        
        try:
            if not AdminCommands.check_permission(db, user_id, UserType.MODERATOR):
                await update.message.reply_text("❌ У вас нет прав для выполнения этой команды. Требуется роль модератора или выше.")
                return
            
            status = context.args[0].lower() if context.args else None
            
            if status:
                # Проверяем валидность статуса
                valid_statuses = [OrderStatus.PENDING, OrderStatus.CONFIRMED, 
                                OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.CANCELLED]
                if status not in valid_statuses:
                    await update.message.reply_text(
                        f"❌ Неверный статус. Доступные статусы: {', '.join(valid_statuses)}"
                    )
                    return
                
                orders = OrderService.get_orders_by_status(db, status)
                title = f"📋 Заказы со статусом '{status}'"
            else:
                orders = db.query(Order).all()
                title = "📋 Все заказы"
            
            if not orders:
                await update.message.reply_text("📭 Заказы не найдены.")
                return
            
            message = f"{title}\n\n"
            for order in orders[:10]:  # Показываем первые 10
                user = UserService.get_user_by_telegram_id(db, order.user_id)
                user_name = user.first_name if user else "Неизвестный"
                
                message += (
                    f"🔹 Заказ #{order.order_number}\n"
                    f"👤 Пользователь: {user_name}\n"
                    f"📊 Статус: {order.status}\n"
                    f"💰 Сумма: {order.total_amount} руб.\n"
                    f"📅 Дата: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
                )
            
            if len(orders) > 10:
                message += f"... и еще {len(orders) - 10} заказов"
            
            await update.message.reply_text(message)
            
        except Exception as e:
            logger.error(f"Ошибка в list_orders_by_status_command: {e}")
            await update.message.reply_text("❌ Произошла ошибка при получении списка заказов.")
        finally:
            db.close()
