"""O que o corretor nao ve: a conversa agente-especialista, falhas, reinicios e acessos indevidos.

Entre o agente e o especialista fica um gravador, que registra cada chamada MCP.
"""

import json
import secrets
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from apoio import Processo, codigo_do_envio, especialista, porta_livre, postar, reservar

TRACE_ID = "4bf92f3577b34da6a3ce929d0e0e4736"
TRACEPARENT = f"00-{TRACE_ID}-00f067aa0ba902b7-01"


class Gravador:
    def __init__(self, porta_destino: int) -> None:
        chamadas = self.chamadas = []
        respostas = self.respostas = []

        class Repassador(BaseHTTPRequestHandler):
            def do_POST(self):
                corpo = self.rfile.read(int(self.headers["content-length"]))
                cabecalhos = {k.lower(): v for k, v in self.headers.items()}
                chamadas.append((cabecalhos, json.loads(corpo)))
                envio = {k: v for k, v in cabecalhos.items() if k not in ("host", "content-length", "connection")}
                pedido = urllib.request.Request(f"http://127.0.0.1:{porta_destino}/mcp", corpo, envio)
                try:
                    resposta = urllib.request.urlopen(pedido, timeout=30)
                except urllib.error.HTTPError as erro:
                    resposta = erro
                with resposta:
                    conteudo = resposta.read()
                    respostas.append(json.loads(conteudo))
                    self.send_response(resposta.status)
                    self.send_header("content-type", resposta.headers["content-type"])
                    self.send_header("content-length", str(len(conteudo)))
                    self.end_headers()
                    self.wfile.write(conteudo)

            def log_message(self, *args):
                pass

        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Repassador)
        self.porta = self.servidor.server_address[1]
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()

    def parar(self):
        self.servidor.shutdown()
        self.servidor.server_close()


def pedido_de(sala: str, hora: int, quem: str = "Marty") -> str:
    return (
        f"reservar sala={sala} inicio=2026-11-03T{hora:02d}:00:00-03:00 "
        f"fim=2026-11-03T{hora + 1:02d}:00:00-03:00 responsavel={quem}"
    )


class Base(unittest.TestCase):
    validade = None

    def setUp(self):
        self.mcp = especialista(validade=self.validade)
        self.mcp.subir()
        self.addCleanup(self.mcp.parar)
        self.gravador = Gravador(self.mcp.porta)
        self.addCleanup(self.gravador.parar)
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arquivo = Path(pasta.name) / "pedidos.json"
        porta = porta_livre()
        self.agente = Processo(
            "agente",
            ["-m", "agente_salas"],
            porta,
            {
                "AGENTE_PORT": str(porta),
                "AGENTE_ARQUIVO": str(self.arquivo),
                "MCP_URL": f"http://127.0.0.1:{self.gravador.porta}/mcp",
            },
        )
        self.agente.subir()
        self.addCleanup(self.agente.parar)
        self.recebido = []

    def rpc(self, metodo, params, cabecalhos=None):
        corpo = {"jsonrpc": "2.0", "id": secrets.token_hex(6), "method": metodo, "params": params}
        try:
            _, resposta = postar(
                f"http://127.0.0.1:{self.agente.porta}/a2a",
                corpo,
                {"Content-Type": "application/json", **(cabecalhos or {})},
            )
        except OSError as erro:
            time.sleep(1)
            morto = self.agente.processo.poll()
            registro = self.agente.texto_do_log()[-3000:]
            self.fail(f"conexao com o agente falhou ({erro!r}); saida do processo={morto}; registro: {registro}")
        self.recebido.append(json.dumps(resposta))
        return resposta

    def enviar(self, texto, tarefa=None, cabecalhos=None):
        mensagem = {"messageId": secrets.token_hex(6), "role": "ROLE_USER", "parts": [{"text": texto}]}
        if tarefa:
            mensagem["taskId"] = tarefa["id"]
        return self.rpc("SendMessage", {"message": mensagem}, cabecalhos)

    def tarefa(self, texto, tarefa=None, cabecalhos=None):
        resposta = self.enviar(texto, tarefa, cabecalhos)
        self.assertIn("result", resposta, resposta)
        return resposta["result"]["task"]

    def verificar(self, tarefa, estado, texto=None):
        self.assertEqual(tarefa["status"]["state"], f"TASK_STATE_{estado}", tarefa["status"])
        if texto is not None:
            self.assertIn(texto, tarefa["status"]["message"]["parts"][0]["text"])

    def chamadas_mcp(self):
        return [corpo for _, corpo in self.gravador.chamadas]


class ConversaComOEspecialista(Base):
    def test_contrato_de_cada_chamada(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14), cabecalhos={"traceparent": TRACEPARENT})
        # a continuacao vem SEM traceparent: o trace-id continua sendo o da Task
        self.verificar(self.tarefa("escolha=sala-fusca", pausada), "COMPLETED")

        metodos = [c["method"] for c in self.chamadas_mcp()]
        self.assertEqual(
            metodos, ["tools/list", "resources/read", "tools/call", "tools/list", "tools/call"]
        )
        vistos = set()
        for cabecalhos, corpo in self.gravador.chamadas:
            meta = corpo["params"]["_meta"]
            self.assertEqual(meta["io.modelcontextprotocol/protocolVersion"], "2026-07-28")
            self.assertEqual(meta["io.modelcontextprotocol/clientCapabilities"], {"elicitation": {"form": {}}})
            self.assertEqual(meta["traceparent"].split("-")[1], TRACE_ID)
            vistos.add(meta["traceparent"].split("-")[2])
            self.assertEqual(cabecalhos["mcp-protocol-version"], "2026-07-28")
            self.assertEqual(cabecalhos["mcp-method"], corpo["method"])
            alvo = corpo["params"].get("name") or corpo["params"].get("uri")
            if alvo:
                self.assertEqual(cabecalhos["mcp-name"], alvo)
        self.assertEqual(len(vistos), 5, "cada chamada deve ter um span-id novo")

        ids = [c["id"] for c in self.chamadas_mcp()]
        self.assertEqual(len(ids), len(set(ids)), ids)
        inicial, volta = [c["params"] for c in self.chamadas_mcp() if c["method"] == "tools/call"]
        pergunta = next(r["result"] for r in self.gravador.respostas if r["result"]["resultType"] == "input_required")
        self.assertEqual(volta["arguments"], inicial["arguments"])
        self.assertEqual(volta["requestState"], pergunta["requestState"])
        self.assertEqual(list(volta["inputResponses"]), list(pergunta["inputRequests"]))

    def test_comprovante_nunca_chega_ao_cliente_e_e_apagado_no_fim(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        estado = json.loads(self.arquivo.read_text())["privado"][pausada["id"]]["pausa"]["estado"]
        self.rpc("GetTask", {"id": pausada["id"]})
        self.tarefa("escolha=sala-nao-existe", pausada)
        self.tarefa("escolha=sala-fusca", pausada)
        self.rpc("GetTask", {"id": pausada["id"]})
        for resposta in self.recebido:
            self.assertNotIn(estado[:30], resposta)
        self.assertNotIn(pausada["id"], json.loads(self.arquivo.read_text())["privado"])

    def test_texto_livre_na_pausa_repete_a_lista(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        repetida = self.tarefa("pode ser qualquer uma", pausada)
        self.verificar(repetida, "INPUT_REQUIRED", "alternativas: sala-fusca, sala-mirante")


class Falhas(Base):
    def test_erro_da_ferramenta_aparece_no_historico(self):
        falhou = self.tarefa(pedido_de("sala-inexistente", 9))
        self.verificar(falhou, "FAILED", "Sala inexistente: sala-inexistente")
        historico = " ".join(p["text"] for m in falhou["history"] for p in m["parts"])
        self.assertEqual(historico.count("Sala inexistente: sala-inexistente"), 1, historico)
        consultada = self.rpc("GetTask", {"id": falhou["id"]})["result"]
        self.assertIn("Sala inexistente: sala-inexistente", json.dumps(consultada["history"]))

    def test_formato_invalido(self):
        self.verificar(self.tarefa("quero uma sala amanha"), "FAILED", "Formato invalido")
        self.assertEqual(self.gravador.chamadas, [])

    def test_especialista_fora_do_ar(self):
        self.mcp.parar()
        self.gravador.parar()
        self.verificar(self.tarefa(pedido_de("sala-porao", 9)), "FAILED", "Nao foi possivel concluir")


class Reinicio(Base):
    def test_pedido_pausado_sobrevive_ao_reinicio_do_agente(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14), cabecalhos={"traceparent": TRACEPARENT})
        self.agente.reiniciar()
        consultada = self.rpc("GetTask", {"id": pausada["id"]})["result"]
        self.assertEqual(consultada["status"]["state"], "TASK_STATE_INPUT_REQUIRED")
        concluida = self.tarefa("escolha=sala-mirante", pausada)
        self.verificar(concluida, "COMPLETED")
        ids = [c["id"] for c in self.chamadas_mcp()]
        self.assertEqual(len(ids), len(set(ids)), "ids repetidos apos o reinicio")
        for chamada in self.chamadas_mcp():
            self.assertIn(TRACE_ID, chamada["params"]["_meta"]["traceparent"])
        self.assertIn("error", self.enviar("escolha=sala-fusca", concluida))

    def test_pedido_interrompido_vira_falha_e_nao_e_repetido(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        self.agente.parar()
        dados = json.loads(self.arquivo.read_text())
        dados["pedidos"][pausada["id"]]["status"]["state"] = "TASK_STATE_WORKING"
        self.arquivo.write_text(json.dumps(dados))
        antes = len(self.gravador.chamadas)
        self.agente.subir()
        consultada = self.rpc("GetTask", {"id": pausada["id"]})["result"]
        self.verificar(consultada, "FAILED", "interrompido")
        self.assertIn("interrompido", json.dumps(consultada["history"]))
        self.assertEqual(len(self.gravador.chamadas), antes)
        self.assertEqual(json.loads(self.arquivo.read_text())["privado"], {})

    def test_arquivo_corrompido_nao_e_sobrescrito(self):
        self.agente.parar()
        self.arquivo.write_text("{ pela metade")
        with self.assertRaises(RuntimeError):
            self.agente.subir()
        self.assertEqual(self.arquivo.read_text(), "{ pela metade")


class DuranteAPausa(Base):
    def test_lista_mudou_pausa_de_novo_e_troca_o_comprovante(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        primeiro = json.loads(self.arquivo.read_text())["privado"][pausada["id"]]["pausa"]["estado"]
        reservar(self.mcp.porta, "sala-fusca", 14, "Outra pessoa")
        de_novo = self.tarefa("escolha=sala-fusca", pausada)
        self.verificar(de_novo, "INPUT_REQUIRED", "alternativas: sala-mirante")
        segundo = json.loads(self.arquivo.read_text())["privado"][pausada["id"]]["pausa"]["estado"]
        self.assertNotEqual(primeiro, segundo)
        self.verificar(self.tarefa("escolha=sala-mirante", pausada), "COMPLETED")

    def test_recusa_com_lista_alterada_cancela(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        reservar(self.mcp.porta, "sala-fusca", 14, "Outra pessoa")
        self.verificar(self.tarefa("escolha=recusar", pausada), "CANCELED")

    def test_duas_respostas_simultaneas_criam_no_maximo_uma_reserva(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        with ThreadPoolExecutor(2) as grupo:
            list(grupo.map(lambda s: self.enviar(f"escolha={s}", pausada), ["sala-fusca", "sala-mirante"]))
        criadas = [
            r["result"]["structuredContent"]
            for r in self.gravador.respostas
            if r.get("result", {}).get("structuredContent", {}).get("reservado") is True
        ]
        self.assertEqual(len(criadas), 1, criadas)
        final = self.rpc("GetTask", {"id": pausada["id"]})["result"]
        self.verificar(final, "COMPLETED")


class Vencimento(Base):
    validade = 1

    def test_comprovante_vencido_encerra_como_falho(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        time.sleep(2)
        falhou = self.tarefa("escolha=sala-fusca", pausada)
        self.verificar(falhou, "FAILED", "venceu ou nao e valido")
        self.assertIn("venceu", json.dumps(falhou["history"]))


class Entrada(Base):
    def mensagem_com(self, tamanho_do_nome):
        texto = pedido_de("sala-porao", 9, "A" * tamanho_do_nome)
        mensagem = {"messageId": "m1", "role": "ROLE_USER", "parts": [{"text": texto}]}
        return json.dumps({"jsonrpc": "2.0", "id": "1", "method": "SendMessage",
                           "params": {"message": mensagem}}).encode()

    def test_pedido_grande_demais_e_recusado_sem_gravar_nada(self):
        url = f"http://127.0.0.1:{self.agente.porta}/a2a"
        grande = self.mensagem_com(5_000_000)
        pedacos = (grande[i:i + 8192] for i in range(0, len(grande), 8192))  # sem Content-Length
        for corpo in (grande, pedacos, self.mensagem_com(70_000)):
            self.assertEqual(codigo_do_envio(url, corpo, {"Content-Type": "application/json"}), 413)
        self.assertFalse(self.arquivo.exists() and "AAAA" in self.arquivo.read_text())
        self.assertEqual(self.gravador.chamadas, [])
        self.verificar(self.tarefa(pedido_de("sala-porao", 9)), "COMPLETED")  # o agente segue atendendo

    def test_pedido_abaixo_do_limite_e_aceito(self):
        url = f"http://127.0.0.1:{self.agente.porta}/a2a"
        corpo = self.mensagem_com(30_000)
        self.assertEqual(codigo_do_envio(url, corpo, {"Content-Type": "application/json"}), 200)

    def test_cancel_e_list_nao_expoem_nem_alteram_pedidos(self):
        pausada = self.tarefa(pedido_de("sala-garagem", 14))
        self.assertIn("error", self.rpc("CancelTask", {"id": pausada["id"]}))
        self.assertNotIn(pausada["id"], json.dumps(self.rpc("ListTasks", {})))
        atual = self.rpc("GetTask", {"id": pausada["id"]})["result"]
        self.assertEqual(atual["status"]["state"], "TASK_STATE_INPUT_REQUIRED")

    def test_pagina_de_outra_origem_e_bloqueada(self):
        for cabecalhos in ({"Origin": "https://exemplo.invalid"}, {"Host": "exemplo.invalid"}):
            pedido = urllib.request.Request(f"http://127.0.0.1:{self.agente.porta}/a2a", b"{}", cabecalhos)
            with self.assertRaises(urllib.error.HTTPError) as contexto:
                urllib.request.urlopen(pedido, timeout=10)
            with contexto.exception as erro:
                self.assertEqual(erro.code, 403)


if __name__ == "__main__":
    unittest.main()
