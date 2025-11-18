import os 
from dotenv import load_dotenv 
 
load_dotenv() 
 
class Settings: 
    """应用配置类""" 
    APP_NAME: str = os.getenv("APP_NAME", "Vinow") 
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0") 
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development") 
    SUPABASE_URL: str = os.getenv("SUPABASE_URL") 
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY") 
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-this-in-production") 
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256") 
    HOST: str = os.getenv("HOST", "0.0.0.0") 
    PORT: int = int(os.getenv("PORT", "8000")) 
 
settings = Settings() 
