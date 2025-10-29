☕ Coffee Shop API

A modern, fully asynchronous FastAPI backend for user management and authentication, built with PostgreSQL, SQLAlchemy, Alembic, Redis, and Celery.
Includes secure JWT-based authentication, email confirmation, and admin-only user management.

🚀 Features

🔐 User Authentication

Register, login, refresh token, logout.

Password hashing with bcrypt.

JWT access and refresh tokens.

✉️ Email Verification

Sends confirmation code asynchronously using Celery and FastAPI-Mail.

🧾 User Management

Get current user.

List all users (admin only).

Update users (admin only).

⚙️ Database

PostgreSQL with SQLAlchemy (Async ORM).

Version control via Alembic migrations.

🔄 Redis Integration

Token blacklist for logout and refresh validation.

🧱 Containerized Deployment

Fully dockerized with docker-compose.

Create environment file

Create .env in the root directory:

POSTGRES_USER=yourpostgresuser
POSTGRES_PASSWORD=password
POSTGRES_DB=yourpostgresdbname
POSTGRES_HOST=db
POSTGRES_PORT=5432
ENV=development
DEBUG=True
SECRET_KEY=your_secure_random_secret_key
DATABASE_URL=postgresql+asyncpg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB}


MAIL_USERNAME=youremail@example.com
MAIL_PASSWORD=app-password
MAIL_FROM=youremail@example.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com


Run using Docker
docker-compose up --build