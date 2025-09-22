"""
Unit тесты для базы данных
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

from src.database import Base, User, Category, Product, Cart, CartItem, Order, OrderItem

# Создаем тестовую базу данных в памяти
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    """Фикстура для тестовой базы данных"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

class TestDatabaseModels:
    """Тесты для моделей базы данных"""
    
    def test_user_creation(self, db):
        """Тест создания пользователя"""
        user = User(
            telegram_id=12345,
            username="test_user",
            first_name="Test",
            last_name="User"
        )
        db.add(user)
        db.commit()
        
        assert user.id is not None
        assert user.telegram_id == 12345
        assert user.username == "test_user"
        assert user.first_name == "Test"
        assert user.last_name == "User"
        assert user.user_type == "customer"
        assert user.created_at is not None
    
    def test_category_creation(self, db):
        """Тест создания категории"""
        category = Category(
            name="Тестовая категория",
            description="Описание тестовой категории"
        )
        db.add(category)
        db.commit()
        
        assert category.id is not None
        assert category.name == "Тестовая категория"
        assert category.description == "Описание тестовой категории"
        assert category.status == "active"
        assert category.created_at is not None
    
    def test_product_creation(self, db):
        """Тест создания товара"""
        # Создаем категорию
        category = Category(name="Тестовая категория")
        db.add(category)
        db.flush()
        
        product = Product(
            name="Тестовый товар",
            description="Описание тестового товара",
            price=1000.0,
            stock_quantity=10,
            category_id=category.id
        )
        db.add(product)
        db.commit()
        
        assert product.id is not None
        assert product.name == "Тестовый товар"
        assert product.description == "Описание тестового товара"
        assert product.price == 1000.0
        assert product.stock_quantity == 10
        assert product.category_id == category.id
        assert product.status == "active"
        assert product.created_at is not None
    
    def test_cart_creation(self, db):
        """Тест создания корзины"""
        # Создаем пользователя
        user = User(telegram_id=12345)
        db.add(user)
        db.flush()
        
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        
        assert cart.id is not None
        assert cart.user_id == user.id
        assert cart.created_at is not None
    
    def test_cart_item_creation(self, db):
        """Тест создания элемента корзины"""
        # Создаем пользователя и корзину
        user = User(telegram_id=12345)
        db.add(user)
        db.flush()
        
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.flush()
        
        # Создаем категорию и товар
        category = Category(name="Тестовая категория")
        db.add(category)
        db.flush()
        
        product = Product(
            name="Тестовый товар",
            price=1000.0,
            category_id=category.id
        )
        db.add(product)
        db.flush()
        
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            quantity=2
        )
        db.add(cart_item)
        db.commit()
        
        assert cart_item.id is not None
        assert cart_item.cart_id == cart.id
        assert cart_item.product_id == product.id
        assert cart_item.quantity == 2
        assert cart_item.created_at is not None
    
    def test_order_creation(self, db):
        """Тест создания заказа"""
        # Создаем пользователя
        user = User(telegram_id=12345)
        db.add(user)
        db.flush()
        
        order = Order(
            order_number="ORD12345678",
            user_id=user.id,
            total_amount=2000.0,
            delivery_method="pickup",
            customer_name="Test Customer",
            customer_phone="+1234567890"
        )
        db.add(order)
        db.commit()
        
        assert order.id is not None
        assert order.order_number == "ORD12345678"
        assert order.user_id == user.id
        assert order.total_amount == 2000.0
        assert order.delivery_method == "pickup"
        assert order.customer_name == "Test Customer"
        assert order.customer_phone == "+1234567890"
        assert order.status == "pending"
        assert order.created_at is not None
    
    def test_order_item_creation(self, db):
        """Тест создания элемента заказа"""
        # Создаем пользователя и заказ
        user = User(telegram_id=12345)
        db.add(user)
        db.flush()
        
        order = Order(
            order_number="ORD12345678",
            user_id=user.id,
            total_amount=1000.0,
            customer_name="Test Customer",
            customer_phone="+1234567890"
        )
        db.add(order)
        db.flush()
        
        # Создаем категорию и товар
        category = Category(name="Тестовая категория")
        db.add(category)
        db.flush()
        
        product = Product(
            name="Тестовый товар",
            price=1000.0,
            category_id=category.id
        )
        db.add(product)
        db.flush()
        
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=1,
            price=1000.0
        )
        db.add(order_item)
        db.commit()
        
        assert order_item.id is not None
        assert order_item.order_id == order.id
        assert order_item.product_id == product.id
        assert order_item.quantity == 1
        assert order_item.price == 1000.0
    
    def test_relationships(self, db):
        """Тест связей между моделями"""
        # Создаем пользователя
        user = User(telegram_id=12345)
        db.add(user)
        db.flush()
        
        # Создаем корзину
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.flush()
        
        # Создаем категорию
        category = Category(name="Тестовая категория")
        db.add(category)
        db.flush()
        
        # Создаем товар
        product = Product(
            name="Тестовый товар",
            price=1000.0,
            category_id=category.id
        )
        db.add(product)
        db.flush()
        
        # Создаем элемент корзины
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            quantity=2
        )
        db.add(cart_item)
        db.commit()
        
        # Проверяем связи
        assert cart.user == user
        assert cart.items[0] == cart_item
        assert cart_item.cart == cart
        assert cart_item.product == product
        assert product.category == category
        assert category.products[0] == product
    
    def test_soft_delete_product(self, db):
        """Тест мягкого удаления товара"""
        # Создаем категорию и товар
        category = Category(name="Тестовая категория")
        db.add(category)
        db.flush()
        
        product = Product(
            name="Тестовый товар",
            price=1000.0,
            category_id=category.id
        )
        db.add(product)
        db.commit()
        
        # Мягкое удаление
        product.status = "inactive"
        db.commit()

        # Проверяем, что товар помечен как неактивный
        assert product.status == "inactive"

        # Проверяем, что товар не возвращается в активных
        active_products = db.query(Product).filter(Product.status == "active").all()
        assert len(active_products) == 0
    
    def test_order_status_enum(self, db):
        """Тест различных статусов заказа"""
        user = User(telegram_id=12345)
        db.add(user)
        db.flush()
        
        # Создаем заказы с разными статусами
        statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
        
        for i, status in enumerate(statuses):
            order = Order(
                order_number=f"ORD{i:08d}",
                user_id=user.id,
                total_amount=1000.0,
                status=status,
                customer_name="Test Customer",
                customer_phone="+1234567890"
            )
            db.add(order)
        
        db.commit()
        
        # Проверяем, что все статусы сохранились
        orders = db.query(Order).all()
        assert len(orders) == len(statuses)
        
        for order in orders:
            assert order.status in statuses
