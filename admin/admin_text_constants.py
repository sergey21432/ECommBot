"""
Текстовые константы для административных команд
"""

# Общие сообщения
NO_PERMISSION_ADMIN = "❌ У вас нет прав для выполнения этой команды. Требуется роль администратора."
NO_PERMISSION_SUPER_ADMIN = "❌ У вас нет прав для выполнения этой команды. Требуется роль супер-администратора."
NO_PERMISSION = "❌ У вас нет прав для выполнения этой команды."
ERROR_OCCURRED = "❌ Произошла ошибка."
ERROR_FORMAT = "❌ Ошибка в формате данных. Проверьте правильность ввода."

# Команды товаров
ADD_PRODUCT_INSUFFICIENT_ARGS = "❌ Недостаточно аргументов. Нужно: название|описание|цена|количество|категория_id"
ADD_PRODUCT_CATEGORY_NOT_FOUND = "❌ Категория с ID {category_id} не найдена."
ADD_PRODUCT_SUCCESS = "✅ Товар '{name}' успешно добавлен!"
ADD_PRODUCT_ERROR = "❌ Ошибка при добавлении товара."

LIST_PRODUCTS_ERROR = "❌ Ошибка при получении списка товаров."
LIST_PRODUCTS_EMPTY = "📦 Список товаров пуст."

DELETE_PRODUCT_NOT_FOUND = "❌ Товар с ID {product_id} не найден."
DELETE_PRODUCT_SUCCESS = "✅ Товар '{name}' удален."
DELETE_PRODUCT_ERROR = "❌ Ошибка при удалении товара."

EDIT_PRODUCT_NOT_FOUND = "❌ Товар с ID {product_id} не найден."
EDIT_PRODUCT_CATEGORY_NOT_FOUND = "❌ Категория с ID {category_id} не найдена."
EDIT_PRODUCT_SUCCESS = "✅ Товар '{name}' обновлен."
EDIT_PRODUCT_ERROR = "❌ Ошибка при обновлении товара."

# Команды категорий
ADD_CATEGORY_INSUFFICIENT_ARGS = "❌ Недостаточно аргументов. Нужно: название|описание"
ADD_CATEGORY_SUCCESS = "✅ Категория '{name}' добавлена."
ADD_CATEGORY_ERROR = "❌ Ошибка при добавлении категории."

LIST_CATEGORIES_ERROR = "❌ Ошибка при получении списка категорий."
LIST_CATEGORIES_EMPTY = "📂 Список категорий пуст."

# Статусы
STATUS_ACTIVE = "✅ Активна"
STATUS_INACTIVE = "❌ Неактивна"
STATUS_PENDING = "⏳ Ожидает"
STATUS_CONFIRMED = "✅ Подтвержден"
STATUS_SHIPPED = "🚚 Отправлен"
STATUS_DELIVERED = "📦 Доставлен"
STATUS_CANCELLED = "❌ Отменен"

# Роли пользователей
ROLE_CUSTOMER = "👤 Покупатель"
ROLE_MODERATOR = "🛡️ Модератор"
ROLE_ADMIN = "👑 Администратор"
ROLE_SUPER_ADMIN = "🔱 Супер-администратор"

# Статистика
STATS_TITLE = "📊 Статистика магазина"
STATS_PRODUCTS = "📦 Товаров: {count}"
STATS_CATEGORIES = "📂 Категорий: {count}"
STATS_ORDERS = "📋 Заказов: {count}"
STATS_USERS = "👥 Пользователей: {count}"
STATS_ERROR = "❌ Ошибка при получении статистики."

# Рассылка
BROADCAST_INSUFFICIENT_ARGS = "❌ Недостаточно аргументов. Нужно: сообщение"
BROADCAST_SUCCESS = "✅ Рассылка завершена. Отправлено: {sent_count}, Ошибок: {failed_count}"
BROADCAST_ERROR = "❌ Ошибка при рассылке."

# Изменение статусов
SET_PRODUCT_STATUS_NOT_FOUND = "❌ Товар с ID {product_id} не найден."
SET_PRODUCT_STATUS_INVALID = "❌ Неверный статус. Доступные: active, inactive, out_of_stock, discontinued"
SET_PRODUCT_STATUS_SUCCESS = "✅ Статус товара '{name}' изменен на '{status}'"
SET_PRODUCT_STATUS_ERROR = "❌ Ошибка при изменении статуса товара."

SET_CATEGORY_STATUS_NOT_FOUND = "❌ Категория с ID {category_id} не найдена."
SET_CATEGORY_STATUS_INVALID = "❌ Неверный статус. Доступные: active, inactive, archived"
SET_CATEGORY_STATUS_SUCCESS = "✅ Статус категории '{name}' изменен на '{status}'"
SET_CATEGORY_STATUS_ERROR = "❌ Ошибка при изменении статуса категории."

# Управление пользователями
SET_USER_TYPE_NOT_FOUND = "❌ Пользователь с ID {user_id} не найден."
SET_USER_TYPE_INVALID = "❌ Неверный тип пользователя. Доступные: customer, moderator, admin, super_admin"
SET_USER_TYPE_SUCCESS = "✅ Тип пользователя '{name}' изменен на '{user_type}'"
SET_USER_TYPE_ERROR = "❌ Ошибка при изменении типа пользователя."

LIST_USERS_ERROR = "❌ Ошибка при получении списка пользователей."
LIST_USERS_EMPTY = "👥 Список пользователей пуст."

MY_ROLE_ERROR = "❌ Ошибка при получении информации о роли."

# Управление заказами
SET_ORDER_STATUS_INVALID_FORMAT = "❌ Неверный формат команды.\nИспользование: /set_order_status <номер_заказа> <статус>\nДоступные статусы: pending, confirmed, shipped, delivered, cancelled"
SET_ORDER_STATUS_INVALID_STATUS = "❌ Неверный статус. Доступные статусы: {statuses}"
SET_ORDER_STATUS_NOT_FOUND = "❌ Заказ с номером {order_number} не найден."
SET_ORDER_STATUS_SUCCESS = "✅ Статус заказа #{order_number} изменен на '{status}'"
SET_ORDER_STATUS_ERROR = "❌ Произошла ошибка при изменении статуса заказа."

LIST_ORDERS_BY_STATUS_INVALID_STATUS = "❌ Неверный статус. Доступные статусы: pending, confirmed, shipped, delivered, cancelled"
LIST_ORDERS_BY_STATUS_ERROR = "❌ Ошибка при получении списка заказов."

# Форматирование
PRODUCT_INFO = """📦 Товар #{id}
🏷️ Название: {name}
📝 Описание: {description}
💰 Цена: {price} руб.
📊 Количество: {stock_quantity}
📂 Категория: {category_name}
🔄 Статус: {status}
📅 Создан: {created_at}"""

CATEGORY_INFO = """📂 Категория #{id}
🏷️ Название: {name}
📝 Описание: {description}
🔄 Статус: {status}
📅 Создан: {created_at}"""

USER_INFO = """👤 Пользователь #{id}
🆔 Telegram ID: {telegram_id}
👤 Имя: {first_name} {last_name}
📧 Username: @{username}
📱 Телефон: {phone}
🏠 Адрес: {address}
🔑 Роль: {user_type}
📅 Регистрация: {created_at}"""

ORDER_INFO = """📋 Заказ #{order_number}
👤 Клиент: {customer_name}
📱 Телефон: {customer_phone}
🚚 Доставка: {delivery_method}
🏠 Адрес: {delivery_address}
💰 Сумма: {total_amount} руб.
🔄 Статус: {status}
📅 Создан: {created_at}"""

# Списки
PRODUCTS_LIST_HEADER = "📦 Список товаров:\n"
CATEGORIES_LIST_HEADER = "📂 Список категорий:\n"
USERS_LIST_HEADER = "👥 Список пользователей:\n"
ORDERS_LIST_HEADER = "📋 Список заказов:\n"

# Разделители
SEPARATOR = "─" * 30

# Docstrings для команд
ADD_PRODUCT_DOCSTRING = """Использование: /add_product название|описание|цена|количество|категория_id|ссылка_на_фото

Пример: /add_product iPhone 15|Новейший смартфон|79999|10|1|https://example.com/photo.jpg"""

DELETE_PRODUCT_DOCSTRING = """Использование: /delete_product <id_товара>

Пример: /delete_product 1"""

EDIT_PRODUCT_DOCSTRING = """Использование: /edit_product <product_id> <field> <value>

Поля: name, description, price, stock_quantity, category_id

Примеры:
/edit_product 1 name "Новое название"
/edit_product 1 price 50000
/edit_product 1 stock_quantity 20"""

ADD_CATEGORY_DOCSTRING = """Использование: /add_category название|описание

Пример: /add_category Смартфоны|Мобильные телефоны и аксессуары"""

BROADCAST_DOCSTRING = """Использование: /broadcast <сообщение>

Пример: /broadcast Внимание! Новые товары в наличии!"""

SET_PRODUCT_STATUS_DOCSTRING = """Использование: /set_product_status <product_id> <status>

Доступные статусы:
- active (активный)
- inactive (неактивный)
- out_of_stock (нет в наличии)
- discontinued (снят с производства)

Пример: /set_product_status 1 out_of_stock"""

SET_CATEGORY_STATUS_DOCSTRING = """Использование: /set_category_status <category_id> <status>

Доступные статусы:
- active (активная)
- inactive (неактивная)
- archived (архивированная)

Пример: /set_category_status 1 archived"""

SET_USER_TYPE_DOCSTRING = """Использование: /set_user_type <telegram_id> <user_type>

Доступные типы:
- customer (покупатель)
- moderator (модератор)
- admin (администратор)
- super_admin (супер-администратор)

Пример: /set_user_type 123456789 moderator"""

SET_ORDER_STATUS_DOCSTRING = """Использование: /set_order_status <номер_заказа> <статус>

Доступные статусы: pending, confirmed, shipped, delivered, cancelled
Пример: /set_order_status ORD-001 confirmed"""

LIST_ORDERS_BY_STATUS_DOCSTRING = """Использование: /list_orders_by_status <статус>

Доступные статусы: pending, confirmed, shipped, delivered, cancelled
Пример: /list_orders_by_status pending"""
