from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, Dict, Optional, List
import asyncio
from faker import Faker
import httpx
from sqlalchemy.orm import Session

from app.database import get_db, init_db
from app.models.api_mgmt import Folder, Interface, TestCase, Environment
from app.schemas.api_mgmt import ResponseModel
from app.routers import folders, interfaces, test_cases, executor, environments

app = FastAPI(title="AI Execution Engine & Mock Service")
fake = Faker("zh_CN")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有源，生产环境建议限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化数据库
@app.on_event("startup")
def startup_event():
    try:
        init_db()
        print("数据库初始化成功")
    except Exception as e:
        print(f"数据库初始化失败: {e}")

@app.get("/health")
def health_check():
    return {"status": "ok"}

# 注册路由模块
app.include_router(folders.router)
app.include_router(interfaces.router)
app.include_router(test_cases.router)
app.include_router(executor.router)
app.include_router(environments.router)

# --- 调试代理服务 ---
@app.post("/proxy")
async def debug_proxy(request: Request):
    """
    调试代理：将前端请求转发到目标真实服务器
    """
    try:
        data = await request.json()
        target_url = data.get("url")  # 目标完整路径
        method = data.get("method", "GET")
        headers = data.get("headers", {})
        payload = data.get("body")
        
        print(f"[Proxy] 转发请求: {method} {target_url}")

        async with httpx.AsyncClient() as client:
            resp = await client.request(
                method=method,
                url=target_url,
                headers=headers,
                json=payload,
                timeout=10.0
            )
            
            return {
                "status_code": resp.status_code,
                "headers": dict(resp.headers),
                "data": resp.json() if "application/json" in resp.headers.get("Content-Type", "") else resp.text,
                "elapsed": resp.elapsed.total_seconds() * 1000
            }
    except Exception as e:
        return {"error": str(e), "msg": "代理请求失败"}

# --- Mock 引擎逻辑 ---

def smart_generate(path: str) -> Dict[str, Any]:
    """根据路径信息智能生成随机数据"""
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "id": fake.random_int(min=1000, max=9999),
            "name": fake.name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
            "address": fake.address(),
            "company": fake.company(),
            "created_at": fake.date_time_this_year().isoformat(),
            "mock_path": path,
            "tip": "这是由 AI 引擎自动生成的随机数据"
        }
    }

@app.api_route("/mock/{interface_path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def dynamic_mock_handler(request: Request, interface_path: str):
    """
    通配符 Mock 路由
    """
    method = request.method
    query_params = dict(request.query_params)
    
    print(f"[Mock Engine] 收到请求: {method} /{interface_path}, 参数: {query_params}")

    if query_params.get("mobile") == "13800000000":
        return {
            "code": 200,
            "data": {
                "user_id": 888,
                "username": "VIP超级管理员",
                "role": "ADMIN",
                "notice": "已触发高级 Mock 匹配规则"
            },
            "msg": "success"
        }

    return smart_generate(f"/{interface_path}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
