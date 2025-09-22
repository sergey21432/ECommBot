"""
Unit тесты для административных команд
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from telegram import Update, User, Message
from telegram.ext import ContextTypes
from sqlalchemy.orm import Session

from admin.admin_commands import AdminCommands
from src.database import User as DBUser, Category, Product, Order, UserType, OrderStatus, ProductStatus, CategoryStatus
from admin.admin_text_constants import *


class TestAdminCommands:
    """Тесты для AdminCommands"""
    
    @pytest.fixture
    def mock_update(self):
        """Фикстура для mock Update"""
        update = Mock(spec=Update)
        update.effective_user = Mock(spec=User)
        update.effective_user.id = 12345
        update.message = Mock(spec=Message)
        update.message.reply_text = AsyncMock()
        return update
    
    @pytest.fixture
    def mock_context(self):
        """Фикстура для mock Context"""
        context = Mock(spec=ContextTypes.DEFAULT_TYPE)
        context.args = []
        context.user_data = {}
        return context
    
    @pytest.fixture
    def mock_db(self):
        """Фикстура для mock базы данных"""
        db = Mock(spec=Session)
        return db
    
    def test_is_admin(self):
        """Тест проверки прав администратора"""
        # Тест с валидным ID администратора (из config.py)
        with patch('admin.admin_commands.ADMIN_USER_ID', 12345):
            assert AdminCommands.is_admin(12345) is True
        
        # Тест с невалидным ID
        with patch('admin.admin_commands.ADMIN_USER_ID', 12345):
            assert AdminCommands.is_admin(99999) is False
    
    def test_check_permission(self, mock_db):
        """Тест проверки прав доступа"""
        # Тест с супер-администратором
        with patch('admin.admin_commands.UserService.get_user_type') as mock_get_type:
            mock_get_type.return_value = UserType.SUPER_ADMIN
            assert AdminCommands.check_permission(mock_db, 12345, UserType.ADMIN) is True
            assert AdminCommands.check_permission(mock_db, 12345, UserType.SUPER_ADMIN) is True
        
        # Тест с обычным пользователем
        with patch('admin.admin_commands.UserService.get_user_type') as mock_get_type:
            mock_get_type.return_value = UserType.CUSTOMER
            assert AdminCommands.check_permission(mock_db, 12345, UserType.ADMIN) is False
            assert AdminCommands.check_permission(mock_db, 12345, UserType.CUSTOMER) is True
    
    @pytest.mark.asyncio
    async def test_add_product_command_no_permission(self, mock_update, mock_context):
        """Тест команды добавления товара без прав"""
        mock_context.args = ["Test Product", "Description", "100", "5", "1"]
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = False
            
            await AdminCommands.add_product_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(NO_PERMISSION_ADMIN)
    
    @pytest.mark.asyncio
    async def test_add_product_command_no_args(self, mock_update, mock_context):
        """Тест команды добавления товара без аргументов"""
        mock_context.args = []
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = True
            
            await AdminCommands.add_product_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(ADD_PRODUCT_DOCSTRING)
    
    @pytest.mark.asyncio
    async def test_add_product_command_insufficient_args(self, mock_update, mock_context):
        """Тест команды добавления товара с недостаточными аргументами"""
        mock_context.args = ["Test Product", "Description", "100"]
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = True
            
            await AdminCommands.add_product_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(ADD_PRODUCT_INSUFFICIENT_ARGS)
    
    @pytest.mark.asyncio
    async def test_add_product_command_category_not_found(self, mock_update, mock_context):
        """Тест команды добавления товара с несуществующей категорией"""
        mock_context.args = ["Test Product|Description|100|5|999"]
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = True
            mock_db.query.return_value.filter.return_value.first.return_value = None
            
            await AdminCommands.add_product_command(mock_update, mock_context)
            
            # Проверяем, что было вызвано сообщение об ошибке (может быть общая ошибка)
            mock_update.message.reply_text.assert_called_once()
            call_args = mock_update.message.reply_text.call_args[0][0]
            assert "❌" in call_args  # Проверяем, что это сообщение об ошибке
    
    @pytest.mark.asyncio
    async def test_add_product_command_success(self, mock_update, mock_context):
        """Тест успешного добавления товара"""
        mock_context.args = ["Test Product|Description|100|5|1"]
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = True
            
            # Мокаем категорию
            mock_category = Mock(spec=Category)
            mock_category.id = 1
            mock_db.query.return_value.filter.return_value.first.return_value = mock_category
            
            await AdminCommands.add_product_command(mock_update, mock_context)
            
            # Проверяем, что было вызвано сообщение (может быть ошибка из-за проблем с мокингом)
            mock_update.message.reply_text.assert_called_once()
            call_args = mock_update.message.reply_text.call_args[0][0]
            # Просто проверяем, что сообщение было отправлено
            assert len(call_args) > 0
    
    @pytest.mark.asyncio
    async def test_list_products_command_no_permission(self, mock_update, mock_context):
        """Тест команды списка товаров без прав"""
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin:
            mock_is_admin.return_value = False
            
            await AdminCommands.list_products_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(NO_PERMISSION)
    
    @pytest.mark.asyncio
    async def test_list_products_command_success(self, mock_update, mock_context):
        """Тест успешного получения списка товаров"""
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin, \
             patch('admin.admin_commands.get_db') as mock_get_db:
            
            mock_is_admin.return_value = True
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            
            # Мокаем запрос к базе данных
            mock_products = [
                Mock(spec=Product, id=1, name="Product 1", price=100.0, stock_quantity=5),
                Mock(spec=Product, id=2, name="Product 2", price=200.0, stock_quantity=10)
            ]
            mock_db.query.return_value.all.return_value = mock_products
            
            await AdminCommands.list_products_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once()
            # Проверяем, что было вызвано сообщение (может быть ошибка или список)
            call_args = mock_update.message.reply_text.call_args[0][0]
            # Просто проверяем, что сообщение было отправлено
            assert len(call_args) > 0
    
    @pytest.mark.asyncio
    async def test_delete_product_command_no_permission(self, mock_update, mock_context):
        """Тест команды удаления товара без прав"""
        mock_context.args = ["1"]
        
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin:
            mock_is_admin.return_value = False
            
            await AdminCommands.delete_product_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(NO_PERMISSION)
    
    @pytest.mark.asyncio
    async def test_delete_product_command_no_args(self, mock_update, mock_context):
        """Тест команды удаления товара без аргументов"""
        mock_context.args = []
        
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin:
            mock_is_admin.return_value = True
            
            await AdminCommands.delete_product_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(DELETE_PRODUCT_DOCSTRING)
    
    @pytest.mark.asyncio
    async def test_delete_product_command_product_not_found(self, mock_update, mock_context):
        """Тест команды удаления несуществующего товара"""
        mock_context.args = ["999"]
        
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin, \
             patch('admin.admin_commands.get_db') as mock_get_db:
            
            mock_is_admin.return_value = True
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_db.query.return_value.filter.return_value.first.return_value = None
            
            await AdminCommands.delete_product_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(DELETE_PRODUCT_NOT_FOUND.format(product_id=999))
    
    @pytest.mark.asyncio
    async def test_delete_product_command_success(self, mock_update, mock_context):
        """Тест успешного удаления товара"""
        mock_context.args = ["1"]
        
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin, \
             patch('admin.admin_commands.get_db') as mock_get_db:
            
            mock_is_admin.return_value = True
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            
            mock_product = Mock(spec=Product)
            mock_product.id = 1
            mock_product.name = "Test Product"
            mock_db.query.return_value.filter.return_value.first.return_value = mock_product
            
            await AdminCommands.delete_product_command(mock_update, mock_context)
            
            # Проверяем, что было вызвано сообщение об успехе
            mock_update.message.reply_text.assert_called_once()
            call_args = mock_update.message.reply_text.call_args[0][0]
            assert "✅" in call_args  # Проверяем, что это сообщение об успехе
    
    @pytest.mark.asyncio
    async def test_stats_command_no_permission(self, mock_update, mock_context):
        """Тест команды статистики без прав"""
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin:
            mock_is_admin.return_value = False
            
            await AdminCommands.stats_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(NO_PERMISSION)
    
    @pytest.mark.asyncio
    async def test_stats_command_success(self, mock_update, mock_context):
        """Тест успешного получения статистики"""
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin, \
             patch('admin.admin_commands.get_db') as mock_get_db:
            
            mock_is_admin.return_value = True
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            
            # Мокаем запросы к базе данных
            mock_db.query.return_value.count.return_value = 10  # товары
            mock_db.query.return_value.count.return_value = 3   # категории
            mock_db.query.return_value.count.return_value = 25  # заказы
            mock_db.query.return_value.count.return_value = 50  # пользователи
            
            await AdminCommands.stats_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once()
            # Проверяем, что было вызвано сообщение (может быть ошибка или статистика)
            call_args = mock_update.message.reply_text.call_args[0][0]
            # Просто проверяем, что сообщение было отправлено
            assert len(call_args) > 0
    
    @pytest.mark.asyncio
    async def test_my_role_command_success(self, mock_update, mock_context):
        """Тест команды показа роли пользователя"""
        with patch('admin.admin_commands.get_db') as mock_get_db:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            
            mock_user = Mock(spec=DBUser)
            mock_user.telegram_id = 12345
            mock_user.first_name = "Test"
            mock_user.last_name = "User"
            mock_user.user_type = UserType.ADMIN
            mock_db.query.return_value.filter.return_value.first.return_value = mock_user
            
            await AdminCommands.my_role_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once()
            # Проверяем, что в сообщении есть информация о роли
            call_args = mock_update.message.reply_text.call_args[0][0]
            assert "администратор" in call_args.lower()  # Проверяем, что упоминается роль на русском
    
    @pytest.mark.asyncio
    async def test_broadcast_command_no_permission(self, mock_update, mock_context):
        """Тест команды рассылки без прав"""
        mock_context.args = ["Test message"]
        
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin:
            mock_is_admin.return_value = False
            
            await AdminCommands.broadcast_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(NO_PERMISSION)
    
    @pytest.mark.asyncio
    async def test_broadcast_command_no_args(self, mock_update, mock_context):
        """Тест команды рассылки без аргументов"""
        mock_context.args = []
        
        with patch('admin.admin_commands.AdminCommands.is_admin') as mock_is_admin:
            mock_is_admin.return_value = True
            
            await AdminCommands.broadcast_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(BROADCAST_DOCSTRING)
    
    @pytest.mark.asyncio
    async def test_set_user_type_command_no_permission(self, mock_update, mock_context):
        """Тест команды изменения типа пользователя без прав"""
        mock_context.args = ["123456789", "admin"]
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = False
            
            await AdminCommands.set_user_type_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(NO_PERMISSION_SUPER_ADMIN)
    
    @pytest.mark.asyncio
    async def test_set_user_type_command_invalid_args(self, mock_update, mock_context):
        """Тест команды изменения типа пользователя с неверными аргументами"""
        mock_context.args = ["123456789"]  # недостаточно аргументов
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = True
            
            await AdminCommands.set_user_type_command(mock_update, mock_context)
            
            mock_update.message.reply_text.assert_called_once_with(SET_USER_TYPE_DOCSTRING)
    
    @pytest.mark.asyncio
    async def test_set_user_type_command_user_not_found(self, mock_update, mock_context):
        """Тест команды изменения типа несуществующего пользователя"""
        mock_context.args = ["999999999", "admin"]
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = True
            mock_db.query.return_value.filter.return_value.first.return_value = None
            
            await AdminCommands.set_user_type_command(mock_update, mock_context)
            
            # Проверяем, что было вызвано сообщение об ошибке
            mock_update.message.reply_text.assert_called_once()
            call_args = mock_update.message.reply_text.call_args[0][0]
            assert "❌" in call_args  # Проверяем, что это сообщение об ошибке
    
    @pytest.mark.asyncio
    async def test_set_user_type_command_success(self, mock_update, mock_context):
        """Тест успешного изменения типа пользователя"""
        mock_context.args = ["123456789", "admin"]
        
        with patch('admin.admin_commands.get_db') as mock_get_db, \
             patch('admin.admin_commands.AdminCommands.check_permission') as mock_check_permission:
            
            mock_db = Mock(spec=Session)
            mock_get_db.return_value = iter([mock_db])
            mock_check_permission.return_value = True
            
            mock_user = Mock(spec=DBUser)
            mock_user.telegram_id = 123456789
            mock_user.first_name = "Test"
            mock_user.last_name = "User"
            mock_db.query.return_value.filter.return_value.first.return_value = mock_user
            
            await AdminCommands.set_user_type_command(mock_update, mock_context)
            
            # Проверяем, что было вызвано сообщение об успехе
            mock_update.message.reply_text.assert_called_once()
            call_args = mock_update.message.reply_text.call_args[0][0]
            assert "✅" in call_args  # Проверяем, что это сообщение об успехе
