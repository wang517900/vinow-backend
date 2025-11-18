"""
应用配置模块 - 完全修复版
解决 pydantic-settings JSON 解析错误
"""
import os
import json
from typing import List, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class AppConfig:
    """应用配置类 - 简化版，避免 pydantic-settings 问题"""
    
    def __init__(self):
        # Supabase 配置
        self.SUPABASE_URL = os.getenv("SUPABASE_URL", "")
        self.SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")
        
        # 应用配置
        self.APP_NAME = "Vinow Backend API"
        self.APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
        
        # 安全配置
        self.JWT_EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", "15"))
        self.REFRESH_TOKEN_EXPIRES_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRES_DAYS", "7"))
        
        # CORS 配置 - 手动处理逗号分隔的字符串
        cors_origins_str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000")
        self.CORS_ORIGINS = [origin.strip() for origin in cors_origins_str.split(",")]
        
        # 验证配置
        self.validate_config()
    
    def validate_config(self):
        """验证必要配置是否设置"""
        if not self.SUPABASE_URL or not self.SUPABASE_SERVICE_KEY:
            raise ValueError("SUPABASE_URL 和 SUPABASE_SERVICE_KEY 必须配置在 .env 文件中")
        
        if not self.SUPABASE_URL.startswith("https://"):
            raise ValueError("SUPABASE_URL 格式不正确，应以 https:// 开头")
        
        print(f"✅ 配置加载成功 - {self.APP_NAME} v{self.APP_VERSION}")

# 创建全局配置实例
settings = AppConfig()