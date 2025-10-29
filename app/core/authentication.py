from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from sqlalchemy import select
from jose import jwt, JWTError

from app.core.config import settings
from app.core.database import async_session_maker
from app.core.security import verify_password
from app.models.user import CustomUser


class SuperuserAuthBackend(AuthenticationBackend):
    def __init__(self, secret_key: str):
        super().__init__(secret_key=secret_key)
        self.secret_key = secret_key

    async def authenticate(self, request: Request):
        """
        Called before serving admin pages.
        Must return a user object if authenticated, else None.
        """
        username = request.session.get("user")
        if not username:
            return None

        async with async_session_maker() as session:
            result = await session.execute(
                select(CustomUser).where(CustomUser.username == username)
            )
            user = result.scalars().first()

        if user and user.is_superuser:
            return user

        return None

    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = form.get("username")
        password = form.get("password")

        async with async_session_maker() as session:
            result = await session.execute(
                select(CustomUser).where(CustomUser.username == username)
            )
            user = result.scalars().first()

        if not user or not user.is_superuser:
            return False

        if not verify_password(password, user.password):
            return False

        # Save session data
        request.session.update({"user": user.username})
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True