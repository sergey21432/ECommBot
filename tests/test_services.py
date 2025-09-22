"""
Unit тесты для сервисов
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

from src.database import Base, User, Category, Product, Cart, CartItem, Order, OrderItem
from src.services import UserService, CategoryService, ProductService, CartService, OrderService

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

@pytest.fixture
def sample_user(db):
    """Фикстура для тестового пользователя"""
    user = User(
        telegram_id=12345,
        username="test_user",
        first_name="Test",
        last_name="User"
    )
    db.add(user)
    db.flush()
    
    # Создаем корзину для пользователя
    cart = Cart(user_id=user.id)
    db.add(cart)
    db.commit()
    
    return user

@pytest.fixture
def sample_category(db):
    """Фикстура для тестовой категории"""
    category = Category(
        name="Тестовая категория",
        description="Описание тестовой категории"
    )
    db.add(category)
    db.commit()
    return category

@pytest.fixture
def sample_product(db, sample_category):
    """Фикстура для тестового товара"""
    product = Product(
        name="Тестовый товар",
        description="Описание тестового товара",
        price=1000.0,
        stock_quantity=10,
        category_id=sample_category.id
    )
    db.add(product)
    db.commit()
    return product

class TestUserService:
    """Тесты для UserService"""
    
    def test_get_or_create_user_new(self, db):
        """Тест создания нового пользователя"""
        user = UserService.get_or_create_user(db, 12345, "test", "Test", "User")
        
        assert user.telegram_id == 12345
        assert user.username == "test"
        assert user.first_name == "Test"
        assert user.last_name == "User"
        assert user.id is not None
        
        # Проверяем, что создалась корзина
        cart = CartService.get_user_cart(db, user.id)
        assert cart is not None
        assert cart.user_id == user.id
    
    def test_get_or_create_user_existing(self, db, sample_user):
        """Тест получения существующего пользователя"""
        user = UserService.get_or_create_user(db, sample_user.telegram_id, "updated_username")
        
        assert user.id == sample_user.id
        assert user.telegram_id == sample_user.telegram_id
        assert user.username == "updated_username"
    
    def test_update_user_contact_info(self, db, sample_user):
        """Тест обновления контактной информации"""
        UserService.update_user_contact_info(db, sample_user.id, "+1234567890", "Test Address")
        
        updated_user = db.query(User).filter(User.id == sample_user.id).first()
        assert updated_user.phone == "+1234567890"
        assert updated_user.address == "Test Address"
    
    def test_is_admin(self, db, sample_user):
        """Тест проверки прав администратора"""
        # Обычный пользователь
        assert not UserService.is_admin(db, sample_user.telegram_id)
        
        # Делаем пользователя администратором
        sample_user.user_type = "admin"
        db.commit()

        assert UserService.is_admin(db, sample_user.telegram_id)

class TestCategoryService:
    """Тесты для CategoryService"""
    
    def test_get_active_categories(self, db, sample_category):
        """Тест получения активных категорий"""
        # Создаем неактивную категорию
        inactive_category = Category(
            name="Неактивная категория",
            status="inactive"
        )
        db.add(inactive_category)
        db.commit()
        
        categories = CategoryService.get_active_categories(db)
        
        assert len(categories) == 1
        assert categories[0].id == sample_category.id
        assert categories[0].status == "active"
    
    def test_get_category_by_id(self, db, sample_category):
        """Тест получения категории по ID"""
        category = CategoryService.get_category_by_id(db, sample_category.id)
        
        assert category is not None
        assert category.id == sample_category.id
        assert category.name == sample_category.name
    
    def test_get_category_by_id_not_found(self, db):
        """Тест получения несуществующей категории"""
        category = CategoryService.get_category_by_id(db, 999)
        assert category is None

class TestProductService:
    """Тесты для ProductService"""
    
    def test_get_products_by_category(self, db, sample_category, sample_product):
        """Тест получения товаров по категории"""
        # Создаем товар в другой категории
        other_category = Category(name="Другая категория")
        db.add(other_category)
        db.flush()
        
        other_product = Product(
            name="Другой товар",
            price=2000.0,
            category_id=other_category.id
        )
        db.add(other_product)
        db.commit()
        
        products = ProductService.get_products_by_category(db, sample_category.id)
        
        assert len(products) == 1
        assert products[0].id == sample_product.id
    
    def test_get_product_by_id(self, db, sample_product):
        """Тест получения товара по ID"""
        product = ProductService.get_product_by_id(db, sample_product.id)
        
        assert product is not None
        assert product.id == sample_product.id
        assert product.name == sample_product.name
    
    def test_search_products(self, db, sample_product):
        """Тест поиска товаров"""
        # Создаем товар с другим названием
        other_product = Product(
            name="Другой товар",
            price=2000.0,
            category_id=sample_product.category_id
        )
        db.add(other_product)
        db.commit()
        
        # Поиск по частичному совпадению
        products = ProductService.search_products(db, "Тест")
        assert len(products) == 1
        assert products[0].id == sample_product.id
        
        # Поиск без результатов
        products = ProductService.search_products(db, "Несуществующий")
        assert len(products) == 0

class TestCartService:
    """Тесты для CartService"""
    
    def test_add_to_cart(self, db, sample_user, sample_product):
        """Тест добавления товара в корзину"""
        success = CartService.add_to_cart(db, sample_user.id, sample_product.id, 2)
        
        assert success is True
        
        cart = CartService.get_user_cart(db, sample_user.id)
        assert len(cart.items) == 1
        assert cart.items[0].product_id == sample_product.id
        assert cart.items[0].quantity == 2
    
    def test_add_to_cart_existing_item(self, db, sample_user, sample_product):
        """Тест добавления существующего товара в корзину"""
        # Добавляем товар первый раз
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 2)
        
        # Добавляем тот же товар еще раз
        success = CartService.add_to_cart(db, sample_user.id, sample_product.id, 3)
        
        assert success is True
        
        cart = CartService.get_user_cart(db, sample_user.id)
        assert len(cart.items) == 1
        assert cart.items[0].quantity == 5  # 2 + 3
    
    def test_update_cart_item_quantity(self, db, sample_user, sample_product):
        """Тест обновления количества товара в корзине"""
        # Добавляем товар в корзину
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 2)
        
        cart = CartService.get_user_cart(db, sample_user.id)
        cart_item_id = cart.items[0].id
        
        # Обновляем количество
        success = CartService.update_cart_item_quantity(db, sample_user.id, cart_item_id, 5)
        
        assert success is True
        
        updated_cart = CartService.get_user_cart(db, sample_user.id)
        assert updated_cart.items[0].quantity == 5
    
    def test_remove_from_cart(self, db, sample_user, sample_product):
        """Тест удаления товара из корзины"""
        # Добавляем товар в корзину
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 2)
        
        cart = CartService.get_user_cart(db, sample_user.id)
        cart_item_id = cart.items[0].id
        
        # Удаляем товар
        success = CartService.remove_from_cart(db, sample_user.id, cart_item_id)
        
        assert success is True
        
        updated_cart = CartService.get_user_cart(db, sample_user.id)
        assert len(updated_cart.items) == 0
    
    def test_clear_cart(self, db, sample_user, sample_product):
        """Тест очистки корзины"""
        # Добавляем товар в корзину
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 2)
        
        # Очищаем корзину
        success = CartService.clear_cart(db, sample_user.id)
        
        assert success is True
        
        cart = CartService.get_user_cart(db, sample_user.id)
        assert len(cart.items) == 0
    
    def test_get_cart_total(self, db, sample_user, sample_product):
        """Тест подсчета общей стоимости корзины"""
        # Добавляем товар в корзину
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 3)
        
        total = CartService.get_cart_total(db, sample_user.id)
        
        expected_total = sample_product.price * 3
        assert total == expected_total

class TestOrderService:
    """Тесты для OrderService"""
    
    def test_generate_order_number(self):
        """Тест генерации номера заказа"""
        order_number = OrderService.generate_order_number()
        
        assert order_number.startswith("ORD")
        assert len(order_number) == 11  # "ORD" + 8 цифр
    
    def test_create_order(self, db, sample_user, sample_product):
        """Тест создания заказа"""
        # Добавляем товар в корзину
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 2)
        
        order = OrderService.create_order(
            db, sample_user.id,
            "pickup",
            "",
            "Test Customer",
            "+1234567890"
        )
        
        assert order is not None
        assert order.user_id == sample_user.id
        assert order.customer_name == "Test Customer"
        assert order.customer_phone == "+1234567890"
        assert order.delivery_method == "pickup"
        assert order.total_amount == sample_product.price * 2
        assert len(order.items) == 1
        assert order.items[0].product_id == sample_product.id
        assert order.items[0].quantity == 2
        
        # Проверяем, что корзина очистилась
        cart = CartService.get_user_cart(db, sample_user.id)
        assert len(cart.items) == 0
    
    def test_get_user_orders(self, db, sample_user, sample_product):
        """Тест получения заказов пользователя"""
        # Создаем заказ
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 1)
        OrderService.create_order(
            db, sample_user.id,
            "pickup", "", "Test Customer", "+1234567890"
        )
        
        orders = OrderService.get_user_orders(db, sample_user.id)
        
        assert len(orders) == 1
        assert orders[0].user_id == sample_user.id
    
    def test_update_order_status(self, db, sample_user, sample_product):
        """Тест обновления статуса заказа"""
        # Создаем заказ
        CartService.add_to_cart(db, sample_user.id, sample_product.id, 1)
        order = OrderService.create_order(
            db, sample_user.id,
            "pickup", "", "Test Customer", "+1234567890"
        )
        
        success = OrderService.update_order_status(db, order.id, "confirmed", "Test note")
        
        assert success is True
        
        updated_order = db.query(Order).filter(Order.id == order.id).first()
        assert updated_order.status == "confirmed"
        assert updated_order.notes == "Test note"
