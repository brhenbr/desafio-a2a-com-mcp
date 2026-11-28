"""Os dois formatos fixos que o agente entende. Sem LLM."""

from __future__ import annotations

import re

_PEDIDO = re.compile(r"^\s*reservar\s+sala=(\S+)\s+inicio=(\S+)\s+fim=(\S+)\s+responsavel=(.+?)\s*$")
_ESCOLHA = re.compile(r"^\s*escolha=(\S+)\s*$")
RECUSAR = "recusar"


def ler_pedido(texto: str) -> dict | None:
    achado = _PEDIDO.match(texto)
    return dict(zip(("sala", "inicio", "fim", "responsavel"), achado.groups())) if achado else None


def ler_escolha(texto: str) -> str | None:
    achado = _ESCOLHA.match(texto)
    return achado[1] if achado else None
