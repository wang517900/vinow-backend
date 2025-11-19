print("Supabase URL:", os.getenv("SUPABASE_URL"))
print("Supabase KEY:", os.getenv("SUPABASE_SERVICE_KEY"))
# app/database/supabase_client.py
# ✅ 兼容 Supabase 2.3.1 最新稳定版

import os
import logging
from supabase import create_client, Client
from supabase import create_client, Client
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# 初始化日志
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# 直接从系统环境读取 .env 中的配置
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

def get_supabase() -> Client | None:
    """创建并返回一个 Supabase 客户端实例（稳定增强版）"""
    if not SUPABASE_URL or not SUPABASE_KEY:
        logger.error("❌ Supabase 配置缺失，请检查 .env 文件中的 SUPABASE_URL 和 SUPABASE_SERVICE_KEY")
        return None

    try:
        client = create_client(SUPABASE_URL, SUPABASE_KEY)
        # 测试连接
        _ = client.table("profiles").select("*").limit(1).execute()
        logger.info("✅ Supabase 客户端创建成功，并成功连接数据库")
        return client
    except Exception as e:
        logger.error(f"❌ Supabase 客户端创建失败: {e}")
        return None


class SupabaseClient:
    """Supabase客户端单例"""
    
    _instance: Client = None
    
    @classmethod
    def get_client(cls) -> Client:
        """获取Supabase客户端实例"""
        if cls._instance is None:
            try:
                cls._instance = create_client(
                    settings.SUPABASE_URL,
                    settings.SUPABASE_KEY
                )
                logger.info("Supabase客户端初始化成功")
            except Exception as e:
                logger.error(f"Supabase客户端初始化失败: {e}")
                raise
        return cls._instance

# 创建全局客户端实例
supabase: Client = SupabaseClient.get_client()

async def test_connection():
    """测试数据库连接"""
    try:
        result = supabase.table("orders").select("*").limit(1).execute()
        logger.info("数据库连接测试成功")
        return True
    except Exception as e:
        logger.error(f"数据库连接测试失败: {e}")
        return False