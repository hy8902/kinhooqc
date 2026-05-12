from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import FileResponse
import os

from database import engine, Base
from routers import auth, records, other_work, stats, admin
from routers import work_records, work_stats
from seed_data import seed_data
from database import SessionLocal

app = FastAPI(title="QC 化验室工作量管理系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载 Vue 前端静态文件（Docker 部署时）
# 优先从环境变量取前端路径（Docker 部署），否则找本地相对路径
FRONTEND_DIR = os.getenv("FRONTEND_DIR", "") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")
if os.path.exists(FRONTEND_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")

    @app.exception_handler(StarletteHTTPException)
    async def spa_404_handler(request, exc):
        if exc.status_code == 404 and not request.url.path.startswith("/api/"):
            return FileResponse(os.path.join(FRONTEND_DIR, "index.html"), media_type="text/html")
        raise exc

@app.on_event("startup")
def startup_event():
    import models
    import new_models
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()

@app.get("/api/health")
def health():
    return {"status": "ok"}

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(records.router, prefix="/api/records", tags=["批次记录"])
app.include_router(other_work.router, prefix="/api/other-work", tags=["其它工作"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理"])
app.include_router(work_records.router, prefix="/api/work-records", tags=["统一记录"])
app.include_router(work_stats.router, prefix="/api/work-stats", tags=["新统计"])
