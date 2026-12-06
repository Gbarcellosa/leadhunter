"""
main.py — Ponto de entrada do LeadHunter Web.

Como usar:
    cd backend
    python main.py

Acesse: http://localhost:8001
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

PORT = 8001

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from database.db import initialize_db
from routers import search, leads, dashboard, export

app = FastAPI(title="LeadHunter API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router)
app.include_router(leads.router)
app.include_router(dashboard.router)
app.include_router(export.router)

FRONTEND = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND / "static")), name="static")


@app.get("/")
def serve_index():
    return FileResponse(str(FRONTEND / "index.html"))


@app.on_event("startup")
def startup():
    initialize_db()
    print("Banco inicializado.")
    print(f"LeadHunter rodando em http://localhost:{PORT}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=PORT, reload=False)
