import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import requests
from app.services.cloudflare_service import CloudflareConfigurationError
from app.routes import auth_routes
from app.routes import story_routes
from app.utils.scene_splitter import split_scenes
from app.routes import random_routes
from app.routes import video_routes
from fastapi.staticfiles import StaticFiles

from app.database import engine, Base
import app.models.user_models
import app.models.story_models

logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.exception_handler(CloudflareConfigurationError)
async def handle_cloudflare_configuration_error(
    request: Request, exc: CloudflareConfigurationError
):
    logger.error("Cloudflare configuration is incomplete for %s", request.url.path)
    return JSONResponse(
        status_code=503,
        content={"detail": "Configure the Cloudflare account ID and API token in the backend environment."},
    )


@app.exception_handler(requests.RequestException)
async def handle_cloudflare_error(request: Request, exc: requests.RequestException):
    status_code = exc.response.status_code if exc.response is not None else None
    logger.warning(
        "Cloudflare Workers AI returned HTTP %s for %s",
        status_code,
        request.url.path,
    )
    if status_code == 429:
        response_status = 429
        detail = (
            "Cloudflare Workers AI quota was exceeded. Check your account limits "
            "and try again later."
        )
    elif status_code in (401, 403):
        response_status = 502
        detail = (
            "Cloudflare rejected the API credentials or account permissions. "
            "Check the token and account ID."
        )
    else:
        response_status = 502
        detail = "The Cloudflare Workers AI request failed. Please try again later."
    return JSONResponse(status_code=response_status, content={"detail": detail})


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_routes.router, prefix="/auth")
app.include_router(story_routes.router, prefix="/story")
app.include_router(random_routes.router, prefix="/random")
app.include_router(video_routes.router, prefix="/video")

@app.get("/")
def read_root():
    return {"message": "Welcome to Kids Story AI API", "status": "running"}

app.mount("/static", StaticFiles(directory="app/static"), name="static")

