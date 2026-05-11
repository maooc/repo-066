from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.routers import auth, employees, offboardings, tasks, logs

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["认证"])
app.include_router(employees.router, prefix=f"{settings.API_V1_STR}/employees", tags=["员工"])
app.include_router(offboardings.router, prefix=f"{settings.API_V1_STR}/offboardings", tags=["离职申请"])
app.include_router(tasks.router, prefix=f"{settings.API_V1_STR}/tasks", tags=["交接任务"])
app.include_router(logs.router, prefix=f"{settings.API_V1_STR}", tags=["日志"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.VERSION}
