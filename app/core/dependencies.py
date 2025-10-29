from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_session
from app.models.user import CustomUser
from app.core.config import settings
from app.core.redis import redis_client

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_session)
) -> CustomUser:
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        jti = payload.get("jti")

        # Checking blacklist (await if redis is async)
        blacklisted = await redis_client.get(f"blacklist:{jti}") if hasattr(redis_client, "get") else None
        if blacklisted and blacklisted == "true":
            raise credentials_exception

        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception

        # Converting to integer before using in filter
        user_id = int(user_id)

    except (JWTError, ValueError):
        raise credentials_exception

    # Fetching user asynchronously
    result = await session.execute(select(CustomUser).filter(CustomUser.id == user_id))
    user = result.scalars().first()

    if user is None:
        raise credentials_exception

    return user



