# Схема базы данных E-Commerce Bot

## Диаграмма связей

### ASCII диаграмма
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│    Users    │    │ Categories  │    │  Products   │
├─────────────┤    ├─────────────┤    ├─────────────┤
│ id (PK)     │    │ id (PK)     │    │ id (PK)     │
│ telegram_id │    │ name        │    │ name        │
│ username    │    │ description │    │ description │
│ first_name  │    │ status      │    │ price       │
│ last_name   │    │ created_at  │    │ stock_qty   │
│ phone       │    └─────────────┘    │ image_url   │
│ address     │           │            │ status      │
│ user_type   │           │            │ category_id │
│ created_at  │           │            │ created_at  │
└─────────────┘           │            └─────────────┘
         │                │                    │
         │                │                    │
         │                └────────────────────┘
         │                         │
         │                         │
         │                ┌─────────────┐
         │                │ Categories  │
         │                │ Products    │
         │                │ (1:N)       │
         │                └─────────────┘
         │
         │
         │
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│    Carts    │    │ CartItems   │    │  Products   │
├─────────────┤    ├─────────────┤    ├─────────────┤
│ id (PK)     │    │ id (PK)     │    │ id (PK)     │
│ user_id (FK)│    │ cart_id (FK)│    │ name        │
│ created_at  │    │ product_id  │    │ price       │
│ updated_at  │    │ quantity    │    │ ...         │
└─────────────┘    │ created_at  │    └─────────────┘
         │         └─────────────┘            │
         │                │                   │
         │                └───────────────────┘
         │                         │
         │                         │
         │                ┌─────────────┐
         │                │ Carts       │
         │                │ CartItems   │
         │                │ (1:N)       │
         │                └─────────────┘
         │
         │
         │
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│    Orders   │    │ OrderItems  │    │  Products   │
├─────────────┤    ├─────────────┤    ├─────────────┤
│ id (PK)     │    │ id (PK)     │    │ id (PK)     │
│ order_number│    │ order_id (FK)│   │ name        │
│ user_id (FK)│    │ product_id  │    │ price       │
│ status      │    │ quantity    │    │ ...         │
│ total_amount│    │ price       │    └─────────────┘
│ delivery_*  │    └─────────────┘            │
│ customer_*  │                │               │
│ notes       │                └───────────────┘
│ created_at  │                         │
│ updated_at  │                         │
└─────────────┘                ┌─────────────┐
         │                     │ Orders      │
         │                     │ OrderItems  │
         │                     │ (1:N)       │
         │                     └─────────────┘
         │
         │
         │
┌─────────────┐
│    Users    │
│    Orders   │
│    (1:N)    │
└─────────────┘
```

### Mermaid диаграмма
```mermaid
erDiagram
    Users {
        int id PK
        int telegram_id UK
        string username
        string first_name
        string last_name
        string phone
        text address
        string user_type
        datetime created_at
    }
    
    Categories {
        int id PK
        string name UK
        text description
        string status
        datetime created_at
    }
    
    Products {
        int id PK
        string name
        text description
        float price
        int stock_quantity
        string image_url
        string status
        int category_id FK
        datetime created_at
    }
    
    Carts {
        int id PK
        int user_id FK
        datetime created_at
        datetime updated_at
    }
    
    CartItems {
        int id PK
        int cart_id FK
        int product_id FK
        int quantity
        datetime created_at
    }
    
    Orders {
        int id PK
        string order_number UK
        int user_id FK
        string status
        float total_amount
        string delivery_method
        text delivery_address
        string customer_name
        string customer_phone
        text notes
        datetime created_at
        datetime updated_at
    }
    
    OrderItems {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        float price
    }
    
    Users ||--o| Carts : "has one"
    Users ||--o{ Orders : "has many"
    Categories ||--o{ Products : "contains"
    Carts ||--o{ CartItems : "contains"
    Products ||--o{ CartItems : "in cart"
    Orders ||--o{ OrderItems : "contains"
    Products ||--o{ OrderItems : "in order"
```

## Описание таблиц

### Users (Пользователи)
Хранит информацию о пользователях бота.

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| telegram_id | INTEGER | ID пользователя в Telegram (уникальный) |
| username | VARCHAR(100) | Имя пользователя в Telegram |
| first_name | VARCHAR(100) | Имя |
| last_name | VARCHAR(100) | Фамилия |
| phone | VARCHAR(20) | Номер телефона |
| address | TEXT | Адрес |
| user_type | VARCHAR(20) | Тип пользователя (customer, moderator, admin, super_admin) |
| created_at | DATETIME | Дата создания |

### Categories (Категории)
Категории товаров в магазине.

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| name | VARCHAR(100) | Название категории (уникальное) |
| description | TEXT | Описание категории |
| status | VARCHAR(20) | Статус категории (active, inactive, archived) |
| created_at | DATETIME | Дата создания |

### Products (Товары)
Товары магазина.

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| name | VARCHAR(200) | Название товара |
| description | TEXT | Описание товара |
| price | FLOAT | Цена товара |
| stock_quantity | INTEGER | Количество на складе |
| image_url | VARCHAR(500) | Ссылка на изображение |
| status | VARCHAR(20) | Статус товара (active, inactive, out_of_stock, discontinued) |
| category_id | INTEGER | ID категории (внешний ключ) |
| created_at | DATETIME | Дата создания |

### Carts (Корзины)
Корзины пользователей.

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| user_id | INTEGER | ID пользователя (внешний ключ) |
| created_at | DATETIME | Дата создания |
| updated_at | DATETIME | Дата обновления |

### CartItems (Элементы корзины)
Товары в корзине пользователя.

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| cart_id | INTEGER | ID корзины (внешний ключ) |
| product_id | INTEGER | ID товара (внешний ключ) |
| quantity | INTEGER | Количество товара |
| created_at | DATETIME | Дата создания |

### Orders (Заказы)
Заказы пользователей.

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| order_number | VARCHAR(20) | Номер заказа (уникальный) |
| user_id | INTEGER | ID пользователя (внешний ключ) |
| status | VARCHAR(20) | Статус заказа |
| total_amount | FLOAT | Общая сумма заказа |
| delivery_method | VARCHAR(20) | Способ доставки |
| delivery_address | TEXT | Адрес доставки |
| customer_name | VARCHAR(200) | Имя покупателя |
| customer_phone | VARCHAR(20) | Телефон покупателя |
| notes | TEXT | Заметки |
| created_at | DATETIME | Дата создания |
| updated_at | DATETIME | Дата обновления |

### OrderItems (Элементы заказа)
Товары в заказе.

| Поле | Тип | Описание |
|------|-----|----------|
| id | INTEGER | Первичный ключ |
| order_id | INTEGER | ID заказа (внешний ключ) |
| product_id | INTEGER | ID товара (внешний ключ) |
| quantity | INTEGER | Количество товара |
| price | FLOAT | Цена на момент заказа |

## Связи между таблицами

1. **Users → Carts** (1:1)
   - Один пользователь имеет одну корзину
   - `Carts.user_id` → `Users.id` (уникальная связь)

2. **Categories → Products** (1:N)
   - Одна категория может содержать много товаров
   - `Products.category_id` → `Categories.id`

3. **Carts → CartItems** (1:N)
   - Одна корзина может содержать много элементов
   - `CartItems.cart_id` → `Carts.id`
   - Каскадное удаление: при удалении корзины удаляются все элементы

4. **Products → CartItems** (1:N)
   - Один товар может быть в разных корзинах
   - `CartItems.product_id` → `Products.id`

5. **Users → Orders** (1:N)
   - Один пользователь может иметь много заказов
   - `Orders.user_id` → `Users.id`

6. **Orders → OrderItems** (1:N)
   - Один заказ может содержать много элементов
   - `OrderItems.order_id` → `Orders.id`
   - Каскадное удаление: при удалении заказа удаляются все элементы

7. **Products → OrderItems** (1:N)
   - Один товар может быть в разных заказах
   - `OrderItems.product_id` → `Products.id`

## Индексы

Для оптимизации производительности созданы следующие индексы:

- `Users.telegram_id` - для быстрого поиска пользователей
- `Orders.order_number` - для быстрого поиска заказов
- `Products.category_id` - для фильтрации товаров по категориям
- `CartItems.cart_id` - для быстрого получения элементов корзины
- `OrderItems.order_id` - для быстрого получения элементов заказа

## Ограничения и правила

### Уникальные ограничения
- `Users.telegram_id` - уникальный ID пользователя в Telegram
- `Categories.name` - уникальное название категории
- `Orders.order_number` - уникальный номер заказа
- `Carts.user_id` - один пользователь может иметь только одну корзину

### Ограничения NOT NULL
- `Users.telegram_id` - обязательное поле
- `Products.name` - обязательное поле
- `Products.price` - обязательное поле
- `CartItems.quantity` - обязательное поле
- `OrderItems.quantity` - обязательное поле
- `OrderItems.price` - обязательное поле
- `Orders.order_number` - обязательное поле
- `Orders.total_amount` - обязательное поле

### Значения по умолчанию
- `Users.user_type` = "customer"
- `Categories.status` = "active"
- `Products.status` = "active"
- `Orders.status` = "pending"
- `CartItems.quantity` = 1
- Все поля `created_at` = текущее время UTC

## Типы пользователей

- `customer` - Обычный покупатель
- `moderator` - Модератор (может управлять товарами и категориями)
- `admin` - Администратор (может управлять товарами, категориями и пользователями)
- `super_admin` - Супер-администратор (полные права)

## Статусы категорий

- `active` - Активная категория
- `inactive` - Неактивная категория
- `archived` - Архивированная категория

## Статусы товаров

- `active` - Активный товар
- `inactive` - Неактивный товар
- `out_of_stock` - Нет в наличии
- `discontinued` - Снят с производства

## Статусы заказов

- `pending` - Ожидает подтверждения
- `confirmed` - Подтвержден
- `shipped` - Отправлен
- `delivered` - Доставлен
- `cancelled` - Отменен

## Способы доставки

- `pickup` - Самовывоз (бесплатно)
- `courier` - Курьерская доставка (300 руб.)
- `post` - Почтовая доставка (200 руб.)

## Примеры использования

### Создание пользователя
```python
user = User(
    telegram_id=123456789,
    username="john_doe",
    first_name="John",
    last_name="Doe",
    user_type=UserType.CUSTOMER
)
```

### Создание категории
```python
category = Category(
    name="Электроника",
    description="Смартфоны, планшеты, ноутбуки",
    status=CategoryStatus.ACTIVE
)
```

### Создание товара
```python
product = Product(
    name="iPhone 15",
    description="Новейший смартфон Apple",
    price=79999.0,
    stock_quantity=10,
    image_url="https://example.com/iphone15.jpg",
    status=ProductStatus.ACTIVE,
    category_id=1
)
```

### Создание заказа
```python
order = Order(
    order_number="ORD-001",
    user_id=1,
    status=OrderStatus.PENDING,
    total_amount=79999.0,
    delivery_method="courier",
    delivery_address="Москва, ул. Примерная, д. 1",
    customer_name="John Doe",
    customer_phone="+7 (999) 123-45-67"
)
```

## Миграции базы данных

При изменении схемы базы данных необходимо:

1. Создать миграцию с помощью Alembic
2. Протестировать миграцию на тестовых данных
3. Применить миграцию к продакшн базе
4. Обновить документацию

## Резервное копирование

Рекомендуется создавать резервные копии базы данных:

- **Ежедневно** - полная копия
- **Каждый час** - инкрементальная копия
- **Перед обновлениями** - полная копия

Для SQLite:
```bash
# Создание резервной копии
cp ecommerce_bot.db ecommerce_bot_backup_$(date +%Y%m%d_%H%M%S).db

# Восстановление из резервной копии
cp ecommerce_bot_backup_20240101_120000.db ecommerce_bot.db
```
