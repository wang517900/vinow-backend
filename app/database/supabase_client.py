print("Supabase URL:", os.getenv("SUPABASE_URL"))
print("Supabase KEY:", os.getenv("SUPABASE_SERVICE_KEY"))
# app/database/supabase_client.py
# ✅ 兼容 Supabase 2.3.1 最新稳定版

import os
import logging
from supabase import create_client, Client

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


# 在模块加载时创建全局客户端实例
supabase = get_supabase()

if not supabase:
    logger.warning("⚠️ 未能创建 Supabase 客户端，后续数据库请求可能失败")