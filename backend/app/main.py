from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.auth_routes import router as auth_router, admin_router
from app.config import FLOWGUARD_MODE

if FLOWGUARD_MODE == "local":
    from app.api.local_routes import router as rag_router
    from app.database.local_store import initialize
else:
    from app.api.routes import router as rag_router


@asynccontextmanager
async def lifespan(app):
    if FLOWGUARD_MODE == "local":
        initialize()
    yield


app = FastAPI(
    title="FlowGuard Knowledge Platform API",
    description="Document indexing, scoped retrieval, authentication and role management",
    version="0.2.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"], allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(rag_router)


@app.get("/health")
def health():
    return {"ok": True, "service": "flowguard", "mode": FLOWGUARD_MODE}


@app.get("/api/mode")
def mode():
    return {"mode": FLOWGUARD_MODE}


# The downloadable release bundles only the compiled application assets.
web_dir = Path(__file__).resolve().parent / "web"
if web_dir.is_dir():
    app.mount("/assets", StaticFiles(directory=web_dir / "assets"), name="assets")

    @app.get("/favicon.svg", include_in_schema=False)
    def favicon():
        return FileResponse(web_dir / "favicon.svg")

    @app.get("/{path:path}", include_in_schema=False)
    def dashboard(path: str):
        if path not in {"", "indexer", "backend", "rag-app", "users"}:
            raise HTTPException(404, "Page not found")
        return FileResponse(web_dir / "index.html")
