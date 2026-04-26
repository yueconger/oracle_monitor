from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import dashboard, sql_analysis, sessions, data_dict

from contextlib import asynccontextmanager

from backend.database import init_db
from backend.scheduler import start_scheduler

app = FastAPI(title="Oracle Monitor")

# CORS 允许前端跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ----- 启动时执行 -----
    init_db()
    start_scheduler()
    yield
    # ----- 关闭时执行（可选） -----
    # 可以在此处添加清理逻辑，例如停止调度器

app = FastAPI(lifespan=lifespan)

app.include_router(dashboard.router)
app.include_router(sql_analysis.router)
app.include_router(sessions.router)
app.include_router(data_dict.router)

@app.get("/")
async def root():
    return {"message": "Oracle Monitor API is running"}
