# app/services/order_service.py
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.database import supabase
from app.models.order import OrderInDB, OrderCreate, OrderUpdate, OrderStatus, OrderListItem
from app.models.verification import VerificationRecordCreate
import logging

logger = logging.getLogger(__name__)

class OrderService:
    """订单服务类"""
    
    @staticmethod
    async def create_order(order_data: OrderCreate) -> Optional[OrderInDB]:
        """创建新订单"""
        try:
            # 生成订单数据
            order_dict = order_data.model_dump()
            order_dict["created_at"] = datetime.now().isoformat()
            order_dict["updated_at"] = datetime.now().isoformat()
            
            # 插入数据库
            response = supabase.table("orders").insert(order_dict).execute()
            
            if response.data:
                return OrderInDB(**response.data[0])
            return None
            
        except Exception as e:
            logger.error(f"创建订单失败: {e}")
            return None
    
    @staticmethod
    async def get_order_by_id(order_id: str) -> Optional[OrderInDB]:
        """根据ID获取订单"""
        try:
            response = supabase.table("orders").select("*").eq("id", order_id).execute()
            
            if response.data:
                return OrderInDB(**response.data[0])
            return None
            
        except Exception as e:
            logger.error(f"获取订单失败: {e}")
            return None
    
    @staticmethod
    async def get_order_by_number(order_number: str) -> Optional[OrderInDB]:
        """根据订单号获取订单"""
        try:
            response = supabase.table("orders").select("*").eq("order_number", order_number).execute()
            
            if response.data:
                return OrderInDB(**response.data[0])
            return None
            
        except Exception as e:
            logger.error(f"获取订单失败: {e}")
            return None
    
    @staticmethod
    async def list_orders(
        merchant_id: str,
        status: Optional[OrderStatus] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None
    ) -> tuple[List[OrderListItem], int]:
        """获取订单列表"""
        try:
            query = supabase.table("orders").select("*", count="exact").eq("merchant_id", merchant_id)
            
            # 状态筛选
            if status:
                query = query.eq("status", status)
            
            # 时间筛选
            if start_date:
                query = query.gte("created_at", start_date.isoformat())
            if end_date:
                query = query.lte("created_at", end_date.isoformat())
            
            # 搜索条件
            if search:
                query = query.or_(f"order_number.ilike.%{search}%,user_phone.ilike.%{search}%,product_name.ilike.%{search}%")
            
            # 分页和排序
            start_index = (page - 1) * page_size
            response = query.order("created_at", desc=True).range(start_index, start_index + page_size - 1).execute()
            
            orders = [OrderListItem(**item) for item in response.data]
            total_count = response.count or 0
            
            return orders, total_count
            
        except Exception as e:
            logger.error(f"获取订单列表失败: {e}")
            return [], 0
    
    @staticmethod
    async def update_order_status(order_id: str, status: OrderStatus, **kwargs) -> Optional[OrderInDB]:
        """更新订单状态"""
        try:
            update_data = {
                "status": status,
                "updated_at": datetime.now().isoformat()
            }
            
            # 根据状态设置特定时间字段
            if status == OrderStatus.VERIFIED:
                update_data["verified_at"] = datetime.now().isoformat()
            elif status == OrderStatus.REFUNDED:
                update_data["refunded_at"] = datetime.now().isoformat()
            
            # 添加其他更新字段
            update_data.update(kwargs)
            
            response = supabase.table("orders").update(update_data).eq("id", order_id).execute()
            
            if response.data:
                return OrderInDB(**response.data[0])
            return None
            
        except Exception as e:
            logger.error(f"更新订单状态失败: {e}")
            return None
    
    @staticmethod
    async def get_today_stats(merchant_id: str) -> Dict[str, Any]:
        """获取今日统计数据"""
        try:
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            today_end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
            
            # 今日订单总数
            total_response = supabase.table("orders").select("id", count="exact").eq("merchant_id", merchant_id).gte("created_at", today_start.isoformat()).lte("created_at", today_end.isoformat()).execute()
            
            # 待核销订单数
            pending_response = supabase.table("orders").select("id", count="exact").eq("merchant_id", merchant_id).eq("status", OrderStatus.PENDING).gte("created_at", today_start.isoformat()).lte("created_at", today_end.isoformat()).execute()
            
            # 已完成金额
            completed_response = supabase.table("orders").select("paid_amount").eq("merchant_id", merchant_id).eq("status", OrderStatus.VERIFIED).gte("created_at", today_start.isoformat()).lte("created_at", today_end.isoformat()).execute()
            
            total_orders = total_response.count or 0
            pending_orders = pending_response.count or 0
            completed_amount = sum(item["paid_amount"] for item in completed_response.data)
            
            # 计算核销率
            verification_rate = 0
            if total_orders > 0:
                verified_orders = total_orders - pending_orders
                verification_rate = round((verified_orders / total_orders) * 100, 2)
            
            return {
                "total_orders": total_orders,
                "pending_orders": pending_orders,
                "completed_amount": completed_amount,
                "verification_rate": verification_rate
            }
            
        except Exception as e:
            logger.error(f"获取今日统计失败: {e}")
            return {
                "total_orders": 0,
                "pending_orders": 0,
                "completed_amount": 0,
                "verification_rate": 0
            }
    
    @staticmethod
    async def get_recent_orders(merchant_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近订单"""
        try:
            response = supabase.table("orders").select("order_number, product_name, paid_amount, created_at").eq("merchant_id", merchant_id).order("created_at", desc=True).limit(limit).execute()
            
            return response.data
            
        except Exception as e:
            logger.error(f"获取最近订单失败: {e}")
            return []

order_service = OrderService()"""商家系统 - order_service"""

# TODO: 实现商家系统相关功能
