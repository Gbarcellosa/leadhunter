"""
launcher.py
Entry point do LeadHunter empacotado como .exe.
Inicia o servidor FastAPI e abre o navegador automaticamente.
"""

import sys
import os
import time
import threading
import webbrowser
from pathlib import Path


# ── Resolve caminhos dentro do bundle PyInstaller ────────────────────────
if getattr(sys, "frozen", False):
    # Rodando como .exe — arquivos estão em sys._MEIPASS
    BASE_DIR = Path(sys._MEIPASS)
    # Banco de dados fica em %APPDATA%\LeadHunter (gravável)
    DATA_DIR = Path(os.environ.get("APPDATA", Path.home())) / "LeadHunter"
else:
    # Rodando como script Python normal
    BASE_DIR = Path(__file__).parent / "backend"
    DATA_DIR = Path(__file__).parent / "backend"

DATA_DIR.mkdir(parents=True, exist_ok=True)

# Garante que o backend está no path
sys.path.insert(0, str(BASE_DIR / "backend"))
sys.path.insert(0, str(BASE_DIR))

# Sobrescreve o caminho do banco antes de importar o app
os.environ["LEADHUNTER_DB"] = str(DATA_DIR / "leadhunter.db")

PORT = 8001
URL  = f"http://localhost:{PORT}"


def open_browser():
    """Aguarda o servidor iniciar e abre o navegador."""
    time.sleep(2.5)
    webbrowser.open(URL)


def start_server():
    """Inicia o servidor uvicorn."""
    import uvicorn
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=PORT,
        reload=False,
        log_level="warning",
    )


if __name__ == "__main__":
    print(f"Iniciando LeadHunter em {URL}")
    print(f"Dados salvos em: {DATA_DIR}")

    # Abre o navegador em paralelo
    threading.Thread(target=open_browser, daemon=True).start()

    # Inicia o servidor (bloqueia até fechar)
    start_server()
