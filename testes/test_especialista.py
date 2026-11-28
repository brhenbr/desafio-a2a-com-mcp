"""O que o corretor nao cobre no servidor MCP: reinicio, vencimento e mudancas durante a pausa."""

import time
import unittest

from apoio import codigo_do_envio, especialista, mcp, opcoes, reservar, resposta_a


class Base(unittest.TestCase):
    validade = None

    def setUp(self):
        self.servidor = especialista(validade=self.validade)
        self.servidor.subir()
        self.addCleanup(self.servidor.parar)
        self.porta = self.servidor.porta

    def pergunta_para(self, sala, hora):
        _, resposta = reservar(self.porta, sala, hora)
        resultado = resposta["result"]
        self.assertEqual(resultado["resultType"], "input_required", resultado)
        return resultado

    def retorno(self, sala, hora, extra):
        return reservar(self.porta, sala, hora, **extra)

    def reservas_na(self, sala, hora):
        argumentos = {
            "sala": sala,
            "inicio": f"2026-11-03T{hora:02d}:00:00-03:00",
            "fim": f"2026-11-03T{hora + 1:02d}:00:00-03:00",
        }
        _, resposta = mcp(
            self.porta, "tools/call", {"name": "consultar_disponibilidade", "arguments": argumentos},
            "consultar_disponibilidade",
        )
        return resposta["result"]["structuredContent"]["conflitos"]


class Reinicio(Base):
    def test_comprovante_vale_depois_de_reiniciar(self):
        pergunta = self.pergunta_para("sala-garagem", 14)
        self.servidor.reiniciar()
        _, resposta = self.retorno("sala-garagem", 14, resposta_a(pergunta, "accept", "sala-mirante"))
        self.assertEqual(resposta["result"]["structuredContent"]["sala"], "sala-mirante")

    def _original_fica_livre(self):
        reservar(self.porta, "sala-porao", 9)  # reserva que so existe em memoria
        pergunta = self.pergunta_para("sala-porao", 9)
        self.servidor.reiniciar()  # a reserva se perde: a sala original volta a ficar livre
        return pergunta

    def test_recusa_nunca_reserva_mesmo_com_a_original_livre(self):
        pergunta = self._original_fica_livre()
        _, resposta = self.retorno("sala-porao", 9, resposta_a(pergunta, "decline"))
        self.assertFalse(resposta["result"]["structuredContent"]["reservado"])
        self.assertEqual(self.reservas_na("sala-porao", 9), [])

    def test_escolha_e_respeitada_mesmo_com_a_original_livre(self):
        pergunta = self._original_fica_livre()
        escolhida = opcoes(pergunta)[0]
        _, resposta = self.retorno("sala-porao", 9, resposta_a(pergunta, "accept", escolhida))
        resultado = resposta["result"]
        self.assertEqual(resultado["resultType"], "complete")
        self.assertEqual(resultado["structuredContent"]["sala"], escolhida)
        self.assertEqual(self.reservas_na("sala-porao", 9), [])


class MudancaDurantePausa(Base):
    def test_escolhida_ocupada_pergunta_de_novo_sem_reservar(self):
        pergunta = self.pergunta_para("sala-garagem", 14)
        reservar(self.porta, "sala-fusca", 14, "Outra pessoa")
        _, resposta = self.retorno("sala-garagem", 14, resposta_a(pergunta, "accept", "sala-fusca"))
        nova = resposta["result"]
        self.assertEqual(nova["resultType"], "input_required")
        self.assertEqual(opcoes(nova), ["sala-mirante"])
        _, resposta = self.retorno("sala-garagem", 14, resposta_a(nova, "accept", "sala-mirante"))
        self.assertEqual(resposta["result"]["structuredContent"]["sala"], "sala-mirante")

    def test_recusa_com_lista_alterada_encerra(self):
        pergunta = self.pergunta_para("sala-garagem", 14)
        reservar(self.porta, "sala-fusca", 14, "Outra pessoa")
        _, resposta = self.retorno("sala-garagem", 14, resposta_a(pergunta, "decline"))
        self.assertEqual(resposta["result"]["resultType"], "complete")
        self.assertFalse(resposta["result"].get("isError"))
        self.assertFalse(resposta["result"]["structuredContent"]["reservado"])

    def test_todas_ocupadas_vira_erro(self):
        pergunta = self.pergunta_para("sala-garagem", 14)
        reservar(self.porta, "sala-fusca", 14, "A")
        reservar(self.porta, "sala-mirante", 14, "B")
        _, resposta = self.retorno("sala-garagem", 14, resposta_a(pergunta, "accept", "sala-fusca"))
        self.assertTrue(resposta["result"]["isError"])
        self.assertIn("Sem alternativas disponiveis no intervalo", resposta["result"]["content"][0]["text"])


class Vencimento(Base):
    validade = 1

    def test_comprovante_vencido_e_recusado(self):
        pergunta = self.pergunta_para("sala-garagem", 14)
        time.sleep(2)
        status, resposta = self.retorno("sala-garagem", 14, resposta_a(pergunta, "accept", "sala-fusca"))
        self.assertEqual((status, resposta["error"]["code"]), (400, -32602))


class Datas(Base):
    def consultar(self, inicio, fim):
        argumentos = {"sala": "sala-aquario", "inicio": inicio, "fim": fim}
        _, resposta = mcp(
            self.porta, "tools/call", {"name": "consultar_disponibilidade", "arguments": argumentos},
            "consultar_disponibilidade",
        )
        return resposta["result"]

    def test_horario_em_utc_e_convertido_para_sao_paulo(self):
        self.assertFalse(self.consultar("2026-11-03T12:00:00Z", "2026-11-03T13:00:00Z").get("isError"))

    def test_data_sem_fuso_ou_ilegivel_e_recusada(self):
        for inicio in ("2026-11-03T09:00:00", "amanha"):
            resultado = self.consultar(inicio, "2026-11-03T10:00:00-03:00")
            self.assertTrue(resultado["isError"])
            self.assertIn("Data invalida", resultado["content"][0]["text"])


class Transporte(Base):
    def test_pedido_grande_demais_e_recusado(self):
        url = f"http://127.0.0.1:{self.porta}/mcp"
        status = codigo_do_envio(url, b" " * 1_100_000, {"Content-Type": "application/json"})
        self.assertEqual(status, 413)
        self.assertEqual(mcp(self.porta, "tools/list", {})[0], 200)

    def test_cabecalho_divergente_e_recusado(self):
        status, resposta = mcp(self.porta, "tools/list", {}, cabecalhos={"Mcp-Method": "tools/call"})
        self.assertEqual((status, resposta["error"]["code"]), (400, -32020))

    def test_cada_pedido_vai_para_o_log(self):
        mcp(self.porta, "tools/list", {})
        self.assertIn('[mcp] pedido metodo="tools/list" id="', self.servidor.texto_do_log())


if __name__ == "__main__":
    unittest.main()
