from datetime import datetime, timedelta 
from jose import JWTError, jwt 
from passlib.context import CryptContext 
from app.config import settings 
 
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto") 
 
def create_access_token(data: dict, expires_delta: timedelta = None): 
    to_encode = data.copy() 
    if expires_delta: 
        expire = datetime.utcnow() + expires_delta 
    else: 
        expire = datetime.utcnow() + timedelta(days=7) 
    to_encode.update({"exp": expire}) 
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM) 
 
def verify_password(plain_password: str, hashed_password: str) -
    return pwd_context.verify(plain_password, hashed_password) 
 
def get_password_hash(password: str) -
    return pwd_context.hash(password) 
