import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .persistence.db import upgrade_database
from .routers import campaigns, character_sheets, documents, packs, settings
from .services.browser_launcher import launch_browser_when_ready
from .services.app_paths import get_frontend_dir
from .services.ai_setup import ai_setup_service

FRONTEND_DIST_DIR = get_frontend_dir() / "dist"
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "STORYTELLER_CORS_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000"
    ).split(",")
    if origin.strip()
]
if "*" in CORS_ORIGINS:
    raise ValueError("STORYTELLER_CORS_ORIGINS cannot contain '*' with credentials enabled")


@asynccontextmanager
async def lifespan(app: FastAPI):
    upgrade_database()
    launch_browser_when_ready()
    manage_ai = os.getenv("STORYTELLER_MANAGE_AI", "0").strip() == "1"
    if manage_ai:
        await ai_setup_service.initialize()
    try:
        yield
    finally:
        if manage_ai:
            await ai_setup_service.shutdown()


app = FastAPI(title="Storyteller AI Backend", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RequestSizeLimitMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        max_bytes = int(os.getenv("STORYTELLER_MAX_REQUEST_BYTES", str(4 * 1024 * 1024)))
        headers = dict(scope.get("headers", []))
        content_length = headers.get(b"content-length")
        if content_length and int(content_length) > max_bytes:
            response = JSONResponse({"detail": "request body too large"}, status_code=413)
            await response(scope, receive, send)
            return

        body = bytearray()
        too_large = False
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            if message["type"] == "http.request":
                chunk = message.get("body", b"")
                if not too_large:
                    if len(body) + len(chunk) > max_bytes:
                        too_large = True
                        body.clear()
                    else:
                        body.extend(chunk)
                if not message.get("more_body", False):
                    break

        if too_large:
            response = JSONResponse({"detail": "request body too large"}, status_code=413)
            await response(scope, receive, send)
            return

        replayed = False

        async def replay_receive():
            nonlocal replayed
            if not replayed:
                replayed = True
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        await self.app(scope, replay_receive, send)


app.add_middleware(RequestSizeLimitMiddleware)
app.include_router(documents.router)
app.include_router(campaigns.router)
app.include_router(character_sheets.router)
app.include_router(settings.router)
app.include_router(packs.router)


@app.get("/health")
async def health():
    return {"status": "ok"}


_MISSING_UI_PAGE = """<!doctype html>
<html lang="en">
  <head><meta charset="utf-8"><title>Storyteller AI — web UI not built</title></head>
  <body style="font-family: system-ui, sans-serif; max-width: 42rem; margin: 4rem auto;">
    <h1>Web UI not built</h1>
    <p>The API is running, but the React bundle was not found at
    <code>frontend/dist</code>.</p>
    <p>Build it once with Node.js installed:</p>
    <pre><code>cd web
npm ci
npm run build</code></pre>
    <p>Then restart the app. The API docs remain available at
    <a href="/docs">/docs</a>.</p>
  </body>
</html>"""

if FRONTEND_DIST_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST_DIR, html=True), name="frontend")
else:
    @app.get("/", include_in_schema=False)
    async def missing_frontend() -> HTMLResponse:
        return HTMLResponse(_MISSING_UI_PAGE, status_code=503)
