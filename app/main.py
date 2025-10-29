from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth
from app.core.config import settings
from app.core.authentication import SuperuserAuthBackend
from app.core.database import Base, engine
from app.core.redis import init_redis, close_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event to initialize resources (e.g. create tables) when the app starts.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await init_redis()
    print("✅ Redis connected")

    yield


    await close_redis()
    print("🧹 Redis connection closed")


# --- FastAPI initialization ---
app = FastAPI(
    title="Coffee Shop",
    debug=settings.DEBUG,
    lifespan=lifespan,
)


# --- Authentication backend for admin panel ---
auth_backend = SuperuserAuthBackend(secret_key=settings.SECRET_KEY)




# --- Routers ---
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])


# --- CORS configuration ---
origins = [
    "http://localhost",
    "http://127.0.0.1",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)