# app/schemas/order.py
from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.order import OrderStatus, PaymentMethod

class OrderResponse(BaseModel):
    """订单响应模型"""
    message: str = "成功"
    data: Optional[Any] = None

class OrderListResponse(BaseModel):
    """订单列表响应模型"""
    orders: List[Any]
    total_count: int
    page: int
    page_size: int
    total_pages: int

class OrderStatsResponse(BaseModel):
    """订单统计响应模型"""
    total_orders: int
    pending_orders: int
    completed_amount: float
    verification_rate: float

class RefundRequest(BaseModel):
    """退款请求模型"""
    order_id: str = Field(..., description="订单ID")
    reason: str = Field(..., description="退款原因")
    explanation: Optional[str] = Field(None, description="详细说明")
    evidence_images: Optional[List[str]] = Field(None, description="证据图片")

class RefundApprovalRequest(BaseModel):
    """退款审批请求模型"""
    processed_by: str = Field(..., description="处理人员")
    reject_reason: Optional[str] = Field(None, description="拒绝原因")

class OrderTrendResponse(BaseModel):
    """订单趋势响应模型"""
    period: str
    trends: List[dict]

class ProductRankingResponse(BaseModel):
    """商品排行响应模型"""
    products: List[dict]

class DailyReportResponse(BaseModel):
    """日报表响应模型"""
    report_date: str
    total_orders: int
    verified_orders: int
    pending_orders: int
    refunded_orders: int
    total_amount: float
    verified_amount: float
    verification_rate: float
    payment_method_distribution: dict
    average_order_value: float
