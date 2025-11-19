# app/api/orders.py
from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query, Depends
from app.services.order_service import order_service
from app.models.order import OrderInDB, OrderListItem, OrderStatus
from app.schemas.order import OrderResponse, OrderListResponse, OrderStatsResponse

router = APIRouter()

@router.get("/orders", response_model=OrderListResponse)
async def list_orders(
    merchant_id: str = Query(..., description="商家ID"),
    status: Optional[OrderStatus] = Query(None, description="订单状态"),
    start_date: Optional[datetime] = Query(None, description="开始时间"),
    end_date: Optional[datetime] = Query(None, description="结束时间"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词")
):
    """获取订单列表"""
    try:
        orders, total_count = await order_service.list_orders(
            merchant_id=merchant_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            page=page,
            page_size=page_size,
            search=search
        )
        
        return OrderListResponse(
            orders=orders,
            total_count=total_count,
            page=page,
            page_size=page_size,
            total_pages=(total_count + page_size - 1) // page_size
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取订单列表失败: {str(e)}")

@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str):
    """获取订单详情"""
    order = await order_service.get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    return OrderResponse(data=order)

@router.get("/orders/number/{order_number}", response_model=OrderResponse)
async def get_order_by_number(order_number: str):
    """根据订单号获取订单"""
    order = await order_service.get_order_by_number(order_number)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    return OrderResponse(data=order)

@router.put("/orders/{order_id}/status")
async def update_order_status(
    order_id: str,
    status: OrderStatus,
    refund_reason: Optional[str] = None
):
    """更新订单状态"""
    kwargs = {}
    if refund_reason:
        kwargs["refund_reason"] = refund_reason
    
    order = await order_service.update_order_status(order_id, status, **kwargs)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在或更新失败")
    
    return {"message": "订单状态更新成功", "data": order}

@router.get("/merchants/{merchant_id}/stats/today")
async def get_today_stats(merchant_id: str):
    """获取今日统计"""
    stats = await order_service.get_today_stats(merchant_id)
    return {"message": "获取统计成功", "data": stats}

@router.get("/merchants/{merchant_id}/orders/recent")
async def get_recent_orders(
    merchant_id: str,
    limit: int = Query(10, ge=1, le=50, description="返回数量")
):
    """获取最近订单"""
    orders = await order_service.get_recent_orders(merchant_id, limit)
    return {"message": "获取最近订单成功", "data": orders}