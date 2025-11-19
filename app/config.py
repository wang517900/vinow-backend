import os 
from dotenv import load_dotenv 
 
load_dotenv() 
# app/config.py
import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings: 
    """应用配置类""" 
    APP_NAME: str = os.getenv("APP_NAME", "Vinow") 
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0") 
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development") 
    SUPABASE_URL: str = os.getenv("SUPABASE_URL") 
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY") 
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-this-in-production") 
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256") 
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    HOST: str = os.getenv("HOST", "0.0.0.0") 
    PORT: int = int(os.getenv("PORT", "8000")) 
 
    settings = Settings() 

    
class Config: # 应用配置
    PROJECT_NAME: str = "商家订单管理系统"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # CORS配置
    CORS_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
class Config:
    case_sensitive = True

    settings = Settings()