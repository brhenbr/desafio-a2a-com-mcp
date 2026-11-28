"""Regras das salas. Nada aqui conhece MCP.

As reservas ficam em memoria: os arquivos de dados/ sao apenas lidos.
"""

from __future__ import annotations

import json
from datetime import datetime, time, timedelta, timezone
from pathlib import Path

SAO_PAULO = timezone(timedelta(hours=-3))
ABERTURA = time(8, 0)
FECHAMENTO = time(20, 0)
DURACAO_MAXIMA = timedelta(hours=2)
MAXIMO_DE_ALTERNATIVAS = 3

SEM_ALTERNATIVAS = "Sem alternativas disponiveis no intervalo"
FORA_DA_JANELA = "Fora da janela de uso: a politica permite reservas entre 08:00 e 20:00"
DURACAO_EXCEDIDA = "Duracao acima do limite: a politica permite no maximo 2 horas"
INTERVALO_INVALIDO = "Intervalo invalido: fim deve ser posterior a inicio"
DATA_INVALIDA = "Data invalida: use ISO 8601 com fuso horario, como 2026-11-03T14:00:00-03:00"
RESPONSAVEL_VAZIO = "Responsavel invalido: informe o nome"


class RegraViolada(Exception):
    """Pedido recusado por uma regra. A mensagem e mostrada a quem pediu."""


def _instante(texto: str) -> datetime:
    try:
        # o Python 3.10 nao entende o sufixo Z
        valor = datetime.fromisoformat(texto[:-1] + "+00:00" if texto.endswith("Z") else texto)
    except ValueError:
        raise RegraViolada(DATA_INVALIDA) from None
    if valor.tzinfo is None:
        raise RegraViolada(DATA_INVALIDA)
    return valor


class Agenda:
    def __init__(self, pasta_de_dados: Path) -> None:
        self.salas: list[dict] = json.loads((pasta_de_dados / "salas.json").read_text(encoding="utf-8"))
        self.reservas: list[dict] = json.loads((pasta_de_dados / "reservas.json").read_text(encoding="utf-8"))
        self.politica: str = (pasta_de_dados / "politica-de-uso.md").read_bytes().decode("utf-8")
        primeira_linha = self.politica.splitlines()[0]
        self.versao_da_politica = primeira_linha.partition(":")[2].strip()
        self._ultimo_numero = max((int(r["id"].rsplit("-", 1)[1]) for r in self.reservas), default=0)

    def _sala(self, sala_id: str) -> dict:
        for sala in self.salas:
            if sala["id"] == sala_id:
                return sala
        raise RegraViolada(f"Sala inexistente: {sala_id}")

    def validar(self, sala_id: str, inicio: str, fim: str) -> tuple[datetime, datetime]:
        self._sala(sala_id)
        comeco, termino = _instante(inicio), _instante(fim)
        if termino <= comeco:
            raise RegraViolada(INTERVALO_INVALIDO)
        local_comeco, local_termino = comeco.astimezone(SAO_PAULO), termino.astimezone(SAO_PAULO)
        if (
            local_comeco.date() != local_termino.date()
            or local_comeco.time() < ABERTURA
            or local_termino.time() > FECHAMENTO
        ):
            raise RegraViolada(FORA_DA_JANELA)
        if termino - comeco > DURACAO_MAXIMA:
            raise RegraViolada(DURACAO_EXCEDIDA)
        return comeco, termino

    def conflitos(self, sala_id: str, inicio: str, fim: str) -> list[dict]:
        comeco, termino = self.validar(sala_id, inicio, fim)
        return [
            r
            for r in self.reservas
            if r["sala"] == sala_id and _instante(r["inicio"]) < termino and comeco < _instante(r["fim"])
        ]

    def alternativas(self, sala_id: str, inicio: str, fim: str) -> list[str]:
        """Salas livres, com capacidade igual ou maior, da menor para a maior (empate por id)."""
        capacidade = self._sala(sala_id)["capacidade"]
        candidatas = sorted(
            (s for s in self.salas if s["id"] != sala_id and s["capacidade"] >= capacidade),
            key=lambda s: (s["capacidade"], s["id"]),
        )
        livres = [s["id"] for s in candidatas if not self.conflitos(s["id"], inicio, fim)]
        return livres[:MAXIMO_DE_ALTERNATIVAS]

    def reservar(self, sala_id: str, inicio: str, fim: str, responsavel: str) -> dict:
        if not responsavel.strip():
            raise RegraViolada(RESPONSAVEL_VAZIO)
        # Confere de novo no momento de gravar: a disponibilidade pode ter mudado.
        if self.conflitos(sala_id, inicio, fim):
            raise RegraViolada(SEM_ALTERNATIVAS)
        self._ultimo_numero += 1
        reserva = {
            "id": f"res-{self._ultimo_numero:04d}",
            "sala": sala_id,
            "inicio": inicio,
            "fim": fim,
            "responsavel": responsavel,
        }
        self.reservas.append(reserva)
        return reserva
