"""
Обработчики команд и сообщений для Telegram бота
"""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging

from .database import get_db, Order, Product, User
from .services import (
    UserService, CategoryService, ProductService, CartService, OrderService
)
from .keyboards import KeyboardManager
from .config import ADMIN_USER_ID
from .text_constants import *

logger = logging.getLogger(__name__)

class BotMessageHandler:
    """Обработчик сообщений"""
    
    def __init__(self):
        self.keyboard_manager = KeyboardManager()
        self.user_states: Dict[int, str] = {}  # Состояния пользователей
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user = update.effective_user
        db = next(get_db())
        
        try:
            # Создаем или получаем пользователя
            user_obj = UserService.get_or_create_user(
                db, user.id, user.username, user.first_name, user.last_name
            )
            
            welcome_text = WELCOME.format(name=user.first_name)
            
            await update.message.reply_text(
                welcome_text,
                reply_markup=self.keyboard_manager.get_main_menu_keyboard()
            )
            
            # Сброс состояния пользователя
            self.user_states[user.id] = "main_menu"
            
        except Exception as e:
            logger.error(f"Ошибка в start_command: {e}")
            await update.message.reply_text(
ERROR_GENERAL,
                reply_markup=self.keyboard_manager.get_main_menu_keyboard()
            )
        finally:
            db.close()
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        await update.message.reply_text(HELP_TEXT)
    
    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user = update.effective_user
        text = update.message.text
        
        if user.id not in self.user_states:
            self.user_states[user.id] = "main_menu"
        
        current_state = self.user_states[user.id]
        
        if text == CATALOG:
            await self.show_categories(update, context)
        elif text == CART:
            await self.show_cart(update, context)
        elif text == MY_ORDERS:
            await self.show_orders(update, context)
        elif text == ABOUT:
            await self.show_text_with_back(update, context, ABOUT_TEXT)
        elif text == SUPPORT:
            await self.show_text_with_back(update, context, SUPPORT_TEXT)
        elif current_state.startswith("waiting_"):
            await self.handle_contact_input(update, context)
        else:
            await update.message.reply_text(
                USE_MENU_BUTTONS,
                reply_markup=self.keyboard_manager.get_main_menu_keyboard()
            )
    
    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик callback запросов"""
        query = update.callback_query
        await query.answer()
        
        user = update.effective_user
        data = query.data
        
        if data == CB_BACK:
            await update.callback_query.edit_message_text(
                "Используйте кнопки главного меню для навигации.",
                reply_markup=None
            )
        elif data == CB_BACK_TO_CATEGORIES:
            await self.show_categories(update, context)
        elif data == CB_BACK_TO_PRODUCTS:
            await self.show_products(update, context, context.user_data.get('current_category_id'))
        elif data == CB_BACK_TO_CART:
            await self.show_cart(update, context)
        elif data == CB_BACK_TO_ORDERS:
            await self.show_orders(update, context)
        elif data.startswith(CB_CATEGORY_PREFIX):
            category_id = int(data.split("_")[1])
            await self.show_products(update, context, category_id)
        elif data.startswith(CB_PRODUCT_PREFIX):
            product_id = int(data.split("_")[1])
            await self.show_product_detail(update, context, product_id)
        elif data.startswith(CB_ADD_TO_CART_PREFIX):
            product_id = int(data.split("_")[3])
            await self.add_to_cart(update, context, product_id)
        elif data.startswith(CB_PRODUCTS_PAGE_PREFIX):
            parts = data.split("_")
            category_id = int(parts[2])
            page = int(parts[3])
            await self.show_products(update, context, category_id, page)
        elif data.startswith(CB_INCREASE_CART_PREFIX):
            cart_item_id = int(data.split("_")[2])
            await self.update_cart_item(update, context, cart_item_id, "increase")
        elif data.startswith(CB_DECREASE_CART_PREFIX):
            cart_item_id = int(data.split("_")[2])
            await self.update_cart_item(update, context, cart_item_id, "decrease")
        elif data.startswith(CB_REMOVE_CART_PREFIX):
            cart_item_id = int(data.split("_")[2])
            await self.remove_from_cart(update, context, cart_item_id)
        elif data == CB_CLEAR_CART:
            await self.clear_cart(update, context)
        elif data == CB_CHECKOUT:
            await self.start_checkout(update, context)
        elif data.startswith(CB_DELIVERY_PREFIX):
            delivery_method = data.split("_")[1]
            await self.handle_delivery_selection(update, context, delivery_method)
        elif data == CB_CONFIRM_ORDER:
            await self.confirm_order(update, context)
        elif data == CB_CANCEL_ORDER:
            await self.cancel_order(update, context)
        elif data.startswith(CB_ORDER_PREFIX):
            order_id = int(data.split("_")[1])
            await self.show_order_detail(update, context, order_id)
        elif data == CB_ADMIN_PANEL:
            await self.show_admin_panel(update, context)
        elif data.startswith(CB_ADMIN_PREFIX):
            await self.handle_admin_callback(update, context, data)
    
    async def show_main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать главное меню"""
        await update.message.reply_text(
            MAIN_MENU,
            reply_markup=self.keyboard_manager.get_main_menu_keyboard()
        )
    
    async def show_categories(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать категории товаров"""
        db = next(get_db())
        
        try:
            categories = CategoryService.get_active_categories(db)
            
            text = CATEGORIES_EMPTY if not categories else CATEGORIES_TITLE
            keyboard = self.keyboard_manager.get_categories_keyboard(categories)
            
            await (update.callback_query.edit_message_text(text, reply_markup=keyboard) 
                   if update.callback_query 
                   else update.message.reply_text(text, reply_markup=keyboard))
                
        except Exception as e:
            logger.error(f"Ошибка в show_categories: {e}")
            await update.message.reply_text(ERROR_CATEGORIES)
        finally:
            db.close()
    
    async def show_products(self, update: Update, context: ContextTypes.DEFAULT_TYPE, 
                           category_id: int, page: int = 0):
        """Показать товары категории"""
        db = next(get_db())
        
        try:
            category = CategoryService.get_category_by_id(db, category_id)
            if not category:
                await update.callback_query.edit_message_text("Категория не найдена.")
                return
            
            products = ProductService.get_products_by_category(db, category_id)
            context.user_data['current_category_id'] = category_id
            
            text = PRODUCTS_EMPTY.format(category_name=category.name) if not products else PRODUCTS_TITLE.format(category_name=category.name)
            keyboard = self.keyboard_manager.get_products_keyboard(products, category_id, page)
            
            await update.callback_query.edit_message_text(text, reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Ошибка в show_products: {e}")
            await update.callback_query.edit_message_text(ERROR_PRODUCTS)
        finally:
            db.close()
    
    async def show_product_detail(self, update: Update, context: ContextTypes.DEFAULT_TYPE, product_id: int):
        """Показать детальную информацию о товаре"""
        db = next(get_db())
        
        try:
            product = ProductService.get_product_by_id(db, product_id)
            if not product:
                await update.callback_query.edit_message_text("Товар не найден.")
                return
            
            # Проверяем, есть ли товар в корзине пользователя
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            cart = CartService.get_user_cart(db, user_obj.id)
            
            in_cart = False
            if cart:
                for item in cart.items:
                    if item.product_id == product_id:
                        in_cart = True
                        break
            
            in_cart_status = PRODUCT_IN_CART if in_cart else PRODUCT_ADD_TO_CART
            text = PRODUCT_DETAIL.format(
                name=product.name,
                price=product.price,
                stock=product.stock_quantity,
                description=product.description or 'Описание не указано',
                in_cart_status=in_cart_status
            )
            
            keyboard = self.keyboard_manager.get_product_detail_keyboard(product_id, in_cart)
            await update.callback_query.edit_message_text(text, reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Ошибка в show_product_detail: {e}")
            await update.callback_query.edit_message_text(ERROR_PRODUCT)
        finally:
            db.close()
    
    async def add_to_cart(self, update: Update, context: ContextTypes.DEFAULT_TYPE, product_id: int):
        """Добавить товар в корзину"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            
            success = CartService.add_to_cart(db, user_obj.id, product_id)
            
            if success:
                await update.callback_query.answer(PRODUCT_ADDED)
                # Обновляем клавиатуру
                await self.show_product_detail(update, context, product_id)
            else:
                await update.callback_query.answer(PRODUCT_ADD_ERROR)
                
        except Exception as e:
            logger.error(f"Ошибка в add_to_cart: {e}")
            await update.callback_query.answer(ERROR_GENERAL)
        finally:
            db.close()
    
    async def show_cart(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать корзину"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            cart = CartService.get_user_cart(db, user_obj.id)
            
            if not cart or not cart.items:
                text = CART_EMPTY
                cart_items = []
            else:
                text = CART_TITLE + "\n\n"
                total = 0
                
                for item in cart.items:
                    item_total = item.product.price * item.quantity
                    total += item_total
                    text += CART_ITEM.format(
                        name=item.product.name,
                        quantity=item.quantity,
                        price=item.product.price,
                        total=item_total
                    )
                
                text += CART_TOTAL.format(total=total)
                cart_items = cart.items
            keyboard = self.keyboard_manager.get_cart_keyboard(cart_items)
            
            await (update.callback_query.edit_message_text(text, reply_markup=keyboard) 
                   if update.callback_query 
                   else update.message.reply_text(text, reply_markup=keyboard))
                
        except Exception as e:
            logger.error(f"Ошибка в show_cart: {e}")
            await update.message.reply_text(ERROR_CART)
        finally:
            db.close()
    
    async def update_cart_item(self, update: Update, context: ContextTypes.DEFAULT_TYPE, 
                              cart_item_id: int, action: str):
        """Обновить количество товара в корзине"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            
            # Получаем текущее количество
            cart = CartService.get_user_cart(db, user_obj.id)
            if not cart:
                await update.callback_query.answer(CART_NOT_FOUND)
                return
            
            cart_item = None
            for item in cart.items:
                if item.id == cart_item_id:
                    cart_item = item
                    break
            
            if not cart_item:
                await update.callback_query.answer(CART_ITEM_NOT_FOUND)
                return
            
            new_quantity = cart_item.quantity
            if action == "increase":
                new_quantity += 1
            elif action == "decrease":
                new_quantity -= 1
            
            success = CartService.update_cart_item_quantity(db, user_obj.id, cart_item_id, new_quantity)
            
            if success:
                await update.callback_query.answer(CART_UPDATED)
                await self.show_cart(update, context)
            else:
                await update.callback_query.answer(CART_UPDATE_ERROR)
                
        except Exception as e:
            logger.error(f"Ошибка в update_cart_item: {e}")
            await update.callback_query.answer(ERROR_GENERAL)
        finally:
            db.close()
    
    async def remove_from_cart(self, update: Update, context: ContextTypes.DEFAULT_TYPE, cart_item_id: int):
        """Удалить товар из корзины"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            
            success = CartService.remove_from_cart(db, user_obj.id, cart_item_id)
            
            if success:
                await update.callback_query.answer(CART_ITEM_REMOVED)
                await self.show_cart(update, context)
            else:
                await update.callback_query.answer(CART_ITEM_REMOVE_ERROR)
                
        except Exception as e:
            logger.error(f"Ошибка в remove_from_cart: {e}")
            await update.callback_query.answer(ERROR_GENERAL)
        finally:
            db.close()
    
    async def clear_cart(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Очистить корзину"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            
            success = CartService.clear_cart(db, user_obj.id)
            
            if success:
                await update.callback_query.answer(CART_CLEARED)
                await self.show_cart(update, context)
            else:
                await update.callback_query.answer(CART_CLEAR_ERROR)
                
        except Exception as e:
            logger.error(f"Ошибка в clear_cart: {e}")
            await update.callback_query.answer(ERROR_GENERAL)
        finally:
            db.close()
    
    async def start_checkout(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начать оформление заказа"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            cart = CartService.get_user_cart(db, user_obj.id)
            
            if not cart or not cart.items:
                await update.callback_query.answer(CART_EMPTY_ERROR)
                return
            
            text = CHECKOUT_DELIVERY
            keyboard = self.keyboard_manager.get_delivery_method_keyboard()
            
            await update.callback_query.edit_message_text(text, reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Ошибка в start_checkout: {e}")
            await update.callback_query.edit_message_text(ERROR_CHECKOUT)
        finally:
            db.close()
    
    async def handle_delivery_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, delivery_method: str):
        """Обработать выбор способа доставки"""
        context.user_data['delivery_method'] = delivery_method
        
        # Устанавливаем состояние ожидания контактных данных
        user_id = update.effective_user.id
        self.user_states[user_id] = f"waiting_contact_{delivery_method}"
        
        text = CHECKOUT_CONTACT_NAME        
        await update.callback_query.edit_message_text(text)
    
    async def handle_contact_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработать ввод контактных данных"""
        user_id = update.effective_user.id
        current_state = self.user_states[user_id]
        text = update.message.text
        
        # Проверяем состояние ожидания имени
        if current_state == f"waiting_contact_{context.user_data.get('delivery_method')}":
            context.user_data['customer_name'] = text
            self.user_states[user_id] = f"waiting_phone_{context.user_data.get('delivery_method')}"
            await update.message.reply_text(CHECKOUT_CONTACT_PHONE)
        
        # Проверяем состояние ожидания телефона
        elif current_state == f"waiting_phone_{context.user_data.get('delivery_method')}":
            context.user_data['customer_phone'] = text
            
            delivery_method = context.user_data.get('delivery_method')
            if delivery_method in ['courier', 'post']:
                self.user_states[user_id] = f"waiting_address_{delivery_method}"
                await update.message.reply_text(CHECKOUT_CONTACT_ADDRESS)
            else:
                await self.show_order_confirmation(update, context)
        
        # Проверяем состояние ожидания адреса
        elif current_state == f"waiting_address_{context.user_data.get('delivery_method')}":
            context.user_data['delivery_address'] = text
            await self.show_order_confirmation(update, context)
    
    async def show_order_confirmation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать подтверждение заказа"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            cart = CartService.get_user_cart(db, user_obj.id)
            
            if not cart or not cart.items:
                await update.message.reply_text(CART_EMPTY_ERROR)
                return
            
            delivery_method = context.user_data.get('delivery_method')
            delivery_text = {
                'pickup': DELIVERY_PICKUP,
                'courier': DELIVERY_COURIER,
                'post': DELIVERY_POST
                }.get(delivery_method, 'Не указан')
            
            # Рассчитываем общую стоимость
            total = CartService.get_cart_total(db, user_obj.id)
            if delivery_method == 'courier':
                total += 300
            elif delivery_method == 'post':
                total += 200
            
            # Формируем список товаров
            products_text = ""
            for item in cart.items:
                products_text += f"• {item.product.name} - {item.quantity} шт. × {item.product.price:.0f} руб.\n"
            
            # Формируем адрес
            address_text = f"📍 Адрес: {context.user_data['delivery_address']}\n" if context.user_data.get('delivery_address') else ""
            
            text = ORDER_CONFIRMATION.format(
                customer_name=context.user_data.get('customer_name'),
                customer_phone=context.user_data.get('customer_phone'),
                delivery_text=delivery_text,
                address=address_text,
                products=products_text,
                total=total
            )
            
            keyboard = self.keyboard_manager.get_confirm_order_keyboard()
            await update.message.reply_text(text, reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Ошибка в show_order_confirmation: {e}")
            await update.message.reply_text(ERROR_CHECKOUT)
        finally:
            db.close()
    
    async def confirm_order(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Подтвердить заказ"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            
            # Логируем данные для отладки
            logger.info(f"Данные заказа для пользователя {user_id}:")
            logger.info(f"  delivery_method: {context.user_data.get('delivery_method')}")
            logger.info(f"  delivery_address: {context.user_data.get('delivery_address')}")
            logger.info(f"  customer_name: {context.user_data.get('customer_name')}")
            logger.info(f"  customer_phone: {context.user_data.get('customer_phone')}")
            
            order = OrderService.create_order(
                db, user_obj.id,
                context.user_data.get('delivery_method'),
                context.user_data.get('delivery_address', ''),
                context.user_data.get('customer_name'),
                context.user_data.get('customer_phone')
            )
            
            if order:
                # Очищаем временные данные
                context.user_data.clear()
                
                # Сбрасываем состояние пользователя
                self.user_states[user_id] = "main_menu"
                
                text = ORDER_SUCCESS.format(
                    order_number=order.order_number,
                    amount=order.total_amount
                )
                
                keyboard = self.keyboard_manager.get_back_keyboard()
                
                await update.callback_query.edit_message_text(text, reply_markup=keyboard)
            else:
                await update.callback_query.edit_message_text(ERROR_ORDER_CREATE)
                
        except Exception as e:
            logger.error(f"Ошибка в confirm_order: {e}")
            await update.callback_query.edit_message_text(ERROR_ORDER_CREATE)
        finally:
            db.close()
    
    async def cancel_order(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отменить оформление заказа"""
        # Очищаем временные данные
        user_id = update.effective_user.id
        context.user_data.clear()
        self.user_states[user_id] = "main_menu"
        
        await update.callback_query.edit_message_text(
ORDER_CANCELLED,
            reply_markup=self.keyboard_manager.get_main_menu_keyboard()
        )
    
    async def show_orders(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать заказы пользователя"""
        db = next(get_db())
        
        try:
            user_id = update.effective_user.id
            user_obj = UserService.get_or_create_user(db, user_id)
            orders = OrderService.get_user_orders(db, user_obj.id)
            
            text = ORDERS_EMPTY if not orders else ORDERS_TITLE
            keyboard = self.keyboard_manager.get_orders_keyboard(orders)
            
            await (update.callback_query.edit_message_text(text, reply_markup=keyboard) 
                   if update.callback_query 
                   else update.message.reply_text(text, reply_markup=keyboard))
                
        except Exception as e:
            logger.error(f"Ошибка в show_orders: {e}")
            await update.message.reply_text(ERROR_ORDERS)
        finally:
            db.close()
    
    async def show_order_detail(self, update: Update, context: ContextTypes.DEFAULT_TYPE, order_id: int):
        """Показать детальную информацию о заказе"""
        db = next(get_db())
        
        try:
            order = OrderService.get_order_by_id(db, order_id)
            if not order:
                await update.callback_query.edit_message_text(NOT_FOUND)
                return
            
            status_text = {
                "pending": ORDER_PENDING,
                "confirmed": ORDER_CONFIRMED,
                "shipped": ORDER_SHIPPED,
                "delivered": ORDER_DELIVERED,
                "cancelled": ORDER_CANCELLED            }.get(order.status, UNKNOWN_STATUS)
            
            text = f"""
📋 Заказ #{order.order_number}

📅 Дата: {order.created_at.strftime('%d.%m.%Y %H:%M')}
📊 Статус: {status_text}
💰 Сумма: {order.total_amount:.0f} руб.

👤 Получатель: {order.customer_name}
📞 Телефон: {order.customer_phone}
            """
            
            if order.delivery_address:
                text += f"📍 Адрес: {order.delivery_address}\n"
            
            text += "\n🛒 Товары:\n"
            for item in order.items:
                text += f"• {item.product.name} - {item.quantity} шт. × {item.price:.0f} руб.\n"
            
            keyboard = self.keyboard_manager.get_order_detail_keyboard(order_id)
            await update.callback_query.edit_message_text(text, reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Ошибка в show_order_detail: {e}")
            await update.callback_query.edit_message_text(ERROR_ORDER)
        finally:
            db.close()
    
    async def show_text_with_back(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Показать текст с кнопкой 'Назад'"""
        keyboard = self.keyboard_manager.get_back_keyboard()
        
        await (update.callback_query.edit_message_text(text, reply_markup=keyboard) 
               if update.callback_query 
               else update.message.reply_text(text, reply_markup=keyboard))
    
    
    async def show_admin_panel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать административную панель"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_USER_ID:
            await update.message.reply_text(ADMIN_NO_ACCESS)
            return
        
        text = f"""
{CB_ADMIN_PANEL}

Выберите действие:
        """
        
        keyboard = self.keyboard_manager.get_admin_keyboard()
        await update.message.reply_text(text, reply_markup=keyboard)
    
    async def handle_admin_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработать callback запросы администратора"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_USER_ID:
            await update.callback_query.answer(ADMIN_NO_RIGHTS)
            return
        
        if data == "admin_stats":
            await self.show_admin_stats(update, context)
        elif data == "admin_orders":
            await self.show_admin_orders(update, context)
        elif data == "admin_add_product":
            await self.show_text_with_admin_back(update, context, ADMIN_ADD_PRODUCT_FORM)
        elif data == "admin_products":
            await self.show_text_with_admin_back(update, context, ADMIN_PRODUCTS_MANAGEMENT)
        elif data.startswith("admin_order_"):
            order_id = int(data.split("_")[2])
            await self.show_admin_order_detail(update, context, order_id)
        elif data.startswith("status_"):
            parts = data.split("_")
            action = parts[1]
            order_id = int(parts[2])
            await self.update_order_status(update, context, order_id, action)
    
    async def show_admin_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать статистику для администратора"""
        db = next(get_db())
        
        try:
            # Простая статистика
            total_orders = db.query(Order).count()
            pending_orders = db.query(Order).filter(Order.status == "pending").count()
            total_products = db.query(Product).count()
            total_users = db.query(User).count()
            
            text = ADMIN_STATS_TITLE.format(
                total_orders=total_orders,
                pending_orders=pending_orders,
                total_products=total_products,
                total_users=total_users
            )
            
            await self.show_text_with_admin_back(update, context, text)
            
        except Exception as e:
            logger.error(f"Ошибка в show_admin_stats: {e}")
            await update.callback_query.edit_message_text("Ошибка при загрузке статистики.")
        finally:
            db.close()
    
    async def show_admin_orders(self, update: Update, context: ContextTypes.DEFAULT_TYPE, page: int = 0):
        """Показать заказы для администратора"""
        db = next(get_db())
        
        try:
            orders = OrderService.get_all_orders(db)
            
            text = ADMIN_ORDERS_EMPTY if not orders else ADMIN_ORDERS_TITLE
            keyboard = self.keyboard_manager.get_admin_orders_keyboard(orders, page)
            
            await update.callback_query.edit_message_text(text, reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Ошибка в show_admin_orders: {e}")
            await update.callback_query.edit_message_text("Ошибка при загрузке заказов.")
        finally:
            db.close()
    
    async def show_admin_order_detail(self, update: Update, context: ContextTypes.DEFAULT_TYPE, order_id: int):
        """Показать детальную информацию о заказе для администратора"""
        db = next(get_db())
        
        try:
            order = db.query(Order).filter(Order.id == order_id).first()
            if not order:
                await update.callback_query.edit_message_text("Заказ не найден.")
                return
            
            status_text = {
                "pending": "⏳ Ожидает подтверждения",
                "confirmed": "✅ Подтвержден",
                "shipped": "🚚 Отправлен",
                "delivered": "📦 Доставлен",
                "cancelled": "❌ Отменен"
            }.get(order.status, "❓ Неизвестный статус")
            
            text = f"""
📋 Заказ #{order.order_number}

📅 Дата: {order.created_at.strftime('%d.%m.%Y %H:%M')}
📊 Статус: {status_text}
💰 Сумма: {order.total_amount:.0f} руб.

👤 Получатель: {order.customer_name}
📞 Телефон: {order.customer_phone}
            """
            
            if order.delivery_address:
                text += f"📍 Адрес: {order.delivery_address}\n"
            
            text += "\n🛒 Товары:\n"
            for item in order.items:
                text += f"• {item.product.name} - {item.quantity} шт. × {item.price:.0f} руб.\n"
            
            keyboard = self.keyboard_manager.get_order_status_keyboard(order_id)
            await update.callback_query.edit_message_text(text, reply_markup=keyboard)
            
        except Exception as e:
            logger.error(f"Ошибка в show_admin_order_detail: {e}")
            await update.callback_query.edit_message_text("Ошибка при загрузке заказа.")
        finally:
            db.close()
    
    async def update_order_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE, 
                                 order_id: int, status: str):
        """Обновить статус заказа"""
        db = next(get_db())
        
        try:
            status_mapping = {
                "confirm": "confirmed",
                "ship": "shipped",
                "deliver": "delivered",
                "cancel": "cancelled"
            }
            
            new_status = status_mapping.get(status)
            if not new_status:
                await update.callback_query.answer("❌ Неверный статус")
                return
            
            success = OrderService.update_order_status(db, order_id, new_status)
            
            if success:
                await update.callback_query.answer("✅ Статус обновлен")
                await self.show_admin_order_detail(update, context, order_id)
            else:
                await update.callback_query.answer("❌ Ошибка при обновлении статуса")
                
        except Exception as e:
            logger.error(f"Ошибка в update_order_status: {e}")
            await update.callback_query.answer("❌ Произошла ошибка")
        finally:
            db.close()
    
    async def show_text_with_admin_back(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Показать текст с кнопкой 'Админ панель'"""
        keyboard = self.keyboard_manager.get_admin_back_keyboard()
        
        await update.callback_query.edit_message_text(text, reply_markup=keyboard)
    
