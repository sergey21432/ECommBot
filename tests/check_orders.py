#!/usr/bin/env python3
"""
Скрипт для проверки заказов в базе данных
"""
import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Добавляем путь к src в PYTHONPATH
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Устанавливаем DATABASE_URL из переменной окружения
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///data/ecommerce_bot.db')
print(f"DATABASE_URL: {DATABASE_URL}")

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def check_database():
    """Проверка состояния базы данных"""
    try:
        with engine.connect() as conn:
            # Проверяем таблицы
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
            tables = result.fetchall()
            print("📋 Таблицы в базе данных:")
            for table in tables:
                print(f"  - {table[0]}")
            
            # Проверяем пользователей
            result = conn.execute(text("SELECT id, telegram_id, first_name FROM users;"))
            users = result.fetchall()
            print(f"\n👥 Пользователи ({len(users)}):")
            for user in users:
                print(f"  ID: {user[0]}, Telegram ID: {user[1]}, Имя: {user[2]}")
            
            # Проверяем заказы
            result = conn.execute(text("SELECT id, order_number, user_id, total_amount, status, created_at FROM orders;"))
            orders = result.fetchall()
            print(f"\n📦 Заказы ({len(orders)}):")
            for order in orders:
                print(f"  ID: {order[0]}, Номер: {order[1]}, User ID: {order[2]}, Сумма: {order[3]}, Статус: {order[4]}, Дата: {order[5]}")
            
            # Проверяем элементы заказов
            result = conn.execute(text("SELECT id, order_id, product_id, quantity, price FROM order_items;"))
            order_items = result.fetchall()
            print(f"\n🛒 Элементы заказов ({len(order_items)}):")
            for item in order_items:
                print(f"  ID: {item[0]}, Order ID: {item[1]}, Product ID: {item[2]}, Количество: {item[3]}, Цена: {item[4]}")
            
            # Проверяем корзины
            result = conn.execute(text("SELECT id, user_id FROM carts;"))
            carts = result.fetchall()
            print(f"\n🛍️ Корзины ({len(carts)}):")
            for cart in carts:
                print(f"  ID: {cart[0]}, User ID: {cart[1]}")
            
            # Проверяем элементы корзин
            result = conn.execute(text("SELECT id, cart_id, product_id, quantity FROM cart_items;"))
            cart_items = result.fetchall()
            print(f"\n🛒 Элементы корзин ({len(cart_items)}):")
            for item in cart_items:
                print(f"  ID: {item[0]}, Cart ID: {item[1]}, Product ID: {item[2]}, Количество: {item[3]}")

    except Exception as e:
        print(f"❌ Ошибка: {e}")

def main():
    """Главная функция"""
    print("🔍 Проверка состояния базы данных E-Commerce Bot")
    print("=" * 50)
    check_database()
    print("=" * 50)
    print("✅ Проверка завершена")

if __name__ == "__main__":
    main()
