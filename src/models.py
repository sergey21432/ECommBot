"""
Pydantic модели для валидации данных
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    """Статусы заказа"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class DeliveryMethod(str, Enum):
    """Способы доставки"""
    PICKUP = "pickup"
    COURIER = "courier"
    POST = "post"

class CategoryCreate(BaseModel):
    """Модель для создания категории"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None

class CategoryResponse(BaseModel):
    """Модель ответа с категорией"""
    id: int
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    """Модель для создания товара"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    stock_quantity: int = Field(0, ge=0)
    image_url: Optional[str] = None
    category_id: int

class ProductResponse(BaseModel):
    """Модель ответа с товаром"""
    id: int
    name: str
    description: Optional[str]
    price: float
    stock_quantity: int
    image_url: Optional[str]
    is_active: bool
    category_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    """Модель для создания пользователя"""
    telegram_id: int
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class UserResponse(BaseModel):
    """Модель ответа с пользователем"""
    id: int
    telegram_id: int
    username: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    phone: Optional[str]
    address: Optional[str]
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class CartItemCreate(BaseModel):
    """Модель для добавления товара в корзину"""
    product_id: int
    quantity: int = Field(1, ge=1)

class CartItemResponse(BaseModel):
    """Модель ответа с элементом корзины"""
    id: int
    product_id: int
    quantity: int
    product: ProductResponse
    
    class Config:
        from_attributes = True

class CartResponse(BaseModel):
    """Модель ответа с корзиной"""
    id: int
    user_id: int
    items: List[CartItemResponse]
    total_amount: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    """Модель для создания заказа"""
    delivery_method: DeliveryMethod
    delivery_address: Optional[str] = None
    customer_name: str = Field(..., min_length=1, max_length=200)
    customer_phone: str = Field(..., min_length=10, max_length=20)
    notes: Optional[str] = None

class OrderItemResponse(BaseModel):
    """Модель ответа с элементом заказа"""
    id: int
    product_id: int
    quantity: int
    price: float
    product: ProductResponse
    
    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    """Модель ответа с заказом"""
    id: int
    order_number: str
    user_id: int
    status: OrderStatus
    total_amount: float
    delivery_method: Optional[str]
    delivery_address: Optional[str]
    customer_name: str
    customer_phone: str
    notes: Optional[str]
    items: List[OrderItemResponse]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class OrderUpdate(BaseModel):
    """Модель для обновления заказа"""
    status: Optional[OrderStatus] = None
    notes: Optional[str] = None
