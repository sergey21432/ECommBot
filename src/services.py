"""
Сервисы для работы с бизнес-логикой
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, timezone
import random
import string

from .database import User, Category, Product, Cart, CartItem, Order, OrderItem, CategoryStatus, ProductStatus, UserType, OrderStatus
from .models import DeliveryMethod
from .config import ORDER_NUMBER_PREFIX, ORDER_NUMBER_LENGTH, DELIVERY_OPTIONS

class UserService:
    """Сервис для работы с пользователями"""
    
    @staticmethod
    def get_or_create_user(db: Session, telegram_id: int, username: str = None, 
                          first_name: str = None, last_name: str = None) -> User:
        """Получить или создать пользователя"""
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        
        if not user:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            db.add(user)
            db.flush()  # Получаем ID пользователя
            
            # Создаем корзину для нового пользователя
            cart = Cart(user_id=user.id)
            db.add(cart)
        else:
            # Обновляем информацию о пользователе
            if username:
                user.username = username
            if first_name:
                user.first_name = first_name
            if last_name:
                user.last_name = last_name
        db.commit()
        
        return user
    
    @staticmethod
    def update_user_contact_info(db: Session, user_id: int, phone: str, address: str) -> User:
        """Обновить контактную информацию пользователя"""
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.phone = phone
            user.address = address
            db.commit()
        return user
    
    @staticmethod
    def get_user_type(db: Session, telegram_id: int) -> str:
        """Получить тип пользователя"""
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        return user.user_type if user else UserType.CUSTOMER
    
    @staticmethod
    def is_admin(db: Session, telegram_id: int) -> bool:
        """Проверить, является ли пользователь администратором"""
        user_type = UserService.get_user_type(db, telegram_id)
        return user_type in [UserType.ADMIN, UserType.SUPER_ADMIN]
    
    @staticmethod
    def is_moderator_or_higher(db: Session, telegram_id: int) -> bool:
        """Проверить, является ли пользователь модератором или выше"""
        user_type = UserService.get_user_type(db, telegram_id)
        return user_type in [UserType.MODERATOR, UserType.ADMIN, UserType.SUPER_ADMIN]
    
    @staticmethod
    def is_super_admin(db: Session, telegram_id: int) -> bool:
        """Проверить, является ли пользователь супер-администратором"""
        user_type = UserService.get_user_type(db, telegram_id)
        return user_type == UserType.SUPER_ADMIN
    
    @staticmethod
    def update_user_type(db: Session, telegram_id: int, user_type: str) -> bool:
        """Обновить тип пользователя"""
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            user.user_type = user_type
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_users_by_type(db: Session, user_type: str) -> List[User]:
        """Получить пользователей по типу"""
        return db.query(User).filter(User.user_type == user_type).all()

class CategoryService:
    """Сервис для работы с категориями"""
    
    @staticmethod
    def get_active_categories(db: Session) -> List[Category]:
        """Получить все активные категории"""
        return db.query(Category).filter(Category.status == CategoryStatus.ACTIVE).all()
    
    @staticmethod
    def get_category_by_id(db: Session, category_id: int) -> Optional[Category]:
        """Получить категорию по ID"""
        return db.query(Category).filter(Category.id == category_id).first()
    
    @staticmethod
    def update_category_status(db: Session, category_id: int, status: str) -> bool:
        """Обновить статус категории"""
        category = db.query(Category).filter(Category.id == category_id).first()
        if category:
            category.status = status
            db.commit()
            return True
        return False

class ProductService:
    """Сервис для работы с товарами"""
    
    @staticmethod
    def get_products_by_category(db: Session, category_id: int) -> List[Product]:
        """Получить товары по категории"""
        return db.query(Product).filter(
            and_(Product.category_id == category_id, Product.status == ProductStatus.ACTIVE)
        ).all()
    
    @staticmethod
    def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
        """Получить товар по ID"""
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def search_products(db: Session, query: str) -> List[Product]:
        """Поиск товаров по названию"""
        return db.query(Product).filter(
            and_(
                Product.name.ilike(f"%{query}%"),
                Product.status == ProductStatus.ACTIVE
            )
        ).all()
    
    @staticmethod
    def update_product_status(db: Session, product_id: int, status: str) -> bool:
        """Обновить статус товара"""
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            product.status = status
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_products_by_status(db: Session, status: str) -> List[Product]:
        """Получить товары по статусу"""
        return db.query(Product).filter(Product.status == status).all()
    
    @staticmethod
    def check_stock_and_update_status(db: Session, product_id: int) -> bool:
        """Проверить остатки и обновить статус товара"""
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            if product.stock_quantity == 0 and product.status == ProductStatus.ACTIVE:
                product.status = ProductStatus.OUT_OF_STOCK
                db.commit()
                return True
            elif product.stock_quantity > 0 and product.status == ProductStatus.OUT_OF_STOCK:
                product.status = ProductStatus.ACTIVE
                db.commit()
                return True
        return False

class CartService:
    """Сервис для работы с корзиной"""
    
    @staticmethod
    def get_user_cart(db: Session, user_id: int) -> Optional[Cart]:
        """Получить корзину пользователя"""
        cart = db.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            # Создаем корзину, если ее нет
            cart = Cart(user_id=user_id)
            db.add(cart)
            db.commit()
        return cart
    
    @staticmethod
    def add_to_cart(db: Session, user_id: int, product_id: int, quantity: int = 1) -> bool:
        """Добавить товар в корзину"""
        cart = CartService.get_user_cart(db, user_id)
        
        # Проверяем, есть ли уже такой товар в корзине
        existing_item = db.query(CartItem).filter(
            and_(CartItem.cart_id == cart.id, CartItem.product_id == product_id)
        ).first()
        
        if existing_item:
            existing_item.quantity += quantity
        else:
            cart_item = CartItem(
                cart_id=cart.id,
                product_id=product_id,
                quantity=quantity
            )
            db.add(cart_item)
        
        cart.updated_at = datetime.now(timezone.utc)
        db.commit()
        return True
    
    @staticmethod
    def update_cart_item_quantity(db: Session, user_id: int, cart_item_id: int, quantity: int) -> bool:
        """Изменить количество товара в корзине"""
        cart = CartService.get_user_cart(db, user_id)
        if not cart:
            return False
        
        cart_item = db.query(CartItem).filter(
            and_(CartItem.id == cart_item_id, CartItem.cart_id == cart.id)
        ).first()
        
        if cart_item:
            if quantity <= 0:
                db.delete(cart_item)
            else:
                cart_item.quantity = quantity
            cart.updated_at = datetime.now(timezone.utc)
            db.commit()
            return True
        
        return False
    
    @staticmethod
    def remove_from_cart(db: Session, user_id: int, cart_item_id: int) -> bool:
        """Удалить товар из корзины"""
        cart = CartService.get_user_cart(db, user_id)
        if not cart:
            return False
        
        cart_item = db.query(CartItem).filter(
            and_(CartItem.id == cart_item_id, CartItem.cart_id == cart.id)
        ).first()
        
        if cart_item:
            db.delete(cart_item)
            cart.updated_at = datetime.now(timezone.utc)
            db.commit()
            return True
        
        return False
    
    @staticmethod
    def clear_cart(db: Session, user_id: int) -> bool:
        """Очистить корзину"""
        cart = CartService.get_user_cart(db, user_id)
        if not cart:
            return False
        
        db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
        cart.updated_at = datetime.now(timezone.utc)
        db.commit()
        return True
    
    @staticmethod
    def get_cart_total(db: Session, user_id: int) -> float:
        """Получить общую стоимость корзины"""
        cart = CartService.get_user_cart(db, user_id)
        if not cart:
            return 0.0
        
        total = 0.0
        for item in cart.items:
            total += item.product.price * item.quantity
        
        return total

class OrderService:
    """Сервис для работы с заказами"""
    
    @staticmethod
    def generate_order_number() -> str:
        """Генерировать уникальный номер заказа"""
        random_part = ''.join(random.choices(string.digits, k=ORDER_NUMBER_LENGTH))
        return f"{ORDER_NUMBER_PREFIX}{random_part}"
    
    @staticmethod
    def create_order(db: Session, user_id: int, delivery_method: str, 
                    delivery_address: str, customer_name: str, customer_phone: str, 
                    notes: str = None) -> Optional[Order]:
        """Создать заказ"""
        cart = CartService.get_user_cart(db, user_id)
        if not cart or not cart.items:
            return None
        
        # Рассчитываем общую стоимость
        total_amount = CartService.get_cart_total(db, user_id)
        
        # Добавляем стоимость доставки
        if delivery_method in DELIVERY_OPTIONS:
            if delivery_method == 'courier':
                total_amount += 300
            elif delivery_method == 'post':
                total_amount += 200
        
        # Создаем заказ
        order = Order(
            order_number=OrderService.generate_order_number(),
            user_id=user_id,
            total_amount=total_amount,
            delivery_method=delivery_method,
            delivery_address=delivery_address,
            customer_name=customer_name,
            customer_phone=customer_phone,
            notes=notes
        )
        db.add(order)
        db.flush()  # Получаем ID заказа
        
        # Создаем элементы заказа
        for cart_item in cart.items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
            db.add(order_item)
        
        # Очищаем корзину
        CartService.clear_cart(db, user_id)
        
        db.commit()
        return order
    
    @staticmethod
    def get_user_orders(db: Session, user_id: int) -> List[Order]:
        """Получить заказы пользователя"""
        return db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()
    
    @staticmethod
    def get_order_by_id(db: Session, order_id: int) -> Optional[Order]:
        """Получить заказ по ID"""
        return db.query(Order).filter(Order.id == order_id).first()
    
    @staticmethod
    def update_order_status(db: Session, order_id: int, status: str, notes: str = None) -> bool:
        """Обновить статус заказа"""
        order = db.query(Order).filter(Order.id == order_id).first()
        if order:
            order.status = status
            if notes:
                order.notes = notes
            order.updated_at = datetime.now(timezone.utc)
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_orders_by_status(db: Session, status: str) -> List[Order]:
        """Получить заказы по статусу"""
        return db.query(Order).filter(Order.status == status).all()
    
    @staticmethod
    def get_user_orders_by_status(db: Session, user_id: int, status: str) -> List[Order]:
        """Получить заказы пользователя по статусу"""
        return db.query(Order).filter(
            Order.user_id == user_id,
            Order.status == status
        ).all()
    
    @staticmethod
    def get_order_status_history(db: Session, order_id: int) -> List[dict]:
        """Получить историю изменения статуса заказа"""
        # В будущем можно добавить таблицу для истории статусов
        order = db.query(Order).filter(Order.id == order_id).first()
        if order:
            return [{
                "status": order.status,
                "updated_at": order.updated_at
            }]
        return []
    
    @staticmethod
    def get_all_orders(db: Session, limit: int = 100) -> List[Order]:
        """Получить все заказы (для администратора)"""
        return db.query(Order).order_by(Order.created_at.desc()).limit(limit).all()
