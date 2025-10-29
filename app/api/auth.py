from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import JWTError, ExpiredSignatureError

from app.core.database import get_session
from app.core.dependencies import get_current_user
from app.core.security import get_password_hash
from app.models.user import CustomUser, UserRole
from app.core.security import verify_password, create_access_token, create_refresh_token, decode_token
from app.schemas.auth import (LoginRequest, LoginResponse, UserCreate, 
                                UserResponse, EmailVerification, TokenRefreshRequest, TokenRefreshResponse, UserChange)
from app.core.email_task import send_confirmation_email
from app.core.config import redis_client
router = APIRouter()


@router.post("/login/", response_model=LoginResponse, tags=["Auth"])
async def login(request: LoginRequest, session: AsyncSession = Depends(get_session)):
    """
    Authenticate user and return access & refresh tokens with userinfo.

    **Request body:**
    - email: str
    - password: str

    **Response body:**
    - access_token: str
    - refresh_token: str
    - user: UserInfo
    
    """
    
    # Fetch user asynchronously
    result = await session.execute(
        select(CustomUser).where(
            CustomUser.email == request.email,
            CustomUser.is_active == True
        )
    )
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is not active")

    if not verify_password(request.password, user.password):
        raise HTTPException(status_code=400, detail="Invalid username or password")

    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "role": user.role
        }
    }


@router.post("/refresh/", response_model=TokenRefreshResponse)
async def refresh_token(request: TokenRefreshRequest, db: AsyncSession = Depends(get_session)):
    """
    Refresh the access token using a valid refresh token.

    **Request body:**
    - refresh_token: str — The valid refresh token issued during login.

    **Response body:**
    - access_token: str — A newly generated access token for continued authentication.

    """
    try:
        payload = decode_token(request.refresh_token)
        sub = payload.get("sub")

        if not sub:
            raise HTTPException(status_code=400, detail="Invalid refresh token")

        # Async query for user
        result = await db.execute(select(CustomUser).filter(CustomUser.id == int(sub)))
        user = result.scalars().first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if not user.is_active:
            raise HTTPException(status_code=403, detail="Account is not active")

    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Refresh token has expired")

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    # Generate new access token
    new_access_token = create_access_token(data={"sub": str(user.id)})

    return {"access_token": new_access_token}




@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_session)
):
    """
        Register a new user and send a confirmation email asynchronously.

    **Request body:**
    - email: str — The user's unique email address.
    - password: str — The user's chosen password (will be securely hashed).
    - full_name: str — The user's full name.

    **Response body:**
    - id: int — The newly created user's ID.
    - email: str — The registered email address.
    - full_name: str — The user's full name.
    - is_active: bool — Indicates whether the account is active (default: `False`).

     **Background task:**
    - Sends a confirmation email using Celery to the provided email address.


    """
    query = select(CustomUser).where(CustomUser.email == user_data.email)
    result = await session.execute(query)
    existing_user = result.scalars().first()

    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = CustomUser(
        email=user_data.email,
        password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        is_active=False  
    )

    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)

    send_confirmation_email.delay(new_user.email)

    return new_user


@router.post("/verify", status_code=status.HTTP_200_OK)
async def verify_email(data: EmailVerification, 
                       session: AsyncSession = Depends(get_session)):
    """
    Verify user's email confirmation code and make account active if code is valid.

    **Request body:**
    - email: str
    - code: str

    **Response body:**
    - message: str

    """

    stored_code = redis_client.get(f"email_code:{data.email}")

    if not stored_code:
        raise HTTPException(status_code=400, detail="Code expired or not found")

    if data.code != stored_code:
        raise HTTPException(status_code=400, detail="Invalid code")

    query = select(CustomUser).where(CustomUser.email == data.email)
    result = await session.execute(query)
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = True
    await session.commit()

    # Optionally delete code after successful verification
    redis_client.delete(f"email_code:{data.email}")

    return {"message": "Email successfully verified"}


@router.get("/me", response_model=UserResponse)
async def get_me_user(user: CustomUser = Depends(get_current_user)):
    """
        Retrieve the currently authenticated user's information.

    **Response body:**
    - id: int — The user's ID.
    - email: str — The user's email address.
    - full_name: str — The user's full name.
    - is_active: bool — Indicates whether the account is active.

    """
    return user


@router.get("/users/", response_model=list[UserResponse])
async def get_users_list(session: AsyncSession = Depends(get_session), 
                         current_user: CustomUser = Depends(get_current_user)):
    
    """
        Retrieve a list of all registered users (admin-only access).

    **Response body:**
    - id: int — The user's ID.
    - email: str — The user's email address.
    - full_name: str — The user's full name.
    - is_active: bool — Indicates whether the account is active.

    """
    
    if not current_user.role == UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")

    result = await session.execute(select(CustomUser))
    users = result.scalars().all()
    return users


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(user_id: int, 
                         session: AsyncSession = Depends(get_session),
                         current_user: CustomUser = Depends(get_current_user)):
    
    """
        Retrieve a specific user by their ID (admin-only access).

    **Response body:**
    - id: int — The user's ID.
    - email: str — The user's email address.
    - full_name: str — The user's full name.
    - is_active: bool — Indicates whether the account is active.


    """

    if not current_user.role == UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")
    
    result = await session.execute(select(CustomUser).where(CustomUser.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user_by_id(user_id: int, user_data: UserChange, 
                            session: AsyncSession = Depends(get_session),
                            current_user: CustomUser = Depends(get_current_user)):
    
    """
        Update a user's information by ID (admin-only access).

        **Description:**
        This endpoint allows administrators to update user account details, 
        such as email, full name, or activation status.

        **Request body:**
        - email: str
        - full_name: str
        - is_active: bool

        **Response body:**
        - id: int
        - email: str
        - full_name: str
        - is_active: bool

    """
    
    result = await session.execute(select(CustomUser).where(CustomUser.id == user_id))
    user = result.scalars().first()

    if not current_user.role == UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.email = user_data.email
    user.full_name = user_data.full_name
    user.is_active = user_data.is_active

    await session.commit()
    await session.refresh(user)

    return user


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_by_id(user_id: int, session: AsyncSession = Depends(get_session), current_user: CustomUser = Depends(get_current_user)):
    
    """
        Delete a user by their ID (admin-only access).

        **Description:**
        This endpoint allows administrators to delete user accounts based on their ID.
    
    
    """
    if not current_user.role == UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")
    
    result = await session.execute(select(CustomUser).where(CustomUser.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    await session.delete(user)
    await session.commit()
