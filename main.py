from fastapi import FastAPI
from routers import user_router, auth_router
from database import Base, engine
from exceptions.exception_handler import handle_exception
from models import User
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Async User CRUD API")

handle_exception(app)
app.include_router(auth_router.router)
app.include_router(user_router.router)

@app.get("/api/auth/.well-known/jwks.json")
async def get_jwks():
    """Provide JWKS endpoint for Istio JWT validation"""
    return {
        "keys": [
            {
                "kty": "RSA",
                "kid": "user-api-key",
                "use": "sig",
                "n": "your-public-key-modulus",
                "e": "AQAB"
            }
        ]
    }

@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)