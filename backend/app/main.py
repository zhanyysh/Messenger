import os

from app.api.v1.api import api_router
from app.api.v1.endpoints import websockets
from app.core.config import settings
from app.core.rate_limit import limiter
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

app = FastAPI(title="Wazzup API")

# Rate limiting: register the limiter and a handler that returns HTTP 429.
# The handler runs inside the middleware stack, so the CORS middleware below
# still adds the appropriate headers to the 429 response.
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

cors_origins = ["*"]
if settings.BACKEND_CORS_ORIGINS.strip() != "*":
    cors_origins = [
        origin.strip()
        for origin in settings.BACKEND_CORS_ORIGINS.split(",")
        if origin.strip()
    ]

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)
app.include_router(websockets.router, prefix="/ws/chat", tags=["websockets"])

# Mount media static files
if not os.path.exists("uploads"):
    os.makedirs("uploads")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def read_root():
    return {"message": "Welcome to Messenger API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
