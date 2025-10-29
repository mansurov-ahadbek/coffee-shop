from pydantic_settings import BaseSettings
from pydantic import SecretStr

import psycopg2
import redis


class Settings(BaseSettings):
    ALGORITHM: str = "HS256"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 1
    DATABASE_URL: str
    DEBUG: bool
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_PORT: int
    MAIL_SERVER: str
    MAIL_FROM_NAME: str = "Coffee Shop"
    MAIL_USE_TLS: bool = True



    class Config:
        env_file = ".env"
        # env_file_encoding = "utf-8"
        extra = "ignore"
        env_file_encoding = "latin-1"

    

settings = Settings()


redis_client = redis.Redis(
    host="redis", 
    port=6379,
    decode_responses=True  # Makes returned values strings
)
