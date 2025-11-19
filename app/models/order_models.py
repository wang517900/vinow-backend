# app/models/order.py
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum

class OrderStatus(str, Enum):
    """订单状态枚举"""
    PENDING = "pending"           # 待核销
    VERIFIED = "verified"         # 已核销
    REFUNDING = "refunding"       # 退款中
    REFUNDED = "refunded"         # 已退款
    COMPLETED = "completed"       # 已完成
    CANCELLED = "cancelled"       # 已取消

class PaymentMethod(str, Enum):
    """支付方式枚举"""
    MOMO = "momo"
    ZALO_PAY = "zalo_pay"
    CASH = "cash"
    BANK_CARD = "bank_card"
    CREDIT_CARD = "credit_card"

class OrderBase(BaseModel):
    """订单基础模型"""
    order_number: str = Field(..., description="订单号")
    user_id: str = Field(..., description="用户ID")
    user_phone: str = Field(..., description="用户手机号")
    user_name: str = Field(..., description="用户姓名")
    
    product_name: str = Field(..., description="商品名称")
    product_id: str = Field(..., description="商品ID")
    quantity: int = Field(1, description="购买数量")
    unit_price: float = Field(..., description="商品单价")
    total_amount: float = Field(..., description="订单总金额")
    discount_amount: float = Field(0.0, description="优惠金额")
    paid_amount: float = Field(..., description="实付金额")
    
    payment_method: PaymentMethod = Field(..., description="支付方式")
    status: OrderStatus = Field(OrderStatus.PENDING, description="订单状态")
    
    verification_code: str = Field(..., description="核销码")
    merchant_id: str = Field(..., description="商家ID")
    store_id: str = Field(..., description="门店ID")

class OrderCreate(OrderBase):
    """创建订单模型"""
    pass

class OrderUpdate(BaseModel):
    """更新订单模型"""
    status: Optional[OrderStatus] = None
    verification_code: Optional[str] = None
    refund_reason: Optional[str] = None

class OrderInDB(OrderBase):
    """数据库中的订单模型"""
    id: str = Field(..., description="订单ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    verified_at: Optional[datetime] = Field(None, description="核销时间")
    refunded_at: Optional[datetime] = Field(None, description="退款时间")
    
    class Config:
        from_attributes = True

class OrderListItem(BaseModel):
    """订单列表项模型"""
    id: str
    order_number: str
    user_name: str
    user_phone: str
    product_name: str
    quantity: int
    total_amount: float
    paid_amount: float
    status: OrderStatus
    payment_method: PaymentMethod
    created_at: datetime
    verified_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True"""商家系统 - order_models"""

# TODO: 实现商家系统相关功能
