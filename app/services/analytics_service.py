# app/services/analytics_service.py
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.database import supabase
from app.models.order import OrderStatus
import logging

logger = logging.getLogger(__name__)

class AnalyticsService:
    """数据分析服务类"""
    
    @staticmethod
    async def get_order_trends(
        merchant_id: str, 
        days: int = 30
    ) -> Dict[str, Any]:
        """获取订单趋势数据"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # 获取每日订单数据
            response = supabase.table("orders").select("created_at, status, paid_amount").eq("merchant_id", merchant_id).gte("created_at", start_date.isoformat()).lte("created_at", end_date.isoformat()).execute()
            
            # 按日期分组统计
            daily_stats = {}
            for order in response.data:
                order_date = datetime.fromisoformat(order["created_at"]).strftime("%Y-%m-%d")
                if order_date not in daily_stats:
                    daily_stats[order_date] = {
                        "date": order_date,
                        "total_orders": 0,
                        "completed_orders": 0,
                        "total_amount": 0
                    }
                
                daily_stats[order_date]["total_orders"] += 1
                daily_stats[order_date]["total_amount"] += order.get("paid_amount", 0)
                
                if order["status"] == OrderStatus.VERIFIED:
                    daily_stats[order_date]["completed_orders"] += 1
            
            # 转换为列表并按日期排序
            trends_data = sorted(daily_stats.values(), key=lambda x: x["date"])
            
            return {
                "period": f"最近{days}天",
                "trends": trends_data
            }
            
        except Exception as e:
            logger.error(f"获取订单趋势失败: {e}")
            return {"period": f"最近{days}天", "trends": []}
    
    @staticmethod
    async def get_verification_hourly_stats(merchant_id: str, days: int = 7) -> Dict[str, Any]:
        """获取核销时间段分布"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            response = supabase.table("verification_records").select("created_at").eq("merchant_id", merchant_id).gte("created_at", start_date.isoformat()).execute()
            
            # 按小时统计
            hourly_stats = {f"{i:02d}:00": 0 for i in range(24)}
            
            for record in response.data:
                hour = datetime.fromisoformat(record["created_at"]).strftime("%H:00")
                hourly_stats[hour] = hourly_stats.get(hour, 0) + 1
            
            return {
                "hourly_distribution": [
                    {"hour": hour, "count": count} 
                    for hour, count in hourly_stats.items()
                ]
            }
            
        except Exception as e:
            logger.error(f"获取核销时间段分布失败: {e}")
            return {"hourly_distribution": []}
    
    @staticmethod
    async def get_top_products(
        merchant_id: str, 
        limit: int = 10, 
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """获取热销商品排行"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            # 获取商品销售数据
            response = supabase.table("orders").select("product_name, product_id, quantity, paid_amount").eq("merchant_id", merchant_id).eq("status", OrderStatus.VERIFIED).gte("verified_at", start_date.isoformat()).execute()
            
            # 统计商品销售
            product_stats = {}
            for order in response.data:
                product_id = order["product_id"]
                if product_id not in product_stats:
                    product_stats[product_id] = {
                        "product_id": product_id,
                        "product_name": order["product_name"],
                        "total_quantity": 0,
                        "total_amount": 0,
                        "order_count": 0
                    }
                
                product_stats[product_id]["total_quantity"] += order["quantity"]
                product_stats[product_id]["total_amount"] += order["paid_amount"]
                product_stats[product_id]["order_count"] += 1
            
            # 按销售金额排序
            sorted_products = sorted(
                product_stats.values(), 
                key=lambda x: x["total_amount"], 
                reverse=True
            )
            
            return sorted_products[:limit]
            
        except Exception as e:
            logger.error(f"获取热销商品失败: {e}")
            return []
    
    @staticmethod
    async def get_daily_report(merchant_id: str, report_date: Optional[datetime] = None) -> Dict[str, Any]:
        """获取日报表"""
        try:
            if not report_date:
                report_date = datetime.now()
            
            start_of_day = report_date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = report_date.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            # 获取当日订单数据
            orders_response = supabase.table("orders").select("*").eq("merchant_id", merchant_id).gte("created_at", start_of_day.isoformat()).lte("created_at", end_of_day.isoformat()).execute()
            
            # 计算各项指标
            total_orders = len(orders_response.data)
            verified_orders = len([o for o in orders_response.data if o["status"] == OrderStatus.VERIFIED])
            pending_orders = len([o for o in orders_response.data if o["status"] == OrderStatus.PENDING])
            refunded_orders = len([o for o in orders_response.data if o["status"] == OrderStatus.REFUNDED])
            
            total_amount = sum(o["paid_amount"] for o in orders_response.data)
            verified_amount = sum(o["paid_amount"] for o in orders_response.data if o["status"] == OrderStatus.VERIFIED)
            
            # 支付方式分布
            payment_methods = {}
            for order in orders_response.data:
                method = order["payment_method"]
                payment_methods[method] = payment_methods.get(method, 0) + 1
            
            return {
                "report_date": report_date.strftime("%Y-%m-%d"),
                "total_orders": total_orders,
                "verified_orders": verified_orders,
                "pending_orders": pending_orders,
                "refunded_orders": refunded_orders,
                "total_amount": total_amount,
                "verified_amount": verified_amount,
                "verification_rate": round((verified_orders / total_orders * 100), 2) if total_orders > 0 else 0,
                "payment_method_distribution": payment_methods,
                "average_order_value": round(total_amount / total_orders, 2) if total_orders > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"生成日报表失败: {e}")
            return {}
    
    @staticmethod
    async def export_orders_data(
        merchant_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        format: str = "excel"
    ) -> Dict[str, Any]:
        """导出订单数据"""
        try:
            query = supabase.table("orders").select("*").eq("merchant_id", merchant_id)
            
            if start_date:
                query = query.gte("created_at", start_date.isoformat())
            if end_date:
                query = query.lte("created_at", end_date.isoformat())
            
            response = query.execute()
            
            # 这里可以集成pandas进行数据导出
            # 简化版本，返回原始数据
            return {
                "total_orders": len(response.data),
                "data": response.data,
                "exported_at": datetime.now().isoformat(),
                "format": format
            }
            
        except Exception as e:
            logger.error(f"导出订单数据失败: {e}")
            return {"total_orders": 0, "data": [], "error": str(e)}

analytics_service = AnalyticsService()"""商家系统 - analytics_service"""

# TODO: 实现商家系统相关功能
