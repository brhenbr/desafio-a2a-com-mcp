"""Atende somente a propria maquina, nos dois enderecos locais (IPv4 e IPv6).

No Windows, "localhost" tenta ::1 primeiro. Sem atender ali, cada chamada
perde cerca de 2 segundos antes de cair em 127.0.0.1.
"""

from __future__ import annotations

import socket

import uvicorn


def _abrir(familia: int, endereco: str, porta: int) -> socket.socket:
    s = socket.socket(familia, socket.SOCK_STREAM)
    if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):  # Windows: ninguem divide a porta
        s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    else:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((endereco, porta))
    return s


def servir(app, host: str | None, porta: int) -> None:
    """host=None: somente local. Um host explicito e usado como foi informado."""
    config = uvicorn.Config(app, host=host or "127.0.0.1", port=porta, log_level="warning")
    if host:
        uvicorn.Server(config).run()
        return
    sockets = [_abrir(socket.AF_INET, "127.0.0.1", porta)]
    if socket.has_ipv6:
        try:
            sockets.append(_abrir(socket.AF_INET6, "::1", porta))
        except OSError as falha:
            print(f"aviso: sem o endereco local ::1 ({falha})", flush=True)
    uvicorn.Server(config).run(sockets=sockets)
