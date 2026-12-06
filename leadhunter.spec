# leadhunter.spec
# Arquivo de configuração do PyInstaller.
# Executa com: pyinstaller leadhunter.spec

from pathlib import Path

ROOT     = Path(SPECPATH)
BACKEND  = ROOT / "backend"
FRONTEND = ROOT / "frontend"

a = Analysis(
    [str(ROOT / "launcher.py")],
    pathex=[str(BACKEND)],
    binaries=[],
    datas=[
        # Backend
        (str(BACKEND / "database" / "schema.sql"), "backend/database"),
        (str(BACKEND / "database" / "__init__.py"), "backend/database"),
        (str(BACKEND / "models" / "__init__.py"), "backend/models"),
        (str(BACKEND / "routers" / "__init__.py"), "backend/routers"),
        (str(BACKEND / "services" / "__init__.py"), "backend/services"),
        # Frontend em runtime, sem incluir testes na distribuição
        (str(FRONTEND / "index.html"), "frontend"),
        (str(FRONTEND / "static"), "frontend/static"),
    ],
    hiddenimports=[
        "main",
        "uvicorn",
        "uvicorn.logging",
        "uvicorn.loops",
        "uvicorn.loops.auto",
        "uvicorn.protocols",
        "uvicorn.protocols.http",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets",
        "uvicorn.protocols.websockets.auto",
        "uvicorn.lifespan",
        "uvicorn.lifespan.on",
        "fastapi",
        "starlette",
        "starlette.routing",
        "starlette.staticfiles",
        "starlette.responses",
        "anyio",
        "anyio._backends._asyncio",
        "requests",
        "openpyxl",
        "database.db",
        "models.lead",
        "services.overpass",
        "services.lead_service",
        "services.exporter",
        "pydantic",
        "routers.search",
        "routers.leads",
        "routers.dashboard",
        "routers.export",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "numpy", "pandas", "PIL"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="LeadHunter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,          # Sem janela CMD preta
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="LeadHunter",
)
