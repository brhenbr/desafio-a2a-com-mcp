"""A gaveta dos pedidos: um arquivo local (ADR-0008).

Duas areas separadas:
- "pedidos": a ficha de cada Task, que e mostrada ao cliente A2A;
- "privado": o que a pausa precisa para voltar, inclusive o requestState. Nunca sai do agente.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path

from a2a.server.tasks import TaskStore
from a2a.types import ListTasksResponse, Message, Part, Role, Task, TaskState
from google.protobuf.json_format import MessageToDict, ParseDict

INTERROMPIDO = (
    "Pedido interrompido por um reinicio do agente. A reserva pode ou nao ter sido criada: "
    "confira a disponibilidade antes de fazer um novo pedido."
)


class Gaveta(TaskStore):
    def __init__(self, caminho: Path) -> None:
        self.caminho = caminho
        caminho.parent.mkdir(parents=True, exist_ok=True)
        # Um arquivo ilegivel interrompe a subida: nunca e sobrescrito em silencio.
        self._dados = (
            json.loads(caminho.read_text(encoding="utf-8")) if caminho.exists() else {"pedidos": {}, "privado": {}}
        )
        self._encerrar_interrompidos()

    def _gravar(self) -> None:
        """Gravacao por substituicao: o arquivo nunca fica pela metade."""
        novo = self.caminho.with_name(self.caminho.name + ".novo")
        descritor = os.open(novo, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
            json.dump(self._dados, arquivo)
            arquivo.flush()
            os.fsync(arquivo.fileno())
        for tentativa in range(10):
            try:
                os.replace(novo, self.caminho)
                return
            except PermissionError:  # Windows: antivirus ou indexador com o arquivo aberto
                if tentativa == 9:
                    raise
                time.sleep(0.05)

    def _encerrar_interrompidos(self) -> None:
        """Quem estava no meio do processamento nao e repetido: vira falha, com aviso."""
        em_curso = {TaskState.Name(s) for s in (TaskState.TASK_STATE_SUBMITTED, TaskState.TASK_STATE_WORKING)}
        mudou = False
        for pedido_id, ficha in self._dados["pedidos"].items():
            if ficha["status"]["state"] not in em_curso:
                continue
            tarefa = ParseDict(ficha, Task())
            aviso = Message(
                message_id=str(uuid.uuid4()),
                role=Role.ROLE_AGENT,
                task_id=tarefa.id,
                context_id=tarefa.context_id,
                parts=[Part(text=INTERROMPIDO)],
            )
            tarefa.status.state = TaskState.TASK_STATE_FAILED
            tarefa.status.message.CopyFrom(aviso)
            tarefa.history.append(aviso)
            self._dados["pedidos"][pedido_id] = MessageToDict(tarefa)
            self._dados["privado"].pop(pedido_id, None)
            mudou = True
        if mudou:
            self._gravar()

    # Fichas (interface exigida pela biblioteca A2A)

    async def save(self, task: Task, context=None) -> None:
        self._dados["pedidos"][task.id] = MessageToDict(task)
        self._gravar()

    async def get(self, task_id: str, context=None) -> Task | None:
        ficha = self._dados["pedidos"].get(task_id)
        return ParseDict(ficha, Task()) if ficha else None

    async def delete(self, task_id: str, context=None) -> None:
        self._dados["pedidos"].pop(task_id, None)
        self._dados["privado"].pop(task_id, None)
        self._gravar()

    async def list(self, params, context=None) -> ListTasksResponse:
        # Sem identificacao de usuarios, listar revelaria os pedidos dos outros.
        return ListTasksResponse()

    # Area privada

    def ler_privado(self, task_id: str) -> dict | None:
        return self._dados["privado"].get(task_id)

    def guardar_privado(self, task_id: str, registro: dict) -> None:
        self._dados["privado"][task_id] = registro
        self._gravar()

    def apagar_privado(self, task_id: str) -> None:
        if self._dados["privado"].pop(task_id, None) is not None:
            self._gravar()
