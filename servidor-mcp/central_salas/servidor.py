"""A conversa MCP: ferramentas, recurso e a pergunta de volta (MRTR)."""

# Sem "from __future__ import annotations": a biblioteca precisa avaliar a anotacao
# Resolve(escolher_sala), e escolher_sala so existe dentro de criar_servidor.
from contextlib import contextmanager
from typing import Annotated, Literal

from mcp.server.mcpserver import Context, Elicit, ElicitationResult, MCPServer, Resolve
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.request_state import RequestStateSecurity
from pydantic import BaseModel, Field, create_model

from .dominio import SEM_ALTERNATIVAS, Agenda, RegraViolada

NOME_DO_SERVIDOR = "central-de-salas"
VALIDADE_DO_COMPROVANTE = 600  # segundos (ADR-0006)
PERGUNTA = "A sala pedida esta ocupada nesse intervalo. Escolha uma alternativa."


class Sala(BaseModel):
    id: str
    nome: str
    capacidade: int
    recursos: list[str]


class ListaDeSalas(BaseModel):
    salas: list[Sala]


class Conflito(BaseModel):
    id: str
    inicio: str
    fim: str
    responsavel: str


class Disponibilidade(BaseModel):
    sala: str
    livre: bool
    conflitos: list[Conflito]


class ResultadoDaReserva(BaseModel):
    reserva: str | None = None
    reservado: bool = True
    sala: str | None = None
    inicio: str | None = None
    fim: str | None = None
    responsavel: str | None = None
    politica: str | None = None
    motivo: str | None = None


class Decisao(BaseModel):
    """Resultado que nao precisa de pergunta: a sala pedida esta livre, ou houve recusa."""

    sala: str | None = None
    recusado: bool = False


@contextmanager
def regras():
    """Transforma uma regra violada em erro de execucao da ferramenta (isError)."""
    try:
        yield
    except RegraViolada as violacao:
        raise ToolError(str(violacao)) from None


def criar_servidor(agenda: Agenda, segredo: str, validade: float = VALIDADE_DO_COMPROVANTE) -> MCPServer:
    servidor = MCPServer(
        NOME_DO_SERVIDOR,
        version="1.0.0",
        request_state_security=RequestStateSecurity(keys=[segredo], ttl=validade),
        subscriptions=False,
    )

    @servidor.tool(description="Lista todas as salas com capacidade e recursos.")
    def listar_salas() -> ListaDeSalas:
        return ListaDeSalas(salas=[Sala(**s) for s in agenda.salas])

    @servidor.tool(description="Diz se uma sala esta livre no intervalo, e quais reservas conflitam.")
    def consultar_disponibilidade(sala: str, inicio: str, fim: str) -> Disponibilidade:
        with regras():
            conflitos = agenda.conflitos(sala, inicio, fim)
        return Disponibilidade(
            sala=sala,
            livre=not conflitos,
            conflitos=[Conflito(**{c: r[c] for c in ("id", "inicio", "fim", "responsavel")}) for r in conflitos],
        )

    async def escolher_sala(sala: str, inicio: str, fim: str, ctx: Context) -> Decisao | Elicit[BaseModel]:
        """Roda antes da reserva, na primeira chamada e em cada retorno (ADR-0012)."""
        retorno = ctx.request_state is not None
        # No retorno, a recusa vem antes de qualquer outra coisa: nunca reserva.
        if retorno and any(
            getattr(r, "action", None) in ("decline", "cancel") for r in (ctx.input_responses or {}).values()
        ):
            return Decisao(recusado=True)
        with regras():
            ocupada = bool(agenda.conflitos(sala, inicio, fim))
            # No retorno, a resposta do usuario sempre vale: mesmo que a sala original
            # tenha ficado livre, ela nao e reservada no lugar da escolha.
            if not retorno and not ocupada:
                return Decisao(sala=sala)
            alternativas = agenda.alternativas(sala, inicio, fim)
        if not alternativas:
            raise ToolError(SEM_ALTERNATIVAS)
        escolha = create_model(
            "EscolhaDeSala",
            sala=(Literal[tuple(alternativas)], Field(description="Sala alternativa escolhida")),
        )
        return Elicit(PERGUNTA, escolha)

    @servidor.tool(description="Reserva uma sala. Se o intervalo estiver ocupado, pergunta qual alternativa usar.")
    def reservar_sala(
        sala: str,
        inicio: str,
        fim: str,
        responsavel: str,
        decisao: Annotated[ElicitationResult[BaseModel], Resolve(escolher_sala)],
    ) -> ResultadoDaReserva:
        dados = getattr(decisao, "data", None)
        if decisao.action != "accept" or getattr(dados, "recusado", False):
            return ResultadoDaReserva(reservado=False, motivo="recusado")
        with regras():
            reserva = agenda.reservar(dados.sala, inicio, fim, responsavel)
        return ResultadoDaReserva(
            reserva=reserva["id"],
            sala=reserva["sala"],
            inicio=inicio,
            fim=fim,
            responsavel=responsavel,
            politica=agenda.versao_da_politica,
        )

    @servidor.resource("politica://uso", mime_type="text/markdown", description="Politica de uso das salas.")
    def politica_de_uso() -> str:
        return agenda.politica

    return servidor
