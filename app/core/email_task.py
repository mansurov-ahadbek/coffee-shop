import random
import asyncio
from app.core.mail import send_email
from app.core.celery_app import celery_app
from app.core.config import redis_client



@celery_app.task
def send_confirmation_email(email: str):
    """Send confirmation code to the user with 6 digit code."""


    code = str(random.randint(100000, 999999))
    subject = "Coffee Shop - Email Confirmation"
    body = f"<p>The confirmation code is: <b>{code}</b></p>"
    
    redis_client.setex(f"email_code:{email}", 600, code)


    asyncio.run(send_email(email, subject, body))


    return {"email": email, "code": code}
