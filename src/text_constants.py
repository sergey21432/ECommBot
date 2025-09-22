"""
Константы для стандартных текстов сообщений бота
"""

# =============================================================================
# ТЕКСТЫ ДЛЯ КНОПОК
# =============================================================================

# Главное меню
CATALOG = "🛍️ Каталог"
CART = "🛒 Корзина"
MY_ORDERS = "📦 Мои заказы"
ABOUT = "ℹ️ О нас"
SUPPORT = "📞 Поддержка"

# Навигация
BACK = "🔙 Назад"
BACK_TO_CATEGORIES = "🔙 К категориям"
BACK_TO_PRODUCTS = "🔙 К товарам"
BACK_TO_CART = "🔙 К корзине"
BACK_TO_ORDERS = "🔙 К заказам"

# Корзина
ADD_TO_CART = "🛒 Добавить в корзину"
INCREASE = "➕"
DECREASE = "➖"
REMOVE = "🗑️"
CLEAR_CART = "🗑️ Очистить корзину"
CHECKOUT = "💳 Оформить заказ"

# Заказы
CONFIRM_ORDER = "✅ Подтвердить заказ"
CANCEL_ORDER = "❌ Отменить заказ"

# Доставка
PICKUP = "🏪 Самовывоз"
COURIER = "🚚 Курьер"
POST = "📮 Почта"

# Админ панель
ADMIN_PANEL = "🔧 Админ панель"
ADMIN_STATS = "📊 Статистика"
ADMIN_ORDERS = "📦 Заказы"
ADMIN_PRODUCTS = "🛍️ Товары"
ADMIN_ADD_PRODUCT = "➕ Добавить товар"

# Статусы заказов
ORDER_PENDING = "⏳ Ожидает подтверждения"
ORDER_CONFIRMED = "✅ Подтвержден"
ORDER_SHIPPED = "🚚 Отправлен"
ORDER_DELIVERED = "📦 Доставлен"
ORDER_CANCELLED = "❌ Отменен"

# =============================================================================
# ТЕКСТЫ ДЛЯ СООБЩЕНИЙ
# =============================================================================

# Приветствие
WELCOME = """🛍️ Добро пожаловать в наш интернет-магазин, {name}!

Здесь вы можете:
• 🛒 Просматривать каталог товаров
• 🛒 Добавлять товары в корзину
• 📦 Оформлять заказы
• 📦 Отслеживать статус заказов

Выберите действие в меню ниже:"""

# Главное меню
MAIN_MENU = "🏠 Главное меню"

# Каталог
CATEGORIES_TITLE = "📂 Выберите категорию товаров:"
CATEGORIES_EMPTY = "📂 Категории товаров временно недоступны."
PRODUCTS_TITLE = "📦 Товары в категории '{category_name}':"
PRODUCTS_EMPTY = "📦 В категории '{category_name}' пока нет товаров."

# Товар
PRODUCT_DETAIL = """🛍️ {name}

💰 Цена: {price:.0f} руб.
📦 В наличии: {stock} шт.

📝 Описание:
{description}

{in_cart_status}"""

PRODUCT_IN_CART = "✅ Товар уже в корзине"
PRODUCT_ADD_TO_CART = "🛒 Добавить в корзину?"

# Корзина
CART_TITLE = "🛒 Ваша корзина:"
CART_EMPTY = "🛒 Ваша корзина пуста"
CART_TOTAL = "💰 Общая сумма: {total:.0f} руб."
CART_ITEM = "• {name}\n  {quantity} шт. × {price:.0f} руб. = {total:.0f} руб.\n"

# Заказы
ORDERS_TITLE = "📦 Ваши заказы:"
ORDERS_EMPTY = "📦 У вас пока нет заказов"
ORDER_DETAIL = """📋 Заказ #{order_number}

📅 Дата: {date}
📊 Статус: {status}
💰 Сумма: {amount:.0f} руб.

👤 Получатель: {customer_name}
📞 Телефон: {customer_phone}
{address}"""

# Оформление заказа
CHECKOUT_DELIVERY = "🚚 Выберите способ доставки:"
CHECKOUT_CONTACT_NAME = """📝 Для оформления заказа укажите ваши контактные данные:

1️⃣ Ваше имя:
(Отправьте сообщение с вашим именем)"""

CHECKOUT_CONTACT_PHONE = """2️⃣ Ваш телефон:
(Отправьте сообщение с вашим номером телефона)"""

CHECKOUT_CONTACT_ADDRESS = """3️⃣ Адрес доставки:
(Отправьте сообщение с адресом доставки)"""

ORDER_CONFIRMATION = """📋 Подтверждение заказа:

👤 Имя: {customer_name}
📞 Телефон: {customer_phone}
🚚 Доставка: {delivery_text}
{address}

🛒 Товары:
{products}

💰 Общая сумма: {total:.0f} руб."""

ORDER_SUCCESS = """✅ Заказ успешно оформлен!

📋 Номер заказа: {order_number}
💰 Сумма: {amount:.0f} руб.

Мы свяжемся с вами в ближайшее время для подтверждения заказа."""

ORDER_CANCELLED = "❌ Оформление заказа отменено"

# Доставка
DELIVERY_PICKUP = "Самовывоз (бесплатно)"
DELIVERY_COURIER = "Курьерская доставка (300 руб.)"
DELIVERY_POST = "Почтовая доставка (200 руб.)"

# О нас
ABOUT_TEXT = """🏪 О нашем магазине

Мы - современный интернет-магазин с широким ассортиментом товаров.

✨ Наши преимущества:
• 🚚 Быстрая доставка
• 💰 Выгодные цены
• 🛡️ Гарантия качества
• 📞 Круглосуточная поддержка

🕒 Время работы: 24/7
📧 Email: support@example.com"""

# Поддержка
SUPPORT_TEXT = """📞 Служба поддержки

Если у вас возникли вопросы или проблемы:

📧 Email: support@example.com
📱 Телефон: +7 (800) 123-45-67
💬 Telegram: @support_bot

🕒 Время работы: 24/7

Мы всегда готовы помочь!"""

# Помощь
HELP_TEXT = """🆘 Помощь по использованию бота

📋 Основные команды:
/start - Начать работу с ботом
/help - Показать эту справку
/cart - Показать корзину
/orders - Мои заказы

🛍️ Как сделать заказ:
1. Выберите "Каталог" в главном меню
2. Выберите категорию товаров
3. Выберите товар и добавьте в корзину
4. Перейдите в корзину и оформите заказ
5. Укажите контактные данные и способ доставки

📞 Поддержка:
Если у вас возникли вопросы, обратитесь в поддержку через кнопку "Поддержка" в главном меню."""

# Ошибки
ERROR_GENERAL = "Произошла ошибка. Попробуйте позже."
ERROR_CATEGORIES = "Произошла ошибка при загрузке категорий."
ERROR_PRODUCTS = "Произошла ошибка при загрузке товаров."
ERROR_PRODUCT = "Произошла ошибка при загрузке товара."
ERROR_CART = "Произошла ошибка при загрузке корзины."
ERROR_ORDERS = "Произошла ошибка при загрузке заказов."
ERROR_ORDER = "Произошла ошибка при загрузке заказа."
ERROR_CHECKOUT = "Произошла ошибка при оформлении заказа."
ERROR_ORDER_CREATE = "Произошла ошибка при создании заказа."

# Уведомления
PRODUCT_ADDED = "✅ Товар добавлен в корзину!"
PRODUCT_ADD_ERROR = "❌ Ошибка при добавлении товара в корзину"
CART_UPDATED = "✅ Количество обновлено"
CART_UPDATE_ERROR = "❌ Ошибка при обновлении"
CART_ITEM_REMOVED = "✅ Товар удален из корзины"
CART_ITEM_REMOVE_ERROR = "❌ Ошибка при удалении товара"
CART_CLEARED = "✅ Корзина очищена"
CART_CLEAR_ERROR = "❌ Ошибка при очистке корзины"
CART_EMPTY_ERROR = "❌ Корзина пуста"
CART_NOT_FOUND = "❌ Корзина не найдена"
CART_ITEM_NOT_FOUND = "❌ Товар не найден в корзине"

# Админ
ADMIN_NO_ACCESS = "❌ У вас нет прав доступа к административной панели."
ADMIN_NO_RIGHTS = "❌ Нет прав доступа"
ADMIN_STATS_TITLE = """📊 Статистика магазина

📦 Всего заказов: {total_orders}
⏳ Ожидают подтверждения: {pending_orders}
🛍️ Товаров в каталоге: {total_products}
👥 Пользователей: {total_users}"""

ADMIN_ORDERS_TITLE = "📦 Все заказы:"
ADMIN_ORDERS_EMPTY = "📦 Заказов пока нет"

# Админ формы
ADMIN_ADD_PRODUCT_FORM = """➕ Добавление товара

Для добавления товара используйте команду:
/add_product

Формат: /add_product название|описание|цена|количество|категория_id|ссылка_на_фото"""

ADMIN_PRODUCTS_MANAGEMENT = """🛍️ Управление товарами

Для управления товарами используйте команды:
• /add_product - добавить товар
• /edit_product - редактировать товар
• /delete_product - удалить товар
• /list_products - список товаров"""

# Общие
USE_MENU_BUTTONS = "Используйте кнопки меню для навигации."
NOT_FOUND = "Не найдено."
UNKNOWN_STATUS = "❓ Неизвестный статус"

# =============================================================================
# CALLBACK ДАННЫЕ
# =============================================================================

# Навигация
CB_BACK = "back"
CB_BACK_TO_CATEGORIES = "back_to_categories"
CB_BACK_TO_PRODUCTS = "back_to_products"
CB_BACK_TO_CART = "back_to_cart"
CB_BACK_TO_ORDERS = "back_to_orders"

# Каталог
CB_CATEGORY_PREFIX = "category_"
CB_PRODUCT_PREFIX = "product_"
CB_ADD_TO_CART_PREFIX = "add_to_cart_"
CB_PRODUCTS_PAGE_PREFIX = "products_page_"

# Корзина
CB_INCREASE_CART_PREFIX = "increase_cart_"
CB_DECREASE_CART_PREFIX = "decrease_cart_"
CB_REMOVE_CART_PREFIX = "remove_cart_"
CB_CLEAR_CART = "clear_cart"
CB_CHECKOUT = "checkout"

# Доставка
CB_DELIVERY_PREFIX = "delivery_"
CB_CONFIRM_ORDER = "confirm_order"
CB_CANCEL_ORDER = "cancel_order"

# Заказы
CB_ORDER_PREFIX = "order_"

# Админ
CB_ADMIN_PANEL = "admin_panel"
CB_ADMIN_PREFIX = "admin_"
CB_STATUS_PREFIX = "status_"