"""Testes de aceitacao (UAT): executa os cenarios com os programas reais e grava o registro.

    python testes/uat.py docs/uat/execucao.md

O cenario do comprovante vencido espera o prazo real (10 minutos).
Cada cenario sobe os dois programas do zero.
"""

import json
import platform
import secrets
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from apoio import RAIZ, Processo, codigo_do_envio, especialista, porta_livre, postar, reservar

TRACE_ID = "4bf92f3577b34da6a3ce929d0e0e4736"
CENARIOS = []


def cenario(codigo, titulo, objetivo):
    def registrar(funcao):
        CENARIOS.append((codigo, titulo, objetivo, funcao))
        return funcao

    return registrar


def pedido(sala, inicio="14:00", fim="15:00", quem="Marty"):
    return (
        f"reservar sala={sala} inicio=2026-11-03T{inicio}:00-03:00 "
        f"fim=2026-11-03T{fim}:00-03:00 responsavel={quem}"
    )


def celula(texto):
    return str(texto).replace("|", "\\|").replace("\n", " ")


class Ambiente:
    """Os dois programas no ar, mais o diario de passos do cenario."""

    def __init__(self):
        self.passos = []
        self.falhou = False
        self.recebido = []
        self.mcp = especialista()
        self.pasta = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.pasta.name) / "pedidos.json"
        porta = porta_livre()
        self.agente = Processo(
            "agente",
            ["-m", "agente_salas"],
            porta,
            {
                "AGENTE_PORT": str(porta),
                "AGENTE_ARQUIVO": str(self.arquivo),
                "MCP_URL": f"http://127.0.0.1:{self.mcp.porta}/mcp",
            },
        )

    def __enter__(self):
        self.mcp.subir()
        self.agente.subir()
        return self

    def __exit__(self, *erro):
        self.agente.parar()
        self.mcp.parar()
        self.pasta.cleanup()

    def conferir(self, acao, esperado, obtido, passou):
        self.passos.append((acao, esperado, obtido, bool(passou)))
        self.falhou |= not passou

    def rpc(self, metodo, params, cabecalhos=None):
        corpo = {"jsonrpc": "2.0", "id": secrets.token_hex(6), "method": metodo, "params": params}
        _, resposta = postar(
            f"http://127.0.0.1:{self.agente.porta}/a2a",
            corpo,
            {"Content-Type": "application/json", **(cabecalhos or {})},
        )
        self.recebido.append(json.dumps(resposta))
        return resposta

    def enviar(self, texto, tarefa=None, cabecalhos=None):
        mensagem = {"messageId": secrets.token_hex(6), "role": "ROLE_USER", "parts": [{"text": texto}]}
        if tarefa:
            mensagem["taskId"] = tarefa["id"]
        return self.rpc("SendMessage", {"message": mensagem}, cabecalhos)

    def passo(self, texto, estado, contem="", tarefa=None, acao=None, cabecalhos=None):
        """Envia uma mensagem e compara a situacao e o texto devolvidos."""
        resposta = self.enviar(texto, tarefa, cabecalhos)
        atual = resposta.get("result", {}).get("task")
        if atual is None:
            self.conferir(acao or f"Enviar `{texto}`", estado, resposta.get("error", {}).get("message"), False)
            raise AssertionError("o agente nao devolveu um pedido")
        obtido = atual["status"]["state"].removeprefix("TASK_STATE_")
        mensagem = atual["status"].get("message", {}).get("parts", [{}])[0].get("text", "")
        self.conferir(
            acao or f"Enviar `{texto}`",
            f"{estado}" + (f", com “{contem}”" if contem else ""),
            f"{obtido}: “{mensagem}”",
            obtido == estado and contem in mensagem,
        )
        return atual

    def recusado(self, acao, texto, tarefa):
        resposta = self.enviar(texto, tarefa)
        erro = resposta.get("error", {}).get("message", "")
        self.conferir(acao, "mensagem recusada com erro", erro or "aceita", bool(erro))

    def consultar(self, tarefa):
        return self.rpc("GetTask", {"id": tarefa["id"]})["result"]

    def reserva(self, tarefa):
        artefatos = tarefa.get("artifacts") or []
        return json.loads(artefatos[0]["parts"][0]["text"]) if artefatos else {}

    def livre(self, sala, inicio="14:00", fim="15:00"):
        """Pergunta direto ao especialista quais reservas ocupam a sala."""
        meta = {
            "io.modelcontextprotocol/protocolVersion": "2026-07-28",
            "io.modelcontextprotocol/clientCapabilities": {},
        }
        argumentos = {"sala": sala, "inicio": f"2026-11-03T{inicio}:00-03:00", "fim": f"2026-11-03T{fim}:00-03:00"}
        nome = "consultar_disponibilidade"
        _, resposta = postar(
            f"http://127.0.0.1:{self.mcp.porta}/mcp",
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
             "params": {"name": nome, "arguments": argumentos, "_meta": meta}},
            {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
             "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "tools/call", "Mcp-Name": nome},
        )
        return resposta["result"]["structuredContent"]["livre"]


# ---------------------------------------------------------------- cenarios


@cenario("UAT-01", "Descobrir o agente", "Outro assistente consegue saber quem é o agente e o que ele faz.")
def descobrir(a):
    with urllib.request.urlopen(f"http://127.0.0.1:{a.agente.porta}/.well-known/agent-card.json", timeout=10) as r:
        ficha = json.load(r)
    interface = ficha["supportedInterfaces"][0]
    a.conferir("Pedir o cartão do agente", "nome Central de Salas", ficha["name"], ficha["name"] == "Central de Salas")
    a.conferir("Ler as habilidades", "reservar-sala", ficha["skills"][0]["id"], ficha["skills"][0]["id"] == "reservar-sala")
    a.conferir("Ler como conversar", "JSONRPC, versão 1.0",
               f"{interface['protocolBinding']}, versão {interface['protocolVersion']}",
               (interface["protocolBinding"], interface["protocolVersion"]) == ("JSONRPC", "1.0"))


@cenario("UAT-02", "Reservar uma sala livre", "O pedido é concluído de primeira e entrega os dados da reserva.")
def sala_livre(a):
    t = a.passo(pedido("sala-porao", "09:00", "10:00", "Doc"), "COMPLETED", "confirmada")
    dados = a.reserva(a.consultar(t))
    a.conferir("Consultar o pedido e ler o resultado", "sala-porao, política 2026-11-01",
               f"{dados.get('reserva')}: {dados.get('sala')}, política {dados.get('politica')}",
               (dados.get("sala"), dados.get("politica")) == ("sala-porao", "2026-11-01"))
    a.conferir("Conferir a agenda", "sala ocupada no horário", "ocupada" if not a.livre("sala-porao", "09:00", "10:00") else "livre",
               not a.livre("sala-porao", "09:00", "10:00"))


@cenario("UAT-03", "Sala ocupada e escolha de alternativa",
         "O sistema oferece alternativas, espera a escolha e reserva a sala escolhida.")
def escolher(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas: sala-fusca, sala-mirante")
    t = a.passo("escolha=sala-mirante", "COMPLETED", "sala-mirante", t)
    dados = a.reserva(t)
    a.conferir("Ler o resultado", "reserva na sala-mirante", dados.get("sala"), dados.get("sala") == "sala-mirante")


@cenario("UAT-04", "Recusar as alternativas", "Quem recusa fica sem reserva, e o pedido é cancelado.")
def recusar(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas:")
    a.passo("escolha=recusar", "CANCELED", "recusadas", t)
    for sala in ("sala-fusca", "sala-mirante"):
        livre = a.livre(sala)
        a.conferir(f"Conferir a {sala}", "continua livre", "livre" if livre else "ocupada", livre)


@cenario("UAT-05", "Resposta inválida durante a pausa",
         "Uma resposta errada não derruba o pedido: o sistema repete as opções.")
def resposta_invalida(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas:")
    a.passo("escolha=sala-aquario", "INPUT_REQUIRED", "alternativas: sala-fusca, sala-mirante", t)
    a.passo("qualquer uma serve", "INPUT_REQUIRED", "alternativas: sala-fusca, sala-mirante", t)
    a.passo("escolha=sala-fusca", "COMPLETED", "sala-fusca", t)


@cenario("UAT-06", "Pedido encerrado não é reaberto", "Depois de concluído ou cancelado, o pedido não muda mais.")
def encerrado(a):
    t = a.passo(pedido("sala-porao", "09:00", "10:00"), "COMPLETED")
    a.recusado("Enviar nova mensagem ao pedido concluído", "escolha=sala-fusca", t)
    c = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED")
    a.passo("escolha=recusar", "CANCELED", tarefa=c)
    a.recusado("Enviar nova mensagem ao pedido cancelado", "escolha=sala-fusca", c)


@cenario("UAT-07", "Regras de uso das salas", "Pedido que fere uma regra falha com uma explicação clara.")
def regras(a):
    casos = [
        (pedido("sala-delorean", "09:00", "10:00"), "Sala inexistente: sala-delorean"),
        (pedido("sala-aquario", "07:00", "08:00"), "Fora da janela de uso: a politica permite reservas entre 08:00 e 20:00"),
        (pedido("sala-aquario", "19:30", "20:30"), "Fora da janela de uso"),
        (pedido("sala-aquario", "09:00", "12:00"), "Duracao acima do limite: a politica permite no maximo 2 horas"),
        (pedido("sala-aquario", "10:00", "09:00"), "Intervalo invalido: fim deve ser posterior a inicio"),
    ]
    for texto, mensagem in casos:
        t = a.passo(texto, "FAILED", mensagem)
        a.conferir("Conferir o histórico do pedido", "mensagem presente",
                   "presente" if mensagem in json.dumps(t["history"]) else "ausente", mensagem in json.dumps(t["history"]))
    a.passo(pedido("sala-aquario", "18:00", "20:00"), "COMPLETED", acao="Reservar no limite (18:00 às 20:00, 2 horas)")


@cenario("UAT-08", "Nenhuma alternativa disponível", "Sem sala que atenda, o pedido falha em vez de perguntar.")
def sem_alternativa(a):
    a.passo(pedido("sala-mirante", "11:00", "12:00"), "COMPLETED", acao="Reservar a maior sala (Mirante, 11h)")
    a.passo(pedido("sala-mirante", "11:00", "12:00"), "FAILED", "Sem alternativas disponiveis no intervalo",
            acao="Pedir a Mirante de novo no mesmo horário")


@cenario("UAT-09", "Pedido fora do formato", "O sistema explica o formato esperado.")
def formato(a):
    a.passo("quero uma sala amanha a tarde", "FAILED", "Formato invalido. Use: reservar sala=")


@cenario("UAT-10", "Dois pedidos pausados ao mesmo tempo", "Cada pedido termina com a sua própria reserva.")
def dois_pausados(a):
    um = a.passo(pedido("sala-fusca", "16:00", "17:00", "Lorraine"), "INPUT_REQUIRED", "alternativas:")
    dois = a.passo(pedido("sala-garagem", "14:00", "15:00", "George"), "INPUT_REQUIRED", "alternativas:")
    um = a.passo("escolha=sala-mirante", "COMPLETED", tarefa=um, acao="Responder o primeiro pedido")
    dois = a.passo("escolha=sala-mirante", "COMPLETED", tarefa=dois, acao="Responder o segundo pedido")
    x, y = a.reserva(um), a.reserva(dois)
    a.conferir("Comparar os resultados", "Lorraine às 16h e George às 14h, em reservas diferentes",
               f"{x['reserva']} {x['responsavel']} {x['inicio'][11:16]}; {y['reserva']} {y['responsavel']} {y['inicio'][11:16]}",
               x["reserva"] != y["reserva"] and (x["responsavel"], y["responsavel"]) == ("Lorraine", "George")
               and (x["inicio"][11:13], y["inicio"][11:13]) == ("16", "14"))


@cenario("UAT-11", "A sala escolhida é ocupada antes da resposta",
         "O sistema não reserva em duplicidade: pergunta de novo com a lista atual.")
def ocupada_na_pausa(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas: sala-fusca, sala-mirante")
    reservar(a.mcp.porta, "sala-fusca", 14, "Outra pessoa")
    a.conferir("Outra pessoa reserva a sala-fusca no mesmo horário", "reserva criada",
               "sala-fusca ocupada" if not a.livre("sala-fusca") else "livre", not a.livre("sala-fusca"))
    t = a.passo("escolha=sala-fusca", "INPUT_REQUIRED", "alternativas: sala-mirante", t)
    a.passo("escolha=sala-mirante", "COMPLETED", "sala-mirante", t)


@cenario("UAT-12", "Resposta depois do prazo do comprovante (espera real)",
         "Após 10 minutos, o pedido termina com um aviso claro e sem reservar.")
def vencido(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas:")
    inicio = time.time()
    time.sleep(605)
    a.conferir("Esperar mais que o prazo", "mais de 600 segundos", f"{time.time() - inicio:.0f} segundos", True)
    a.passo("escolha=sala-fusca", "FAILED", "venceu ou nao e valido", t)
    a.conferir("Conferir a sala-fusca", "continua livre", "livre" if a.livre("sala-fusca") else "ocupada", a.livre("sala-fusca"))


@cenario("UAT-13", "O agente reinicia com um pedido pausado", "O pedido pausado não se perde.")
def reinicio_agente(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas:")
    a.agente.reiniciar()
    estado = a.consultar(t)["status"]["state"]
    a.conferir("Reiniciar o agente e consultar o pedido", "TASK_STATE_INPUT_REQUIRED", estado,
               estado == "TASK_STATE_INPUT_REQUIRED")
    a.passo("escolha=sala-mirante", "COMPLETED", "sala-mirante", t)


@cenario("UAT-14", "O especialista reinicia com um pedido pausado", "O comprovante continua valendo.")
def reinicio_especialista(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas:")
    a.mcp.reiniciar()
    a.conferir("Reiniciar o especialista com a mesma chave", "no ar", "no ar", a.mcp.processo.poll() is None)
    a.passo("escolha=sala-fusca", "COMPLETED", "sala-fusca", t)


@cenario("UAT-15", "Especialista fora do ar", "O pedido falha com orientação, sem ficar preso.")
def fora_do_ar(a):
    a.mcp.parar()
    a.passo(pedido("sala-porao", "09:00", "10:00"), "FAILED", "Nao foi possivel concluir",
            acao="Desligar o especialista e pedir uma sala")


@cenario("UAT-16", "Proteções", "O comprovante não vaza, não pode ser adulterado e o agente resiste a usos indevidos.")
def protecoes(a):
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", "alternativas:")
    segredo = json.loads(a.arquivo.read_text())["privado"][t["id"]]["pausa"]["estado"]

    _, r = reservar(a.mcp.porta, "sala-garagem", 14, "Marty")
    pergunta = r["result"]
    estado, meio = pergunta["requestState"], len(pergunta["requestState"]) // 2
    adulterado = estado[:meio] + ("A" if estado[meio] != "A" else "B") + estado[meio + 1:]
    resposta = {next(iter(pergunta["inputRequests"])): {"action": "accept", "content": {"sala": "sala-fusca"}}}
    _, r = reservar(a.mcp.porta, "sala-garagem", 14, "Marty", inputResponses=resposta, requestState=adulterado)
    codigo = r.get("error", {}).get("code")
    a.conferir("Trocar um caractere do comprovante", "erro -32602", f"erro {codigo}", codigo == -32602)

    a.rpc("CancelTask", {"id": t["id"]})
    atual = a.consultar(t)["status"]["state"]
    a.conferir("Tentar a operação cancelar", "recusada, pedido continua pausado", atual, atual == "TASK_STATE_INPUT_REQUIRED")

    lista = json.dumps(a.rpc("ListTasks", {}))
    a.conferir("Tentar listar todos os pedidos", "nenhum pedido revelado",
               "revelado" if t["id"] in lista else "nenhum", t["id"] not in lista)

    alvo = urllib.request.Request(f"http://127.0.0.1:{a.agente.porta}/a2a", b"{}", {"Origin": "https://exemplo.invalid"})
    try:
        with urllib.request.urlopen(alvo, timeout=10) as r:
            status = r.status
    except urllib.error.HTTPError as erro:
        with erro:
            status = erro.code
    a.conferir("Chamar como uma página de outro endereço", "bloqueada (403)", status, status == 403)

    url = f"http://127.0.0.1:{a.agente.porta}/a2a"
    antes = a.arquivo.stat().st_size
    status = codigo_do_envio(url, b" " * 5_000_000, {"Content-Type": "application/json"})
    depois = a.arquivo.stat().st_size
    a.conferir("Enviar um pedido de 5 MB ao agente", "recusado (413), sem gravar nada",
               f"{status}; arquivo de pedidos com {antes} e depois {depois} bytes", status == 413 and antes == depois)

    a.passo("escolha=sala-fusca", "COMPLETED", tarefa=t)
    a.consultar(t)
    vazou = any(segredo[:30] in texto for texto in a.recebido)
    a.conferir("Procurar o comprovante em todas as respostas ao cliente", "ausente",
               "presente" if vazou else f"ausente em {len(a.recebido)} respostas", not vazou)


@cenario("UAT-17", "Rastreio de ponta a ponta", "Um pedido pode ser seguido nos registros dos dois lados.")
def rastreio(a):
    cabecalho = {"traceparent": f"00-{TRACE_ID}-00f067aa0ba902b7-01"}
    t = a.passo(pedido("sala-garagem"), "INPUT_REQUIRED", cabecalhos=cabecalho,
                acao="Pedir uma sala ocupada enviando o código de rastreio")
    a.passo("escolha=sala-fusca", "COMPLETED", tarefa=t)
    linhas = [l for l in a.mcp.texto_do_log().splitlines() if l.startswith("[mcp] pedido") and 'id="agente-' in l]
    com_codigo = [l for l in linhas if TRACE_ID in l]
    a.conferir("Ler o registro do especialista", "o mesmo código em todas as chamadas do agente",
               f"{len(com_codigo)} de {len(linhas)}", linhas and len(com_codigo) == len(linhas))
    metodos = [l.split('metodo="')[1].split('"')[0] for l in linhas]
    a.conferir("Conferir a ordem", "tools/list antes do primeiro tools/call", ", ".join(metodos),
               metodos.index("tools/list") < metodos.index("tools/call"))
    ids = [l.split(' id="')[1].split('"')[0] for l in linhas if 'metodo="tools/call"' in l]
    a.conferir("Comparar o número das duas chamadas de reserva", "números diferentes",
               "diferentes" if len(set(ids)) == 2 else str(ids), len(ids) == 2 and len(set(ids)) == 2)


# ---------------------------------------------------------------- execucao


def main(destino: str) -> int:
    inicio = datetime.now()
    versao = subprocess.run(["git", "log", "-1", "--format=%h", "--", "agente", "servidor-mcp"], cwd=RAIZ,
                            capture_output=True, text=True).stdout.strip()
    resultados = []
    for codigo, titulo, objetivo, funcao in CENARIOS:
        ambiente = Ambiente()
        falha_tecnica = None
        try:
            with ambiente:
                funcao(ambiente)
        except Exception as erro:  # registrada no relatorio; nunca vira "passou"
            falha_tecnica = f"{type(erro).__name__}: {erro}"
            traceback.print_exc()
        passou = not ambiente.falhou and falha_tecnica is None and bool(ambiente.passos)
        resultados.append((codigo, titulo, objetivo, ambiente.passos, passou, falha_tecnica))
        print(f"{codigo} {'PASSOU' if passou else 'FALHOU'} {titulo}", flush=True)

    aprovados = sum(r[4] for r in resultados)
    linhas = [
        "# Registro de execução dos testes de aceitação",
        "",
        "Documento gerado por `testes/uat.py`. Não edite à mão: gere de novo.",
        "",
        "| Item | Valor |",
        "|---|---|",
        f"| Início | {inicio:%Y-%m-%d %H:%M} (horário da máquina) |",
        f"| Duração | {(datetime.now() - inicio).seconds // 60} minutos |",
        f"| Versão do código (commit) | `{versao}` |",
        f"| Ambiente | {platform.system()} {platform.release()}, Python {platform.python_version()} |",
        "| Executado por | Claude Code (execução automatizada) |",
        f"| Resultado | **{aprovados} de {len(resultados)} cenários passaram** |",
        "",
        "## Resumo",
        "",
        "| Cenário | Título | Resultado |",
        "|---|---|---|",
    ]
    linhas += [f"| {c} | {t} | {'✅ Passou' if p else '❌ Falhou'} |" for c, t, _, _, p, _ in resultados]
    for codigo, titulo, objetivo, passos, passou, falha in resultados:
        linhas += ["", f"## {codigo} · {titulo}", "", f"**Objetivo:** {objetivo}", "",
                   "| # | Ação | Esperado | Obtido | |", "|---|---|---|---|---|"]
        linhas += [
            f"| {n} | {celula(acao)} | {celula(esperado)} | {celula(obtido)} | {'✅' if ok else '❌'} |"
            for n, (acao, esperado, obtido, ok) in enumerate(passos, 1)
        ]
        if falha:
            linhas += ["", f"**Falha técnica:** {celula(falha)}"]
        linhas += ["", f"**Resultado:** {'✅ Passou' if passou else '❌ Falhou'}"]
    Path(RAIZ / destino).parent.mkdir(parents=True, exist_ok=True)
    Path(RAIZ / destino).write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="\n")
    print(f"{aprovados}/{len(resultados)}")
    return 0 if aprovados == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "docs/uat/execucao.md"))
