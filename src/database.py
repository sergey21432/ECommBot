"""
Модуль для работы с базой данных
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timezone
from .config import DATABASE_URL, SUPER_ADMIN_USER_ID

# Константы статусов
class CategoryStatus:
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"

class ProductStatus:
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"

class UserType:
    CUSTOMER = "customer"
    MODERATOR = "moderator"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class OrderStatus:
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

# Создание движка базы данных
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Category(Base):
    """Модель категории товаров"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    status = Column(String(20), default=CategoryStatus.ACTIVE)  # active, inactive, archived
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Связь с товарами
    products = relationship("Product", back_populates="category")

class Product(Base):
    """Модель товара"""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, default=0)
    image_url = Column(String(500))
    status = Column(String(20), default=ProductStatus.ACTIVE)  # active, inactive, out_of_stock, discontinued
    category_id = Column(Integer, ForeignKey("categories.id"))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Связи
    category = relationship("Category", back_populates="products")
    cart_items = relationship("CartItem", back_populates="product")
    order_items = relationship("OrderItem", back_populates="product")

class User(Base):
    """Модель пользователя"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, nullable=False, index=True)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    phone = Column(String(20))
    address = Column(Text)
    user_type = Column(String(20), default=UserType.CUSTOMER)  # customer, moderator, admin, super_admin
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Связи
    cart = relationship("Cart", back_populates="user", uselist=False)
    orders = relationship("Order", back_populates="user")

class Cart(Base):
    """Модель корзины"""
    __tablename__ = "carts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Связи
    user = relationship("User", back_populates="cart")
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")

class CartItem(Base):
    """Модель элемента корзины"""
    __tablename__ = "cart_items"
    
    id = Column(Integer, primary_key=True, index=True)
    cart_id = Column(Integer, ForeignKey("carts.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Связи
    cart = relationship("Cart", back_populates="items")
    product = relationship("Product", back_populates="cart_items")

class Order(Base):
    """Модель заказа"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(20), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(20), default=OrderStatus.PENDING)  # pending, confirmed, shipped, delivered, cancelled
    total_amount = Column(Float, nullable=False)
    delivery_method = Column(String(20))
    delivery_address = Column(Text)
    customer_name = Column(String(200))
    customer_phone = Column(String(20))
    notes = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Связи
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    """Модель элемента заказа"""
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)  # Цена на момент заказа
    
    # Связи
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")

def create_tables():
    """Создание всех таблиц в базе данных"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Получение сессии базы данных"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_database():
    """Инициализация базы данных с тестовыми данными"""
    create_tables()
    
    db = SessionLocal()
    try:
        # Проверяем, есть ли уже данные
        if db.query(Category).count() > 0:
            return
        
        # Устанавливаем супер-администратора
        if SUPER_ADMIN_USER_ID > 0:
            super_admin = db.query(User).filter(User.telegram_id == SUPER_ADMIN_USER_ID).first()
            if super_admin:
                super_admin.user_type = UserType.SUPER_ADMIN
            else:
                super_admin = User(
                    telegram_id=SUPER_ADMIN_USER_ID,
                    first_name="Super Admin",
                    user_type=UserType.SUPER_ADMIN
                )
                db.add(super_admin)
            db.commit()
        
        # Создаем тестовые категории
        categories_data = [
            {"name": "Электроника", "description": "Смартфоны, планшеты, ноутбуки"},
            {"name": "Одежда", "description": "Мужская и женская одежда"},
            {"name": "Книги", "description": "Художественная и техническая литература"},
            {"name": "Спорт", "description": "Спортивные товары и инвентарь"}
        ]
        
        for cat_data in categories_data:
            category = Category(**cat_data)
            db.add(category)
        
        db.commit()
        
        # Создаем тестовые товары
        products_data = [
            {"name": "iPhone 15", "description": "Новейший смартфон Apple", "price": 79999.0, "stock_quantity": 10, "category_id": 1},
            {"name": "Samsung Galaxy S24", "description": "Флагманский смартфон Samsung", "price": 69999.0, "stock_quantity": 15, "category_id": 1},
            {"name": "MacBook Air M2", "description": "Ультрабук Apple с чипом M2", "price": 129999.0, "stock_quantity": 5, "category_id": 1},
            {"name": "Джинсы Levis", "description": "Классические джинсы", "price": 4999.0, "stock_quantity": 20, "category_id": 2},
            {"name": "Футболка Nike", "description": "Спортивная футболка", "price": 2999.0, "stock_quantity": 30, "category_id": 2},
            {"name": "Война и мир", "description": "Роман Льва Толстого", "price": 899.0, "stock_quantity": 50, "category_id": 3},
            {"name": "Python для начинающих", "description": "Учебник по программированию", "price": 1299.0, "stock_quantity": 25, "category_id": 3},
            {"name": "Беговая дорожка", "description": "Домашняя беговая дорожка", "price": 49999.0, "stock_quantity": 3, "category_id": 4},
            {"name": "Гантели 10кг", "description": "Разборные гантели", "price": 2999.0, "stock_quantity": 10, "category_id": 4}
        ]
        
        for prod_data in products_data:
            product = Product(**prod_data)
            db.add(product)
        
        db.commit()
        
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
