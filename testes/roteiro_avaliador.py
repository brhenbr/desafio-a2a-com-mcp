"""Os passos 2 a 13 do "Fluxo do avaliador" do enunciado, executados em sequencia.

    python testes/roteiro_avaliador.py

Usa as portas padrao (7300 e 7301), que precisam estar livres. O passo 1 (clone
limpo seguindo o README) e manual.
"""

import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import urllib.request

from apoio import RAIZ, Processo, postar

WIRE = RAIZ / "exemplos" / "wire"
CONFLITO = "03-tools-call-conflito-input-required.json"
PEDIDO = (
    "reservar sala=sala-garagem inicio=2026-11-03T14:00:00-03:00 "
    "fim=2026-11-03T15:00:00-03:00 responsavel=Marty"
)
falhas = []


def conferir(passo, descricao, condicao, detalhe=""):
    marca = "OK   " if condicao else "FALHA"
    print(f"{marca} passo {passo:>2}: {descricao}" + ("" if condicao else f" -> {detalhe}"))
    if not condicao:
        falhas.append(passo)


def exemplo(nome):
    return json.loads((WIRE / nome).read_text(encoding="utf-8"))["request"]


def enviar_exemplo(nome, corpo=None):
    modelo = exemplo(nome)
    return postar(modelo["url"], corpo or modelo["body"], modelo["headers"])


def a2a(texto, tarefa=None):
    corpo = exemplo("08-a2a-send-message.json")["body"]
    mensagem = corpo["params"]["message"]
    mensagem["messageId"] = secrets.token_hex(6)
    mensagem["parts"] = [{"text": texto}]
    if tarefa:
        mensagem["taskId"] = tarefa
    return enviar_exemplo("08-a2a-send-message.json", corpo)[1]["result"]["task"]


def consultar(tarefa):
    corpo = exemplo("09-a2a-get-task-input-required.json")["body"]
    corpo["params"]["id"] = tarefa
    return enviar_exemplo("09-a2a-get-task-input-required.json", corpo)[1]["result"]


def retorno(pergunta, estado):
    corpo = exemplo(CONFLITO)["body"]
    corpo["id"] = secrets.token_hex(6)
    chave = next(iter(pergunta["inputRequests"]))
    corpo["params"]["inputResponses"] = {chave: {"action": "accept", "content": {"sala": "sala-fusca"}}}
    corpo["params"]["requestState"] = estado
    return enviar_exemplo(CONFLITO, corpo)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    segredo = secrets.token_hex(32)
    mcp = Processo("servidor-mcp", ["-m", "central_salas"], 7301, {"REQUEST_STATE_SECRET": segredo})
    pasta = tempfile.TemporaryDirectory()
    agente = Processo("agente", ["-m", "agente_salas"], 7300, {"AGENTE_ARQUIVO": os.path.join(pasta.name, "p.json")})
    try:
        mcp.subir()
        agente.subir()
        conferir(2, "os dois processos subiram", True)

        with urllib.request.urlopen("http://localhost:7300/.well-known/agent-card.json", timeout=10) as r:
            card = json.load(r)
        modelo = json.loads((WIRE / "07-a2a-agent-card.json").read_text(encoding="utf-8"))["response"]["body"]
        conferir(
            3,
            "interface, versao e skill iguais as do exemplo",
            card["supportedInterfaces"] == modelo["supportedInterfaces"]
            and card["skills"][0]["id"] == modelo["skills"][0]["id"] == "reservar-sala",
            json.dumps(card),
        )

        validador = subprocess.run(
            [sys.executable, "-B", "validador/validar.py", "--agente", "http://localhost:7300",
             "--mcp", "http://localhost:7301"],
            cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
        )
        print(validador.stdout)
        conferir(4, "validador com todas as verificacoes e saida 0", validador.returncode == 0, validador.stderr)

        trace = re.search(r"trace-id desta execucao: (\w+)", validador.stdout)[1]
        do_agente = [l for l in mcp.texto_do_log().splitlines() if 'id="agente-' in l]
        metodos = [re.search(r'metodo="([^"]+)"', l)[1] for l in do_agente]
        primeira_lista, primeira_chamada = metodos.index("tools/list"), metodos.index("tools/call")
        conferir(
            5,
            "tools/list antes do primeiro tools/call do agente, com o trace-id do validador",
            primeira_lista < primeira_chamada
            and trace in do_agente[primeira_lista]
            and trace in do_agente[primeira_chamada],
            do_agente[:4],
        )

        # As reservas do validador mudam o resultado: reinicia para os passos manuais.
        mcp.reiniciar()
        marca = len(mcp.texto_do_log())
        pausada = a2a(PEDIDO)
        linha = pausada["status"]["message"]["parts"][0]["text"]
        conferir(
            7,
            "pausa com sala-fusca, sala-mirante",
            pausada["status"]["state"] == "TASK_STATE_INPUT_REQUIRED"
            and linha == "alternativas: sala-fusca, sala-mirante",
            linha,
        )

        a2a("escolha=sala-mirante", pausada["id"])
        final = consultar(pausada["id"])
        artefato = json.loads(final["artifacts"][0]["parts"][0]["text"])
        conferir(
            8,
            "COMPLETED com artifact em sala-mirante e politica",
            final["status"]["state"] == "TASK_STATE_COMPLETED"
            and final["artifacts"][0]["name"] == "reserva"
            and artefato["sala"] == "sala-mirante"
            and artefato["politica"] == "2026-11-01",
            artefato,
        )

        novas = [l for l in mcp.texto_do_log()[marca:].splitlines() if 'metodo="tools/call"' in l]
        ids = [re.search(r' id="([^"]+)"', l)[1] for l in novas]
        conferir(6, "o id do retry e diferente do id inicial", len(ids) == 2 and ids[0] != ids[1], ids)
        print(*[f"        {l}" for l in novas], sep="\n")

        outra = a2a(PEDIDO)
        recusada = a2a("escolha=recusar", outra["id"])
        conferir(9, "recusa termina em CANCELED", recusada["status"]["state"] == "TASK_STATE_CANCELED",
                 recusada["status"])

        erro = a2a("reservar sala=sala-inexistente inicio=2026-11-03T09:00:00-03:00 "
                   "fim=2026-11-03T10:00:00-03:00 responsavel=Doc")
        conferir(
            10,
            "FAILED com a mensagem no historico",
            erro["status"]["state"] == "TASK_STATE_FAILED"
            and "Sala inexistente: sala-inexistente" in json.dumps(erro["history"]),
            erro,
        )

        mcp.reiniciar()
        pergunta = enviar_exemplo(CONFLITO)[1]["result"]
        estado = pergunta["requestState"]
        meio = len(estado) // 2
        adulterado = estado[:meio] + ("A" if estado[meio] != "A" else "B") + estado[meio + 1:]
        _, resposta = retorno(pergunta, adulterado)
        conferir(11, "requestState com um caractere trocado recebe -32602",
                 resposta.get("error", {}).get("code") == -32602, resposta)

        pergunta = enviar_exemplo(CONFLITO)[1]["result"]
        mcp.reiniciar()
        _, resposta = retorno(pergunta, pergunta["requestState"])
        conferir(12, "retry conclui a reserva depois de reiniciar o servidor",
                 resposta.get("result", {}).get("structuredContent", {}).get("reservado") is True, resposta)

        mcp.reiniciar()
        corpo = exemplo(CONFLITO)["body"]
        corpo["params"]["_meta"]["io.modelcontextprotocol/clientCapabilities"] = {}
        status, resposta = enviar_exemplo(CONFLITO, corpo)
        conferir(13, "sem elicitation: -32021 com HTTP 400",
                 status == 400 and resposta.get("error", {}).get("code") == -32021, (status, resposta))
        conferir("--", "o segredo nao aparece nos registros",
                 segredo not in mcp.texto_do_log() + agente.texto_do_log())
    finally:
        agente.parar()
        mcp.parar()
        pasta.cleanup()
    print("\nroteiro concluido sem falhas" if not falhas else f"\nfalhas nos passos: {falhas}")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
