"""Sobe o servidor MCP: python -m central_salas"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from .dominio import Agenda
from .rede import servir
from .registro import RegistroDePedidos
from .servidor import criar_servidor

DADOS_PADRAO = Path(__file__).resolve().parents[2] / "dados"


def main() -> None:
    segredo = os.environ.get("REQUEST_STATE_SECRET", "")
    if len(segredo.encode()) < 32:
        sys.exit(
            "Defina REQUEST_STATE_SECRET com pelo menos 32 bytes aleatorios.\n"
            'Gere um com: python -c "import secrets; print(secrets.token_hex(32))"'
        )
    host = os.environ.get("MCP_HOST")
    porta = int(os.environ.get("MCP_PORT", "7301"))
    agenda = Agenda(Path(os.environ.get("DADOS_DIR", DADOS_PADRAO)))
    app = criar_servidor(agenda, segredo).streamable_http_app(
        streamable_http_path="/mcp", json_response=True, stateless_http=True, host=host or "127.0.0.1"
    )
    print(f"[mcp] ouvindo em http://{host or 'localhost'}:{porta}/mcp", file=sys.stderr, flush=True)
    servir(RegistroDePedidos(app), host, porta)


if __name__ == "__main__":
    main()
