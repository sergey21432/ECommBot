"""
Клавиатуры для Telegram бота
"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from typing import List, Optional
from .config import DELIVERY_OPTIONS
from .text_constants import *

class KeyboardManager:
    """Менеджер клавиатур для бота"""
    
    @staticmethod
    def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
        """Главное меню"""
        keyboard = [
            [KeyboardButton(CATALOG), KeyboardButton(CART)],
            [KeyboardButton(MY_ORDERS), KeyboardButton(ABOUT)],
            [KeyboardButton(SUPPORT)]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)
    
    @staticmethod
    def get_categories_keyboard(categories: List) -> InlineKeyboardMarkup:
        """Клавиатура с категориями"""
        keyboard = []
        for category in categories:
            keyboard.append([InlineKeyboardButton(
                category.name, 
                callback_data=f"{CB_CATEGORY_PREFIX}{category.id}"
            )])
        keyboard.append([InlineKeyboardButton(BACK, callback_data=CB_BACK)])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_products_keyboard(products: List, category_id: int, page: int = 0, 
                             products_per_page: int = 5) -> InlineKeyboardMarkup:
        """Клавиатура с товарами"""
        keyboard = []
        
        # Показываем товары для текущей страницы
        start_idx = page * products_per_page
        end_idx = start_idx + products_per_page
        page_products = products[start_idx:end_idx]
        
        for product in page_products:
            keyboard.append([InlineKeyboardButton(
                f"{product.name} - {product.price:.0f} руб.",
                callback_data=f"{CB_PRODUCT_PREFIX}{product.id}"
            )])
        
        # Навигация по страницам
        navigation_buttons = []
        if page > 0:
            navigation_buttons.append(InlineKeyboardButton(
                "◀️", callback_data=f"{CB_PRODUCTS_PAGE_PREFIX}{category_id}_{page-1}"
            ))
        
        if end_idx < len(products):
            navigation_buttons.append(InlineKeyboardButton(
                "▶️", callback_data=f"{CB_PRODUCTS_PAGE_PREFIX}{category_id}_{page+1}"
            ))
        
        if navigation_buttons:
            keyboard.append(navigation_buttons)
        
        keyboard.append([InlineKeyboardButton(BACK_TO_CATEGORIES, callback_data=CB_BACK_TO_CATEGORIES)])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_product_detail_keyboard(product_id: int, in_cart: bool = False) -> InlineKeyboardMarkup:
        """Клавиатура для детальной информации о товаре"""
        keyboard = []
        
        if not in_cart:
            keyboard.append([InlineKeyboardButton(
                ADD_TO_CART, 
                callback_data=f"{CB_ADD_TO_CART_PREFIX}{product_id}"
            )])
        else:
            keyboard.append([InlineKeyboardButton(
                "✅ В корзине", 
                callback_data=f"already_in_cart_{product_id}"
            )])
        
        keyboard.append([InlineKeyboardButton(BACK, callback_data=CB_BACK_TO_PRODUCTS)])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_cart_keyboard(cart_items: List) -> InlineKeyboardMarkup:
        """Клавиатура корзины"""
        keyboard = []
        
        for item in cart_items:
            keyboard.append([
                InlineKeyboardButton(
                    f"{DECREASE} {item.product.name[:20]}...", 
                    callback_data=f"{CB_DECREASE_CART_PREFIX}{item.id}"
                ),
                InlineKeyboardButton(
                    f"{item.quantity}", 
                    callback_data=f"cart_item_info_{item.id}"
                ),
                InlineKeyboardButton(
                    INCREASE, 
                    callback_data=f"{CB_INCREASE_CART_PREFIX}{item.id}"
                )
            ])
            keyboard.append([InlineKeyboardButton(
                f"{REMOVE} {item.product.name[:15]}...", 
                callback_data=f"{CB_REMOVE_CART_PREFIX}{item.id}"
            )])
        
        if cart_items:
            keyboard.append([InlineKeyboardButton(
                CHECKOUT, 
                callback_data=CB_CHECKOUT
            )])
            keyboard.append([InlineKeyboardButton(
                CLEAR_CART, 
                callback_data=CB_CLEAR_CART
            )])
        
        keyboard.append([InlineKeyboardButton(BACK, callback_data=CB_BACK)])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_delivery_method_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура выбора способа доставки"""
        keyboard = []
        for method, description in DELIVERY_OPTIONS.items():
            keyboard.append([InlineKeyboardButton(
                description, 
                callback_data=f"{CB_DELIVERY_PREFIX}{method}"
            )])
        keyboard.append([InlineKeyboardButton(BACK_TO_CART, callback_data=CB_BACK_TO_CART)])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_confirm_order_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура подтверждения заказа"""
        keyboard = [
            [InlineKeyboardButton(CONFIRM_ORDER, callback_data=CB_CONFIRM_ORDER)],
            [InlineKeyboardButton(CANCEL_ORDER, callback_data=CB_CANCEL_ORDER)]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_orders_keyboard(orders: List) -> InlineKeyboardMarkup:
        """Клавиатура с заказами пользователя"""
        keyboard = []
        for order in orders:
            status_emoji = {
                "pending": "⏳",
                "confirmed": "✅",
                "shipped": "🚚",
                "delivered": "📦",
                "cancelled": "❌"
            }.get(order.status, "❓")
            
            keyboard.append([InlineKeyboardButton(
                f"{status_emoji} {order.order_number} - {order.total_amount:.0f} руб.",
                callback_data=f"{CB_ORDER_PREFIX}{order.id}"
            )])
        
        keyboard.append([InlineKeyboardButton(BACK, callback_data=CB_BACK)])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_order_detail_keyboard(order_id: int) -> InlineKeyboardMarkup:
        """Клавиатура для детальной информации о заказе"""
        keyboard = [
            [InlineKeyboardButton(BACK_TO_ORDERS, callback_data=CB_BACK_TO_ORDERS)]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_admin_keyboard() -> InlineKeyboardMarkup:
        """Административная клавиатура"""
        keyboard = [
            [InlineKeyboardButton(ADMIN_STATS, callback_data="admin_stats")],
            [InlineKeyboardButton(ADMIN_ORDERS, callback_data="admin_orders")],
            [InlineKeyboardButton(ADMIN_ADD_PRODUCT, callback_data="admin_add_product")],
            [InlineKeyboardButton(ADMIN_PRODUCTS, callback_data="admin_products")],
            [InlineKeyboardButton(BACK, callback_data=CB_BACK)]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_admin_orders_keyboard(orders: List, page: int = 0, 
                                 orders_per_page: int = 10) -> InlineKeyboardMarkup:
        """Клавиатура с заказами для администратора"""
        keyboard = []
        
        start_idx = page * orders_per_page
        end_idx = start_idx + orders_per_page
        page_orders = orders[start_idx:end_idx]
        
        for order in page_orders:
            status_emoji = {
                "pending": "⏳",
                "confirmed": "✅",
                "shipped": "🚚",
                "delivered": "📦",
                "cancelled": "❌"
            }.get(order.status, "❓")
            
            keyboard.append([InlineKeyboardButton(
                f"{status_emoji} {order.order_number} - {order.customer_name}",
                callback_data=f"admin_order_{order.id}"
            )])
        
        # Навигация по страницам
        navigation_buttons = []
        if page > 0:
            navigation_buttons.append(InlineKeyboardButton(
                "◀️", callback_data=f"admin_orders_page_{page-1}"
            ))
        
        if end_idx < len(orders):
            navigation_buttons.append(InlineKeyboardButton(
                "▶️", callback_data=f"admin_orders_page_{page+1}"
            ))
        
        if navigation_buttons:
            keyboard.append(navigation_buttons)
        
        keyboard.append([InlineKeyboardButton(ADMIN_PANEL, callback_data=CB_ADMIN_PANEL)])
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_order_status_keyboard(order_id: int) -> InlineKeyboardMarkup:
        """Клавиатура для изменения статуса заказа"""
        keyboard = [
            [InlineKeyboardButton("✅ Подтвердить", callback_data=f"{CB_STATUS_PREFIX}confirm_{order_id}")],
            [InlineKeyboardButton("🚚 Отправить", callback_data=f"{CB_STATUS_PREFIX}ship_{order_id}")],
            [InlineKeyboardButton("📦 Доставлен", callback_data=f"{CB_STATUS_PREFIX}deliver_{order_id}")],
            [InlineKeyboardButton("❌ Отменить", callback_data=f"{CB_STATUS_PREFIX}cancel_{order_id}")],
            [InlineKeyboardButton(BACK, callback_data="admin_orders")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    
    @staticmethod
    def get_back_keyboard() -> InlineKeyboardMarkup:
        """Универсальная клавиатура с кнопкой 'Назад'"""
        keyboard = [[InlineKeyboardButton(BACK, callback_data=CB_BACK)]]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_admin_back_keyboard() -> InlineKeyboardMarkup:
        """Универсальная клавиатура с кнопкой возврата в админ панель"""
        keyboard = [[InlineKeyboardButton("🔙 Админ панель", callback_data="admin_panel")]]
        return InlineKeyboardMarkup(keyboard)
