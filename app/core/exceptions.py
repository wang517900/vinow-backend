from fastapi import HTTPException 
 
class AppException(HTTPException): 
    def __init__(self, message: str, status_code: int = 400): 
        super().__init__(status_code=status_code, detail=message) 
 
class ValidationError(AppException): 
    def __init__(self, message: str = "数据验证失败"): 
        super().__init__(message, 400) 
 
class AuthenticationError(AppException): 
    def __init__(self, message: str = "认证失败"): 
        super().__init__(message, 401) 
