# tests/test_data.py
import asyncio
from datetime import datetime, timedelta
from app.services.order_service import order_service
from app.models.order import OrderCreate, OrderStatus, PaymentMethod
import random

# 测试数据
TEST_MERCHANT_ID = "merchant_001"
TEST_STORE_ID = "store_001"
TEST_PRODUCTS = [
    "越南春卷套餐",
    "河内牛肉粉", 
    "顺化牛肉米线",
    "烤猪肉米线",
    "越南咖啡",
    "水果沙拉",
    "炸春卷",
    "越南法棍三明治"
]

def generate_phone_number():
    """生成随机手机号"""
    return f"09{random.randint(10000000, 99999999)}"

def generate_order_number():
    """生成订单号"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = ''.join(random.choices('0123456789', k=6))
    return f"ORD{timestamp}{random_str}"

def generate_verification_code():
    """生成核销码"""
    return ''.join(random.choices('ABCDEFGHJKLMNPQRSTUVWXYZ23456789', k=6))

async def create_test_orders(count: int = 50):
    """创建测试订单"""
    orders_created = 0
    
    for i in range(count):
        try:
            # 随机生成订单数据
            product_name = random.choice(TEST_PRODUCTS)
            unit_price = random.randint(50000, 200000)
            quantity = random.randint(1, 3)
            total_amount = unit_price * quantity
            discount = random.randint(0, 20000)
            paid_amount = total_amount - discount
            
            # 随机状态分布
            status_weights = [0.4, 0.3, 0.1, 0.1, 0.1]  # 待核销40%，已核销30%，其他30%
            status = random.choices(
                [OrderStatus.PENDING, OrderStatus.VERIFIED, OrderStatus.REFUNDING, OrderStatus.REFUNDED, OrderStatus.COMPLETED],
                weights=status_weights
            )[0]
            
            order_data = OrderCreate(
                order_number=generate_order_number(),
                user_id=f"user_{random.randint(1000, 9999)}",
                user_phone=generate_phone_number(),
                user_name=f"用户{random.randint(1000, 9999)}",
                product_name=product_name,
                product_id=f"product_{random.randint(1, 100)}",
                quantity=quantity,
                unit_price=unit_price,
                total_amount=total_amount,
                discount_amount=discount,
                paid_amount=paid_amount,
                payment_method=random.choice(list(PaymentMethod)),
                status=status,
                verification_code=generate_verification_code(),
                merchant_id=TEST_MERCHANT_ID,
                store_id=TEST_STORE_ID
            )
            
            order = await order_service.create_order(order_data)
            if order:
                orders_created += 1
                print(f"创建订单: {order.order_number} - {order.product_name} - {order.status}")
            
        except Exception as e:
            print(f"创建订单失败: {e}")
    
    print(f"成功创建 {orders_created} 个测试订单")

if __name__ == "__main__":
    asyncio.run(create_test_orders(50))