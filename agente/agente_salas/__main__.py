"""Sobe o agente: python -m agente_salas"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from .armazenamento import Gaveta
from .especialista import Especialista
from .ponte import PonteDeSalas
from .rede import servir
from .vitrine import criar_app

ARQUIVO_PADRAO = Path(__file__).resolve().parents[1] / ".estado" / "pedidos.json"


def main() -> None:
    logging.basicConfig(stream=sys.stderr, level=logging.WARNING, format="[agente] %(levelname)s %(message)s")
    host = os.environ.get("AGENTE_HOST")
    porta = int(os.environ.get("AGENTE_PORT", "7300"))
    url_publica = os.environ.get("AGENTE_URL", f"http://127.0.0.1:{porta}/a2a")
    url_mcp = os.environ.get("MCP_URL", "http://127.0.0.1:7301/mcp")
    gaveta = Gaveta(Path(os.environ.get("AGENTE_ARQUIVO", ARQUIVO_PADRAO)))
    ponte = PonteDeSalas(Especialista(url_mcp), gaveta)
    app = criar_app(ponte, gaveta, url_publica, somente_local=host is None)
    print(f"[agente] ouvindo em http://{host or 'localhost'}:{porta} (especialista: {url_mcp})", file=sys.stderr, flush=True)
    servir(app, host, porta)


if __name__ == "__main__":
    main()
