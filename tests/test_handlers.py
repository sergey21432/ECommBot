"""
Unit тесты для обработчиков
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from telegram import Update, User, Message, CallbackQuery, Chat
from telegram.ext import ContextTypes

from src.handlers import BotMessageHandler
from src.database import User as DBUser, Category, Product, Cart, CartItem

class TestBotMessageHandler:
    """Тесты для BotMessageHandler"""
    
    @pytest.fixture
    def message_handler(self):
        """Фикстура для BotMessageHandler"""
        return BotMessageHandler()
    
    @pytest.fixture
    def mock_update(self):
        """Фикстура для mock Update"""
        update = Mock(spec=Update)
        update.effective_user = Mock(spec=User)
        update.effective_user.id = 12345
        update.effective_user.username = "test_user"
        update.effective_user.first_name = "Test"
        update.effective_user.last_name = "User"
        return update
    
    @pytest.fixture
    def mock_context(self):
        """Фикстура для mock Context"""
        context = Mock(spec=ContextTypes.DEFAULT_TYPE)
        context.user_data = {}
        return context
    
    @pytest.fixture
    def mock_callback_query(self):
        """Фикстура для mock CallbackQuery"""
        callback_query = Mock(spec=CallbackQuery)
        callback_query.answer = AsyncMock()
        callback_query.edit_message_text = AsyncMock()
        return callback_query
    
    @pytest.mark.asyncio
    async def test_start_command_new_user(self, message_handler, mock_update, mock_context):
        """Тест команды /start для нового пользователя"""
        mock_update.message = Mock(spec=Message)
        mock_update.message.reply_text = AsyncMock()
        
        with patch('src.handlers.get_db') as mock_get_db, \
             patch('src.handlers.UserService.get_or_create_user') as mock_get_user:
            
            # Настраиваем моки
            mock_db = Mock()
            mock_get_db.return_value = iter([mock_db])
            
            mock_user = Mock()
            mock_user.id = 1
            mock_get_user.return_value = mock_user
            
            await message_handler.start_command(mock_update, mock_context)
            
            # Проверяем, что были вызваны нужные методы
            mock_get_user.assert_called_once_with(
                mock_db, 12345, "test_user", "Test", "User"
            )
            mock_update.message.reply_text.assert_called_once()
            
            # Проверяем, что состояние пользователя установлено
            assert message_handler.user_states[12345] == "main_menu"
    
    @pytest.mark.asyncio
    async def test_handle_text_message_catalog(self, message_handler, mock_update, mock_context):
        """Тест обработки текстового сообщения 'Каталог'"""
        mock_update.message = Mock(spec=Message)
        mock_update.message.text = "🛍️ Каталог"
        mock_update.message.reply_text = AsyncMock()
        
        with patch('src.handlers.get_db') as mock_get_db, \
             patch('src.handlers.CategoryService.get_active_categories') as mock_get_categories:
            
            # Настраиваем моки
            mock_db = Mock()
            mock_get_db.return_value = iter([mock_db])
            
            mock_categories = [Mock()]
            mock_categories[0].id = 1
            mock_categories[0].name = "Тестовая категория"
            mock_get_categories.return_value = mock_categories
            
            await message_handler.handle_text_message(mock_update, mock_context)
            
            # Проверяем, что был вызван метод показа категорий
            mock_get_categories.assert_called_once_with(mock_db)
            mock_update.message.reply_text.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_handle_text_message_cart(self, message_handler, mock_update, mock_context):
        """Тест обработки текстового сообщения 'Корзина'"""
        mock_update.message = Mock(spec=Message)
        mock_update.message.text = "🛒 Корзина"
        mock_update.message.reply_text = AsyncMock()
        
        with patch('src.handlers.get_db') as mock_get_db, \
             patch('src.handlers.UserService.get_or_create_user') as mock_get_user, \
             patch('src.handlers.CartService.get_user_cart') as mock_get_cart:
            
            # Настраиваем моки
            mock_db = Mock()
            mock_get_db.return_value = iter([mock_db])
            
            mock_user = Mock()
            mock_user.id = 1
            mock_get_user.return_value = mock_user
            
            mock_cart = Mock()
            mock_cart.items = []
            mock_get_cart.return_value = mock_cart
            
            await message_handler.handle_text_message(mock_update, mock_context)
            
            # Проверяем, что был вызван метод показа корзины
            mock_get_user.assert_called_once_with(mock_db, 12345)
            mock_get_cart.assert_called_once_with(mock_db, 1)
            mock_update.message.reply_text.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_handle_callback_query_category(self, message_handler, mock_update, mock_context):
        """Тест обработки callback запроса выбора категории"""
        mock_update.callback_query = Mock(spec=CallbackQuery)
        mock_update.callback_query.answer = AsyncMock()
        mock_update.callback_query.edit_message_text = AsyncMock()
        mock_update.callback_query.data = "category_1"
        
        with patch('src.handlers.get_db') as mock_get_db, \
             patch('src.handlers.CategoryService.get_category_by_id') as mock_get_category, \
             patch('src.handlers.ProductService.get_products_by_category') as mock_get_products:
            
            # Настраиваем моки
            mock_db = Mock()
            mock_get_db.return_value = iter([mock_db])
            
            mock_category = Mock()
            mock_category.id = 1
            mock_category.name = "Тестовая категория"
            mock_get_category.return_value = mock_category
            
            mock_products = []
            mock_get_products.return_value = mock_products
            
            await message_handler.handle_callback_query(mock_update, mock_context)
            
            # Проверяем, что были вызваны нужные методы
            mock_update.callback_query.answer.assert_called_once()
            mock_get_category.assert_called_once_with(mock_db, 1)
            mock_get_products.assert_called_once_with(mock_db, 1)
            mock_update.callback_query.edit_message_text.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_handle_callback_query_add_to_cart(self, message_handler, mock_update, mock_context):
        """Тест обработки callback запроса добавления в корзину"""
        mock_update.callback_query = Mock(spec=CallbackQuery)
        mock_update.callback_query.answer = AsyncMock()
        mock_update.callback_query.data = "add_to_cart_1"
        
        with patch('src.handlers.get_db') as mock_get_db, \
             patch('src.handlers.UserService.get_or_create_user') as mock_get_user, \
             patch('src.handlers.CartService.add_to_cart') as mock_add_to_cart, \
             patch.object(message_handler, 'show_product_detail') as mock_show_detail:
            
            # Настраиваем моки
            mock_db = Mock()
            mock_get_db.return_value = iter([mock_db])
            
            mock_user = Mock()
            mock_user.id = 1
            mock_get_user.return_value = mock_user
            
            mock_add_to_cart.return_value = True
            mock_show_detail.return_value = AsyncMock()
            
            await message_handler.handle_callback_query(mock_update, mock_context)
            
            # Проверяем, что были вызваны нужные методы
            assert mock_update.callback_query.answer.call_count >= 1
            mock_add_to_cart.assert_called_once_with(mock_db, 1, 1)
            mock_show_detail.assert_called_once_with(mock_update, mock_context, 1)
    
    @pytest.mark.asyncio
    async def test_handle_callback_query_back_to_main(self, message_handler, mock_update, mock_context):
        """Тест обработки callback запроса возврата в главное меню"""
        mock_update.callback_query = Mock(spec=CallbackQuery)
        mock_update.callback_query.answer = AsyncMock()
        mock_update.callback_query.edit_message_text = AsyncMock()
        mock_update.callback_query.data = "back"
        
        await message_handler.handle_callback_query(mock_update, mock_context)                                                                              

        # Проверяем, что был вызван answer и edit_message_text
        mock_update.callback_query.answer.assert_called_once()
        mock_update.callback_query.edit_message_text.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_handle_contact_input_name(self, message_handler, mock_update, mock_context):
        """Тест обработки ввода имени при оформлении заказа"""
        mock_update.message = Mock(spec=Message)
        mock_update.message.text = "Иван Иванов"
        mock_update.message.reply_text = AsyncMock()
        
        # Устанавливаем состояние ожидания контактных данных
        message_handler.user_states[12345] = "waiting_contact_pickup"
        mock_context.user_data['delivery_method'] = "pickup"
        
        await message_handler.handle_contact_input(mock_update, mock_context)
        
        # Проверяем, что имя сохранилось и состояние изменилось
        assert mock_context.user_data['customer_name'] == "Иван Иванов"
        assert message_handler.user_states[12345] == "waiting_phone_pickup"
        mock_update.message.reply_text.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_handle_contact_input_phone(self, message_handler, mock_update, mock_context):
        """Тест обработки ввода телефона при оформлении заказа"""
        mock_update.message = Mock(spec=Message)
        mock_update.message.text = "+1234567890"
        mock_update.message.reply_text = AsyncMock()
        
        # Устанавливаем состояние ожидания телефона
        message_handler.user_states[12345] = "waiting_phone_pickup"
        mock_context.user_data['delivery_method'] = "pickup"
        mock_context.user_data['customer_name'] = "Иван Иванов"
        
        with patch.object(message_handler, 'show_order_confirmation') as mock_show_confirmation:
            mock_show_confirmation.return_value = AsyncMock()
            
            await message_handler.handle_contact_input(mock_update, mock_context)
            
            # Проверяем, что телефон сохранился и вызвалось подтверждение заказа
            assert mock_context.user_data['customer_phone'] == "+1234567890"
            mock_show_confirmation.assert_called_once_with(mock_update, mock_context)
    
    def test_user_states_management(self, message_handler):
        """Тест управления состояниями пользователей"""
        # Проверяем, что состояния пусты изначально
        assert len(message_handler.user_states) == 0
        
        # Добавляем состояние
        message_handler.user_states[12345] = "main_menu"
        assert message_handler.user_states[12345] == "main_menu"
        
        # Изменяем состояние
        message_handler.user_states[12345] = "waiting_contact_pickup"
        assert message_handler.user_states[12345] == "waiting_contact_pickup"
        
        # Удаляем состояние
        del message_handler.user_states[12345]
        assert 12345 not in message_handler.user_states
