from contextlib import asynccontextmanager
from fastapi import FastAPI

from db_init import init_db
from middleware.auth import JWTAuthMiddleware
from routers.academic import router as academic_router
from routers.auth import router as auth_router
from routers.dashboard import router as dashboard_router
from routers.gpa import router as gpa_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="CampusOS API", version="1.0.0", lifespan=lifespan)

app.add_middleware(JWTAuthMiddleware)
app.include_router(auth_router)
app.include_router(academic_router)
app.include_router(gpa_router)
app.include_router(dashboard_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
