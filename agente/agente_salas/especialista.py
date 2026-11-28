"""O lado de dentro: o agente como host MCP.

O agente nao tem regra de sala: ele descobre as ferramentas, chama e traduz o retorno.
Nao ha callback de elicitation: o input_required chega cru e vira pausa na ponte.
"""

from __future__ import annotations

import re
import secrets
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, TypeVar

import mcp_types as types
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.exceptions import MCPError

PROTOCOLO = "2026-07-28"
FERRAMENTA_DE_RESERVA = "reservar_sala"
RECURSO_DA_POLITICA = "politica://uso"
TEMPO_LIMITE = 15  # segundos por chamada
_TRACEPARENT = re.compile(r"^00-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$")

T = TypeVar("T")


@dataclass(frozen=True)
class Rastreio:
    trace_id: str
    flags: str

    @classmethod
    def do_cabecalho(cls, valor: str | None) -> "Rastreio | None":
        achado = _TRACEPARENT.match(valor or "")
        if not achado or set(achado[1]) == {"0"}:
            return None
        return cls(achado[1], achado[3])

    def meta(self) -> dict:
        """Mesmo trace-id, span-id novo a cada chamada."""
        return {"traceparent": f"00-{self.trace_id}-{secrets.token_hex(8)}-{self.flags}"}


@dataclass(frozen=True)
class Pergunta:
    chave: str
    opcoes: list[str]
    estado: str  # requestState: opaco, so e guardado e devolvido


@dataclass(frozen=True)
class Resultado:
    dados: dict


class ErroDaFerramenta(Exception):
    """isError: true. A mensagem e a da ferramenta, sem alteracao."""


class ComprovanteRecusado(Exception):
    """O servidor nao aceitou o requestState (vencido ou invalido)."""


class EspecialistaIndisponivel(Exception):
    """Nao foi possivel concluir a conversa MCP."""


class _SessaoDoAgente(ClientSession):
    """Declara somente elicitation em form mode.

    A biblioteca so declara elicitation quando ha callback, e entao declara form e url.
    O agente nao tem callback e precisa declarar exatamente {"elicitation": {"form": {}}}.
    """

    def _build_capabilities(self, version: str) -> types.ClientCapabilities:
        return types.ClientCapabilities(
            elicitation=types.ElicitationCapability(form=types.FormElicitationCapability())
        )


def _numerar_chamadas(sessao: ClientSession) -> None:
    """Cada chamada recebe um id unico, inclusive entre conexoes e apos reinicios.

    A biblioteca numera a partir do zero em cada conexao, o que poderia repetir no
    retry o id do pedido inicial. Depende de detalhe interno: a versao esta travada.
    """
    carimbar = sessao._stamp

    def carimbar_com_id(dados, opcoes) -> None:
        carimbar(dados, opcoes)
        opcoes["request_id"] = f"agente-{uuid.uuid4().hex}"

    sessao._stamp = carimbar_com_id


class Especialista:
    def __init__(self, url: str) -> None:
        self.url = url

    async def _conversar(self, acao: Callable[[ClientSession], Awaitable[T]]) -> T:
        saida: list[Any] = []
        falha: Exception | None = None
        try:
            async with streamable_http_client(self.url) as (leitura, escrita):
                async with _SessaoDoAgente(
                    leitura,
                    escrita,
                    read_timeout_seconds=TEMPO_LIMITE,
                    client_info=types.Implementation(name="agente-central-de-salas", version="1.0.0"),
                ) as sessao:
                    sessao.adopt(
                        types.DiscoverResult(
                            supported_versions=[PROTOCOLO],
                            capabilities=types.ServerCapabilities(),
                            result_type="complete",
                            ttl_ms=0,
                            cache_scope="private",
                        )
                    )
                    _numerar_chamadas(sessao)
                    try:
                        saida.append(await acao(sessao))
                    except Exception as erro:  # sai dos blocos antes de propagar
                        falha = erro
        except Exception as erro:
            raise EspecialistaIndisponivel(str(erro)) from erro
        if falha is None:
            return saida[0]
        if isinstance(falha, ErroDaFerramenta | ComprovanteRecusado):
            raise falha
        raise EspecialistaIndisponivel(str(falha)) from falha

    @staticmethod
    async def _descobrir(sessao: ClientSession, rastreio: Rastreio | None) -> None:
        """tools/list antes de qualquer tools/call. Nenhuma lista fixa no codigo."""
        meta = rastreio.meta() if rastreio else None
        lista = await sessao.list_tools(params=types.PaginatedRequestParams(_meta=meta))
        if FERRAMENTA_DE_RESERVA not in {t.name for t in lista.tools}:
            raise EspecialistaIndisponivel("o servidor nao oferece a ferramenta de reserva")

    async def abrir_reserva(self, argumentos: dict, rastreio: Rastreio | None) -> tuple[str, Pergunta | Resultado]:
        """Devolve a versao da politica (lida do resource) e o desfecho da chamada."""

        async def acao(sessao: ClientSession):
            await self._descobrir(sessao, rastreio)
            recurso = await sessao.read_resource(RECURSO_DA_POLITICA, meta=rastreio.meta() if rastreio else None)
            versao = recurso.contents[0].text.splitlines()[0].partition(":")[2].strip()
            retorno = await sessao.call_tool(
                FERRAMENTA_DE_RESERVA,
                argumentos,
                meta=rastreio.meta() if rastreio else None,
                allow_input_required=True,
            )
            return versao, _interpretar(retorno)

        return await self._conversar(acao)

    async def responder(
        self, argumentos: dict, chave: str, resposta: dict, estado: str, rastreio: Rastreio | None
    ) -> Pergunta | Resultado:
        """A VOLTA DA PONTE: repete o tools/call original com a resposta e o requestState intacto."""

        async def acao(sessao: ClientSession):
            await self._descobrir(sessao, rastreio)
            try:
                retorno = await sessao.call_tool(
                    FERRAMENTA_DE_RESERVA,
                    argumentos,
                    input_responses={chave: types.ElicitResult(**resposta)},
                    request_state=estado,
                    meta=rastreio.meta() if rastreio else None,
                    allow_input_required=True,
                )
            except MCPError as erro:
                if erro.error.code == types.INVALID_PARAMS:
                    raise ComprovanteRecusado() from None
                raise
            return _interpretar(retorno)

        return await self._conversar(acao)


def _interpretar(retorno) -> Pergunta | Resultado:
    if isinstance(retorno, types.InputRequiredResult):
        chave, pedido = next(iter(retorno.input_requests.items()))
        campo = pedido.params.requested_schema["properties"]["sala"]
        opcoes = campo.get("enum") or [campo["const"]]
        return Pergunta(chave, list(opcoes), retorno.request_state)
    if retorno.is_error:
        raise ErroDaFerramenta(" ".join(getattr(parte, "text", "") for parte in retorno.content))
    return Resultado(retorno.structured_content)
