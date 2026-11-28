"""Apoio aos testes proprios: sobe processos reais e fala com eles por HTTP."""

from __future__ import annotations

import json
import os
import secrets
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROTOCOLO = "2026-07-28"
COM_PERGUNTA = {"elicitation": {"form": {}}}


def python_de(projeto: str) -> str:
    pasta = RAIZ / projeto / ".venv"
    caminho = pasta / "Scripts" / "python.exe" if os.name == "nt" else pasta / "bin" / "python"
    return str(caminho)


def porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _arquivo_de_log() -> str:
    descritor, caminho = tempfile.mkstemp(suffix=".log")
    os.close(descritor)
    return caminho


class Processo:
    def __init__(self, projeto: str, argumentos: list[str], porta: int, ambiente: dict) -> None:
        self.projeto, self.argumentos, self.porta = projeto, argumentos, porta
        self.ambiente = {**os.environ, **ambiente}
        self.log = _arquivo_de_log()
        self.processo: subprocess.Popen | None = None

    def subir(self) -> None:
        with open(self.log, "a", encoding="utf-8") as saida:  # o processo herda o arquivo
            self.processo = subprocess.Popen(
                [python_de(self.projeto), *self.argumentos],
                cwd=RAIZ / self.projeto,
                env=self.ambiente,
                stdout=saida,
                stderr=saida,
            )
        for _ in range(200):
            try:
                socket.create_connection(("127.0.0.1", self.porta), timeout=0.2).close()
                return
            except OSError:
                if self.processo.poll() is not None:
                    break
                time.sleep(0.1)
        raise RuntimeError(f"{self.projeto} nao subiu:\n{self.texto_do_log()}")

    def parar(self) -> None:
        if self.processo:
            self.processo.kill()
            self.processo.wait()
            self.processo = None

    def reiniciar(self) -> None:
        self.parar()
        self.subir()

    def texto_do_log(self) -> str:
        return Path(self.log).read_text(encoding="utf-8", errors="replace")


def especialista(segredo: str | None = None, validade: float | None = None) -> Processo:
    porta = porta_livre()
    ambiente = {"REQUEST_STATE_SECRET": segredo or secrets.token_hex(32), "MCP_PORT": str(porta)}
    if validade is None:
        argumentos = ["-m", "central_salas"]
    else:  # so em teste: troca o prazo do comprovante sem expor isso em producao
        codigo = (
            "import functools, central_salas.__main__ as m, central_salas.servidor as s;"
            f"m.criar_servidor = functools.partial(s.criar_servidor, validade={validade});"
            "m.main()"
        )
        argumentos = ["-c", codigo]
    return Processo("servidor-mcp", argumentos, porta, ambiente)


def postar(url: str, corpo: dict, cabecalhos: dict) -> tuple[int, dict]:
    pedido = urllib.request.Request(url, json.dumps(corpo).encode(), cabecalhos, method="POST")
    try:
        with urllib.request.urlopen(pedido, timeout=30) as resposta:
            return resposta.status, json.loads(resposta.read())
    except urllib.error.HTTPError as erro:
        with erro:
            return erro.code, json.loads(erro.read())


def codigo_do_envio(url: str, corpo, cabecalhos: dict) -> int:
    """Envia bytes (ou pedacos, sem declarar o tamanho) e devolve so o codigo HTTP."""
    pedido = urllib.request.Request(url, corpo, cabecalhos, method="POST")
    try:
        with urllib.request.urlopen(pedido, timeout=60) as resposta:
            resposta.read()
            return resposta.status
    except urllib.error.HTTPError as erro:
        with erro:
            erro.read()
            return erro.code


def mcp(porta: int, metodo: str, params: dict, nome: str | None = None, cabecalhos: dict | None = None):
    meta = {
        "io.modelcontextprotocol/protocolVersion": PROTOCOLO,
        "io.modelcontextprotocol/clientCapabilities": COM_PERGUNTA,
    }
    todos = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": PROTOCOLO,
        "Mcp-Method": metodo,
        **({"Mcp-Name": nome} if nome else {}),
        **(cabecalhos or {}),
    }
    corpo = {"jsonrpc": "2.0", "id": secrets.token_hex(6), "method": metodo, "params": {**params, "_meta": meta}}
    return postar(f"http://127.0.0.1:{porta}/mcp", corpo, todos)


def reservar(porta: int, sala: str, hora: int, quem: str = "Teste", **extra):
    argumentos = {
        "sala": sala,
        "inicio": f"2026-11-03T{hora:02d}:00:00-03:00",
        "fim": f"2026-11-03T{hora + 1:02d}:00:00-03:00",
        "responsavel": quem,
    }
    return mcp(porta, "tools/call", {"name": "reservar_sala", "arguments": argumentos, **extra}, "reservar_sala")


def resposta_a(pergunta: dict, acao: str, sala: str | None = None) -> dict:
    chave = next(iter(pergunta["inputRequests"]))
    valor = {"action": acao, **({"content": {"sala": sala}} if sala else {})}
    return {"inputResponses": {chave: valor}, "requestState": pergunta["requestState"]}


def opcoes(pergunta: dict) -> list[str]:
    pedido = next(iter(pergunta["inputRequests"].values()))
    campo = pedido["params"]["requestedSchema"]["properties"]["sala"]
    return campo.get("enum") or [campo["const"]]
