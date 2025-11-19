# -*- coding: utf-8 -*-
"""
Vinow 后端应用 
"""
import os
import time
import uvicorn
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv

# 显式导入路由模块
from app.routers import product_router

# ---------------------------
# 加载环境变量（只加载一次）
# ---------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(BASE_DIR, ".env")
if os.path.exists(env_path):
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()  # fallback

# 启动时间，用于 uptime 统计
APP_START_TIME = datetime.now(timezone.utc)

# ---------------------------
# 应用生命周期
# ---------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理：启动时检查、日志与目录创建。"""
    startup_time = datetime.now(timezone.utc)
    print("🚀 启动 Vinow 后端服务器")
    print("📋 版本: v1.7.1 - 完整用户系统（优化版）")
    print("🔧 环境:", os.getenv("ENVIRONMENT", "development"))
    print("🌐 API文档: http://localhost:8000/docs")
    print("📊 健康检查: http://localhost:8000/health")
    print("=" * 50)

    # 验证关键环境变量（打印但不强制退出，以便测试）
    required_env_vars = ["SUPABASE_URL", "SUPABASE_SERVICE_KEY"]
    missing_vars = [v for v in required_env_vars if not os.getenv(v)]
    if missing_vars:
        print("⚠️  警告: 以下环境变量未设置:", missing_vars)
    else:
        print("✅ 所有必需环境变量已配置")

    # 列出加载模块（方便日志）
    modules = [
        "v1.0.0 - 用户认证系统",
        "v1.1.0 - 用户资料管理",
        "v1.2.0 - 用户互动数据",
        "v1.3.0 - 订单中心",
        "v1.4.0 - 评价系统",
        "v1.5.0 - 数据分析",
        "v1.6.0 - 支付集成",
        "v1.7.0 - 高级功能",
        "v1.7.1 - 商家管理系统"
    ]
    print("✅ 已加载功能模块:")
    for m in modules:
        print("   ", m)

    # 创建必须目录（若不存在）
    required_dirs = [
        os.path.join(BASE_DIR, "uploads", "avatars"),
        os.path.join(BASE_DIR, "uploads", "reviews"),
        os.path.join(BASE_DIR, "uploads", "payments"),
        os.path.join(BASE_DIR, "logs"),
        os.path.join(BASE_DIR, "temp"),
        os.path.join(BASE_DIR, "uploads", "merchants"),
        os.path.join(BASE_DIR, "static"),
    ]
    for d in required_dirs:
        try:
            os.makedirs(d, exist_ok=True)
            print(f"📁 创建目录或已存在: {d}")
        except Exception as e:
            print(f"⚠️ 无法创建目录 {d}: {e}")

    print(f"⏰ 启动完成时间: {startup_time.isoformat()}")
    print("=" * 50)

    yield  # 应用运行时

    # 关闭时打印运行时长
    shutdown_time = datetime.now(timezone.utc)
    uptime = shutdown_time - startup_time
    print("🛑 应用关闭")
    print(f"⏰ 运行时长: {uptime}")
    print(f"📅 关闭时间: {shutdown_time.isoformat()}")

# ---------------------------
# 创建 FastAPI app
# ---------------------------
app = FastAPI(
    title="Vinow Backend API",
    description="越南本地生活平台 - 完整用户系统 v1.7.1 (优化版)",
    version="1.7.1",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# ---------------------------
# CORS 中间件
# ---------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产请改成具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------
# 静态目录挂载（确保目录存在）
# ---------------------------
# 上面 lifespan 已确保 static/uploads 目录存在，防止挂载出错
try:
    app.mount("/uploads", StaticFiles(directory=os.path.join(BASE_DIR, "uploads")), name="uploads")
    app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
except Exception as e:
    # 仅记录，不阻止应用启动（方便本地调试）
    print(f"⚠️ 挂载静态目录失败: {e}")

# ---------------------------
# 动态注册路由模块（同时保留显式 product_router 注册）
# ---------------------------
def register_routes() -> bool:
    """
    尝试动态导入并注册预定义模块路径中的 router 对象。
    返回 True/False 表示必需模块是否全部加载成功。
    """
    modules = [
        # module_path, router_attr_name, module_display_name, required
        ("app.auth.router", "router", "认证系统", True),
        ("app.users.router", "router", "用户资料管理", True),
        ("app.interactions.router", "router", "用户互动数据", False),
        ("app.orders.router", "router", "订单中心", True),
        ("app.reviews.router", "router", "评价系统", False),
        ("app.analytics.router", "router", "数据分析", False),
        ("app.payment.router", "router", "支付集成", True),
        ("app.notifications.router", "router", "高级功能", False),
        # 这里仍然保留对 marketing_router 的尝试注册
        ("app.routers.marketing_router", "router", "商家管理系统", True),
        # 添加商品路由模块
        ("app.routers.product_router", "router", "商品管理系统", True),
    ]

    total = len(modules)
    success = 0
    required_success = 0
    required_total = sum(1 for _, _, _, r in modules if r)

    print("📡 开始注册路由模块...")
    for module_path, router_attr, display_name, required in modules:
        try:
            module = __import__(module_path, fromlist=[router_attr])
            router_obj = getattr(module, router_attr)
            app.include_router(router_obj)
            success += 1
            if required:
                required_success += 1
            status = "✅" if required else "☑️"
            print(f"   {status} {display_name} - 注册成功 ({module_path})")
        except ImportError as ie:
            msg = f"导入失败: {ie}"
            if required:
                print(f"   ❌ {display_name} - {msg}")
            else:
                print(f"   ⚠️  {display_name} - 可选模块导入失败: {msg}")
        except AttributeError as ae:
            msg = f"路由获取失败: {ae}"
            if required:
                print(f"   ❌ {display_name} - {msg}")
            else:
                print(f"   ⚠️  {display_name} - 可选模块路由获取失败: {msg}")
        except Exception as e:
            msg = f"注册失败: {e}"
            if required:
                print(f"   ❌ {display_name} - {msg}")
            else:
                print(f"   ⚠️  {display_name} - 可选模块注册失败: {msg}")

    print(f"📊 路由注册完成: 成功 {success}/{total} 个 (必需 {required_success}/{required_total})")
    if required_success < required_total:
        print("🚨 警告: 部分必需模块加载失败，应用可能无法正常工作")
        return False
    return True

# 先注册动态模块
routes_registered = register_routes()

# 显式注册顶部导入的 product_router（以避免遗漏）
try:
    # 检查是否已经注册了相同前缀的路由，避免重复注册
    product_router_registered = any(
        hasattr(route, 'path') and route.path.startswith('/api/products') 
        for route in app.routes
    )
    
    if not product_router_registered and hasattr(product_router, "router"):
        app.include_router(product_router.router, prefix="/api/products", tags=["商品管理"])
        print("   ✅ 显式注册 product_router 成功")
    else:
        print("   ℹ️  product_router 已经注册或不需要额外注册")
except Exception as e:
    print(f"   ⚠️ product_router 注册失败或已注册: {e}")

# ---------------------------
# 基础端点
# ---------------------------
@app.get("/", tags=["根目录"])
async def root():
    current_time = datetime.now(timezone.utc)
    uptime = current_time - APP_START_TIME
    return {
        "message": "Vinow Backend API",
        "version": "1.7.1",
        "status": "running" if routes_registered else "degraded",
        "description": "越南本地生活平台完整用户系统",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "timestamp": current_time.isoformat(),
        "uptime_seconds": int(uptime.total_seconds()),
        "docs_url": "/docs",
        "health_check": "/health"
    }

@app.get("/health", tags=["健康检查"])
async def health_check():
    current_time = datetime.now(timezone.utc)
    uptime = current_time - APP_START_TIME
    health_status = {
        "status": "healthy",
        "timestamp": current_time.isoformat(),
        "version": "1.7.1",
        "uptime_seconds": int(uptime.total_seconds()),
        "services": {
            "api": "healthy",
            "database": "unknown",
            "routes": "healthy" if routes_registered else "degraded"
        },
        "environment": os.getenv("ENVIRONMENT", "development")
    }
    if not routes_registered:
        health_status["status"] = "degraded"
        health_status["message"] = "部分路由模块加载失败"
    return health_status

@app.get("/api/version", tags=["API信息"])
async def api_version():
    current_time = datetime.now(timezone.utc)
    return {
        "current_version": "v1.7.1",
        "min_supported_version": "v1.0.0",
        "release_date": "2024-01-01",
        "changelog": {
            "v1.0.0": "用户认证基础版",
            "v1.1.0": "用户资料管理",
            "v1.2.0": "用户互动数据",
            "v1.3.0": "订单中心",
            "v1.4.0": "评价系统",
            "v1.5.0": "数据分析系统",
            "v1.6.0": "支付集成",
            "v1.7.0": "高级功能",
            "v1.7.1": "系统优化和稳定性改进，集成商家管理系统"
        },
        "timestamp": current_time.isoformat()
    }

# ---------------------------
# 开发调试端点（只在开发方便查看）
# ---------------------------
@app.get("/debug/routes", tags=["开发调试"])
async def debug_routes():
    current_time = datetime.now(timezone.utc)
    routes_info = []
    for route in app.routes:
        route_info = {
            "path": getattr(route, "path", None),
            "methods": getattr(route, "methods", None),
            "name": getattr(route, "name", None)
        }
        route_info = {k: v for k, v in route_info.items() if v is not None}
        if route_info:
            routes_info.append(route_info)
    return {"total_routes": len(routes_info), "timestamp": current_time.isoformat(), "routes": routes_info}

@app.get("/debug/config", tags=["开发调试"])
async def debug_config():
    current_time = datetime.now(timezone.utc)
    supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
    supabase_key_display = "未设置"
    if supabase_key:
        supabase_key_display = "已设置"
        if os.getenv("ENVIRONMENT") == "development":
            supabase_key_display += f" ({supabase_key[:10]}...)" if len(supabase_key) > 10 else f" ({supabase_key})"
    return {
        "environment": os.getenv("ENVIRONMENT", "development"),
        "supabase_url": os.getenv("SUPABASE_URL", "未设置"),
        "supabase_key": supabase_key_display,
        "cors_origins": ["*"],
        "static_files_mounted": True,
        "timestamp": current_time.isoformat(),
        "python_version": os.getenv("PYTHON_VERSION", "未知")
    }

@app.get("/debug/status", tags=["开发调试"])
async def debug_status():
    current_time = datetime.now(timezone.utc)
    uptime = current_time - APP_START_TIME
    return {
        "application": {
            "name": "Vinow Backend",
            "version": "1.7.1",
            "status": "running" if routes_registered else "degraded",
            "start_time": APP_START_TIME.isoformat(),
            "current_time": current_time.isoformat(),
            "uptime_seconds": int(uptime.total_seconds()),
            "uptime_human": str(uptime)
        },
        "system": {
            "routes_registered": routes_registered,
            "environment": os.getenv("ENVIRONMENT", "development"),
            "timezone": "UTC"
        },
        "timestamp": current_time.isoformat()
    }

# ---------------------------
# 异常处理
# ---------------------------
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    current_time = datetime.now(timezone.utc)
    detail = exc.detail if os.getenv("ENVIRONMENT") == "development" else "HTTP error"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "code": exc.status_code,
            "message": str(detail),
            "path": request.url.path,
            "timestamp": current_time.isoformat()
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    current_time = datetime.now(timezone.utc)
    return JSONResponse(
        status_code=422,
        content={
            "error": True,
            "code": 422,
            "message": "请求参数验证失败",
            "errors": exc.errors(),
            "path": request.url.path,
            "timestamp": current_time.isoformat()
        }
    )

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    current_time = datetime.now(timezone.utc)
    detail = str(exc) if os.getenv("ENVIRONMENT") == "development" else "内部服务器错误"
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "code": 500,
            "message": "服务器内部错误",
            "detail": detail,
            "path": request.url.path,
            "timestamp": current_time.isoformat()
        }
    )

# ---------------------------
# 中间件 - 请求处理时间
# ---------------------------
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-API-Version"] = "v1.7.1"
    return response

# ---------------------------
# 应用启动（开发时运行该文件）
# ---------------------------
if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload_flag = os.getenv("ENVIRONMENT") == "development"

    print("🎯 启动配置:")
    print(f"   • 主机: {host}")
    print(f"   • 端口: {port}")
    print(f"   • 热重载: {reload_flag}")
    print(f"   • 环境: {os.getenv('ENVIRONMENT', 'development')}")

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload_flag,
        log_level="info",
        access_log=True
    )



    # app/main.py订单系统
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import orders, verification, dashboard
from app.database import test_connection
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含API路由
app.include_router(orders.router, prefix=settings.API_V1_STR, tags=["orders"])
app.include_router(verification.router, prefix=settings.API_V1_STR, tags=["verification"])
app.include_router(dashboard.router, prefix=settings.API_V1_STR, tags=["dashboard"])

@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info(f"启动 {settings.PROJECT_NAME} v{settings.VERSION}")
    
    # 测试数据库连接
    if await test_connection():
        logger.info("数据库连接正常")
    else:
        logger.error("数据库连接异常")

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用{settings.PROJECT_NAME}",
        "version": settings.VERSION,
        "docs_url": "/docs",
        "health_check": "/health"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": settings.PROJECT_NAME}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)