"""A ponte: onde o input_required do MCP vira TASK_STATE_INPUT_REQUIRED, e volta."""

from __future__ import annotations

import json
import logging
from dataclasses import asdict

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import Part, Task, TaskState, TaskStatus

from .armazenamento import Gaveta
from .comandos import RECUSAR, ler_escolha, ler_pedido
from .especialista import (
    ComprovanteRecusado,
    ErroDaFerramenta,
    Especialista,
    EspecialistaIndisponivel,
    Pergunta,
    Rastreio,
    Resultado,
)

log = logging.getLogger("agente")

FORMATO_INVALIDO = "Formato invalido. Use: reservar sala=<id> inicio=<iso8601> fim=<iso8601> responsavel=<nome>"
COMPROVANTE_RECUSADO = "O comprovante deste pedido venceu ou nao e valido. Faca um novo pedido."
INDISPONIVEL = (
    "Nao foi possivel concluir a conversa com o servidor de salas. "
    "Confira a disponibilidade antes de fazer um novo pedido."
)
SEM_ESTADO = "Este pedido nao pode ser retomado. Faca um novo pedido."
CANCELADO = "Pedido cancelado: alternativas recusadas."


class PonteDeSalas(AgentExecutor):
    def __init__(self, especialista: Especialista, gaveta: Gaveta) -> None:
        self.especialista = especialista
        self.gaveta = gaveta

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        cabecalhos = context.call_context.state.get("headers", {})
        rastreio = Rastreio.do_cabecalho(cabecalhos.get("traceparent"))
        texto = context.get_user_input()
        pedido = TaskUpdater(event_queue, context.task_id, context.context_id)

        if context.current_task is None:
            await event_queue.enqueue_event(
                Task(
                    id=context.task_id,
                    context_id=context.context_id,
                    status=TaskStatus(state=TaskState.TASK_STATE_SUBMITTED),
                    history=[context.message],
                )
            )
            await pedido.start_work()
            await self._abrir(pedido, texto, rastreio)
        else:
            await self._continuar(pedido, texto, rastreio)

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        # CancelTask e recusado na entrada (vitrine.Tratador) e nunca chega aqui.
        raise NotImplementedError

    async def _abrir(self, pedido: TaskUpdater, texto: str, rastreio: Rastreio | None) -> None:
        argumentos = ler_pedido(texto)
        if argumentos is None:
            await self._falhar(pedido, FORMATO_INVALIDO)
            return
        try:
            politica, desfecho = await self.especialista.abrir_reserva(argumentos, rastreio)
        except ErroDaFerramenta as erro:
            await self._falhar(pedido, str(erro))
            return
        except EspecialistaIndisponivel as erro:
            log.warning("especialista indisponivel na tarefa %s: %s", pedido.task_id, erro)
            await self._falhar(pedido, INDISPONIVEL)
            return
        # O que a volta vai precisar. O rastreio fica com a Task, para todas as chamadas dela.
        registro = {"argumentos": argumentos, "politica": politica, "rastreio": rastreio and asdict(rastreio)}
        await self._aplicar(pedido, desfecho, registro, recusou=False)

    async def _continuar(self, pedido: TaskUpdater, texto: str, rastreio: Rastreio | None) -> None:
        registro = self.gaveta.ler_privado(pedido.task_id)
        if registro is None or "pausa" not in registro:
            await self._falhar(pedido, SEM_ESTADO)
            return
        pausa = registro["pausa"]
        escolha = ler_escolha(texto)
        if escolha != RECUSAR and escolha not in pausa["opcoes"]:
            await self._pausar(pedido, pausa["opcoes"])  # continua pausada, repete a lista
            return

        if registro["rastreio"]:
            rastreio = Rastreio(**registro["rastreio"])  # o trace-id e o da Task
        else:
            registro["rastreio"] = rastreio and asdict(rastreio)
        resposta = (
            {"action": "decline"} if escolha == RECUSAR else {"action": "accept", "content": {"sala": escolha}}
        )
        await pedido.start_work()
        try:
            # >>> A VOLTA DA PONTE: mesma chave, mesmos argumentos, requestState sem alteracao.
            desfecho = await self.especialista.responder(
                registro["argumentos"], pausa["chave"], resposta, pausa["estado"], rastreio
            )
        except ErroDaFerramenta as erro:
            await self._falhar(pedido, str(erro))
            return
        except ComprovanteRecusado:
            await self._falhar(pedido, COMPROVANTE_RECUSADO)
            return
        except EspecialistaIndisponivel as erro:
            log.warning("especialista indisponivel na tarefa %s: %s", pedido.task_id, erro)
            await self._falhar(pedido, INDISPONIVEL)
            return
        await self._aplicar(pedido, desfecho, registro, recusou=escolha == RECUSAR)

    async def _aplicar(
        self, pedido: TaskUpdater, desfecho: Pergunta | Resultado, registro: dict, recusou: bool
    ) -> None:
        if isinstance(desfecho, Pergunta):
            # >>> A IDA DA PONTE: input_required do MCP vira TASK_STATE_INPUT_REQUIRED.
            # O requestState e guardado na area privada ANTES de a pausa ser anunciada.
            registro["pausa"] = asdict(desfecho)
            self.gaveta.guardar_privado(pedido.task_id, registro)
            await self._pausar(pedido, desfecho.opcoes)
            return

        self.gaveta.apagar_privado(pedido.task_id)
        dados = desfecho.dados
        if not dados.get("reservado"):
            await pedido.cancel(self._mensagem(pedido, CANCELADO if recusou else str(dados.get("motivo"))))
            return
        artefato = {campo: dados[campo] for campo in ("reserva", "sala", "inicio", "fim", "responsavel")}
        artefato["politica"] = registro["politica"]  # a versao lida do resource
        await pedido.add_artifact([Part(text=json.dumps(artefato))], name="reserva")
        await pedido.complete(self._mensagem(pedido, f"Reserva {dados['reserva']} confirmada na {dados['sala']}."))

    async def _pausar(self, pedido: TaskUpdater, opcoes: list[str]) -> None:
        await pedido.requires_input(self._mensagem(pedido, f"alternativas: {', '.join(opcoes)}"))

    async def _falhar(self, pedido: TaskUpdater, texto: str) -> None:
        self.gaveta.apagar_privado(pedido.task_id)
        mensagem = self._mensagem(pedido, texto)
        # A biblioteca so leva uma mensagem ao historico quando ha uma proxima mudanca
        # de estado. Anuncia-la antes da falha a deixa visivel no historico da Task.
        await pedido.update_status(TaskState.TASK_STATE_WORKING, message=mensagem)
        await pedido.failed(mensagem)

    @staticmethod
    def _mensagem(pedido: TaskUpdater, texto: str):
        return pedido.new_agent_message([Part(text=texto)])
