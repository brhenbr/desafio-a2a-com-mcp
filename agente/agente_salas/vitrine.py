"""O lado de fora: Agent Card, rotas A2A e as duas protecoes da entrada."""

from __future__ import annotations

from urllib.parse import urlsplit

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentProvider, AgentSkill
from a2a.utils.errors import UnsupportedOperationError
from starlette.applications import Starlette

from .armazenamento import Gaveta
from .ponte import PonteDeSalas

ENDERECOS_LOCAIS = {"localhost", "127.0.0.1", "::1"}


def cartao(url: str) -> AgentCard:
    return AgentCard(
        name="Central de Salas",
        description="Reserva salas de reuniao da Hill Valley Tech.",
        provider=AgentProvider(organization="Hill Valley Tech", url="https://hillvalley.example"),
        version="1.0.0",
        supported_interfaces=[AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")],
        capabilities=AgentCapabilities(streaming=False, push_notifications=False, extended_agent_card=False),
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        skills=[
            AgentSkill(
                id="reservar-sala",
                name="Reservar sala",
                description="Reserva uma sala em um intervalo. Se houver conflito, pergunta qual alternativa usar.",
                tags=["salas", "agenda"],
                input_modes=["text/plain"],
                output_modes=["text/plain"],
                examples=[
                    "reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 "
                    "fim=2026-11-03T15:00:00-03:00 responsavel=Marty"
                ],
            )
        ],
    )


class Tratador(DefaultRequestHandler):
    async def on_cancel_task(self, params, context):
        # Recusado aqui, antes de tocar na Task: pela biblioteca, uma recusa feita
        # dentro do executor marcaria o pedido como falho.
        raise UnsupportedOperationError(message="CancelTask nao e suportado. Para desistir, responda escolha=recusar.")


class VersaoPadrao:
    """Sem o cabecalho A2A-Version, assume 1.0 (ADR-0007). Um valor enviado e respeitado."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "http" and not any(nome == b"a2a-version" for nome, _ in scope["headers"]):
            scope = {**scope, "headers": [*scope["headers"], (b"a2a-version", b"1.0")]}
        await self.app(scope, receive, send)


class SomenteLocal:
    """Impede que uma pagina aberta no navegador use o agente da propria maquina."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "http":
            cabecalhos = {nome: valor.decode("latin-1") for nome, valor in scope["headers"]}
            destino = urlsplit("//" + cabecalhos.get(b"host", "")).hostname
            origem = cabecalhos.get(b"origin")
            if destino not in ENDERECOS_LOCAIS or (origem and urlsplit(origem).hostname not in ENDERECOS_LOCAIS):
                await send({"type": "http.response.start", "status": 403, "headers": []})
                await send({"type": "http.response.body", "body": b""})
                return
        await self.app(scope, receive, send)


def criar_app(ponte: PonteDeSalas, gaveta: Gaveta, url: str, somente_local: bool):
    ficha = cartao(url)
    tratador = Tratador(agent_executor=ponte, task_store=gaveta, agent_card=ficha)
    app = VersaoPadrao(Starlette(routes=create_agent_card_routes(ficha) + create_jsonrpc_routes(tratador, "/a2a")))
    return SomenteLocal(app) if somente_local else app
