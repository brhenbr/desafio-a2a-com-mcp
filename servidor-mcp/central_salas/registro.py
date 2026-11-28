"""Anota no stderr cada pedido recebido, inclusive os que serao recusados."""

from __future__ import annotations

import json
import sys

TAMANHO_MAXIMO = 1_000_000


class RegistroDePedidos:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http" or scope["method"] != "POST":
            await self.app(scope, receive, send)
            return

        corpo, mais = b"", True
        while mais:
            mensagem = await receive()
            if mensagem["type"] == "http.disconnect":
                return
            corpo += mensagem.get("body", b"")
            mais = mensagem.get("more_body", False)
            if len(corpo) > TAMANHO_MAXIMO:
                await send({"type": "http.response.start", "status": 413, "headers": []})
                await send({"type": "http.response.body", "body": b""})
                return
        _anotar(corpo)

        entregue = False

        async def receber_de_novo():
            nonlocal entregue
            if not entregue:
                entregue = True
                return {"type": "http.request", "body": corpo, "more_body": False}
            return await receive()

        await self.app(scope, receber_de_novo, send)


def _anotar(corpo: bytes) -> None:
    try:
        pedido = json.loads(corpo)
        params = pedido.get("params") or {}
        meta = params.get("_meta") or {}
        campos = {
            "metodo": pedido.get("method"),
            "id": pedido.get("id"),
            "alvo": params.get("name") or params.get("uri"),
            "traceparent": meta.get("traceparent"),
        }
    except (ValueError, AttributeError, RecursionError):
        campos = {"metodo": None, "id": None, "alvo": None, "traceparent": None}
    # json.dumps em cada valor impede que um valor recebido forje linhas no log.
    linha = " ".join(f"{nome}={json.dumps(valor)}" for nome, valor in campos.items())
    print(f"[mcp] pedido {linha}", file=sys.stderr, flush=True)
