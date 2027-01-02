"""Testes do servidor do escala-geral (SOL-20261229-83). `python -m unittest discover -s servidor`.

Nenhum teste toca a rede: o WhatsApp é um cliente falso injetado, e a semente dos porteiros recebe um
retrato fixo em vez de ler o site público.
"""
import base64
import datetime as dt
import http.client
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from http.server import ThreadingHTTPServer
from zoneinfo import ZoneInfo

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import agendador as ag  # noqa: E402
import armazem as arm  # noqa: E402
import envio  # noqa: E402
import escala_geral as eg  # noqa: E402
import imagem  # noqa: E402
import mensagens as msg  # noqa: E402
import modelos  # noqa: E402
import motor_modelo  # noqa: E402
import semente  # noqa: E402

SP = ZoneInfo("America/Sao_Paulo")
DONO = "5511988882614"
PORTEIROS_FIXO = {
    "pessoas.json": {"versao": 1, "pessoas": [{"id": "p1", "nome": "Pessoa Um", "ativo": True, "restricoes": {}},
                                               {"id": "p2", "nome": "Pessoa Dois", "ativo": True, "restricoes": {}}]},
    "config.json": modelos.config_do_modelo("portaria-igreja", "Igreja", "Porteiros"),
    "blocos.json": {"versao": 1, "blocos": []},
}


class ClienteFalso:
    def __init__(self):
        self.enviados = []
        self.ident = "ID-FALSO"

    def enviar_texto(self, tel, texto):
        self.enviados.append(("texto", tel, texto))
        return {"resultado": "enviado", "http": 201, "id": self.ident}

    def enviar_imagem(self, tel, png, legenda):
        self.enviados.append(("imagem", tel, legenda))
        return {"resultado": "enviado", "http": 201, "id": self.ident}


def utc(ano, mes, dia, h, m=0, fuso=SP):
    return dt.datetime(ano, mes, dia, h, m, tzinfo=fuso).astimezone(dt.timezone.utc)


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="eg-teste-")
        self.a = arm.Armazem(self.dir)
        self.falso = ClienteFalso()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def saida(self, **amb):
        return envio.Saida(os.path.join(self.dir, "saida.jsonl"), amb, cliente_fabrica=lambda: self.falso,
                           autorizador=self.a.motivo_destino)

    def org_com_escala(self, oid="org-a", tel="5511911110001", modelo="plantao-24h", nomes=("Ana Lima", "Beto Reis", "Caio Luz")):
        self.a.criar_org(f"Organização {oid}", "outro", "America/Sao_Paulo", tel, org_id=oid)
        cfg = modelos.config_do_modelo(modelo, oid, "Plantão")
        ids = [arm.gerar_id(n, set()) for n in nomes]
        pessoas = {"versao": 1, "pessoas": [{"id": i, "nome": n, "ativo": True, "restricoes": {}} for i, n in zip(ids, nomes)]}
        blocos = semente.bloco_de_rodizio(cfg, ids, dt.date(2027, 1, 1), dt.date(2027, 2, 28), "b1")
        lems = msg.lembretes_padrao("neutro")
        for l in lems:
            l["ativo"] = True
        self.a.criar_escala(oid, "Plantão", modelo, cfg, pessoas=pessoas, blocos=blocos, lembretes=lems, esc_id="plantao",
                            grupo="120363000000000009@g.us")
        self.a.gravar_cadastro(oid, [{"id": i, "nome": n, "telefone": f"55119222200{k:02d}", "escalas": ["plantao"]}
                                     for k, (i, n) in enumerate(zip(ids, nomes))])
        return oid, ids


class TestEnvioPeloCadastro(Base):
    """DEC-20261231-08: sem lista branca. Recebe quem está cadastrado NA organização da mensagem."""

    DIA = utc(2027, 1, 4, 10, 0)  # segunda, 10h em São Paulo — fora do silêncio

    def real(self, **amb):
        return self.saida(ESCALA_GERAL_ENVIO="real", **amb)

    def test_padrao_e_simulado_e_nada_sai(self):
        r = self.saida().enviar("o", "vespera", "5511922220000", "oi")
        self.assertEqual(r["estado"], "simulado")
        self.assertEqual(self.falso.enviados, [])

    def test_pessoa_cadastrada_recebe_teste_efetivacao_e_lembrete(self):
        oid, _ = self.org_com_escala()
        s = self.real()
        for tipo in ("teste", "alteracao", "turno"):
            r = s.enviar(oid, tipo, "5511922220001", "oi", escala_id="plantao", agora=self.DIA)
            self.assertEqual((r["estado"], r["autorizacao"]), ("enviado", "pessoa cadastrada na organização"), tipo)
        self.assertEqual([e[1] for e in self.falso.enviados], ["5511922220001"] * 3)

    def test_qualquer_numero_cadastrado_recebe_sem_lista(self):
        oid, _ = self.org_com_escala()
        cad = self.a.cadastro(oid)["pessoas"]
        cad.append({"nome": "Nova Pessoa", "telefone": "21 98765-4321", "escalas": ["plantao"]})
        self.a.gravar_cadastro(oid, cad)
        r = self.real().enviar(oid, "teste", "5521987654321", "oi", agora=self.DIA)
        self.assertEqual(r["estado"], "enviado")
        self.assertFalse(r.get("redirecionado"))

    def test_grupo_cadastrado_recebe_e_outro_grupo_nao(self):
        oid, _ = self.org_com_escala()
        s = self.real()
        r = s.enviar(oid, "mensal", "120363000000000009@g.us", "oi", escala_id="plantao", agora=self.DIA)
        self.assertEqual((r["estado"], r["autorizacao"]), ("enviado", "grupo cadastrado na escala"))
        self.assertEqual(s.enviar(oid, "mensal", "120363999999999999@g.us", "oi", agora=self.DIA)["estado"], "bloqueado")
        self.assertNotIn("Não quer mais receber", self.falso.enviados[0][2])  # grupo não leva rodapé

    def test_destino_nao_cadastrado_ou_de_outra_org_nao_recebe(self):
        oid, _ = self.org_com_escala("org-a", "5511911110001")
        self.org_com_escala("org-b", "5511911110002", nomes=("Duda Sol",))
        cad_b = self.a.cadastro("org-b")["pessoas"]
        cad_b[0]["telefone"] = "5511955550000"
        self.a.gravar_cadastro("org-b", cad_b)
        s = self.real()
        self.assertEqual(s.enviar("org-a", "turno", "5511977776666", "oi", agora=self.DIA)["motivo"],
                         "destino não cadastrado nesta organização")
        self.assertEqual(s.enviar("org-a", "turno", "5511955550000", "oi", agora=self.DIA)["estado"], "bloqueado")
        self.assertEqual(s.enviar("org-b", "turno", "5511955550000", "oi", agora=self.DIA)["estado"], "enviado")
        self.assertEqual(s.enviar("nao-existe", "turno", "5511955550000", "oi", agora=self.DIA)["estado"], "bloqueado")
        self.assertEqual([e[1] for e in self.falso.enviados], ["5511955550000"])

    def test_2614_sem_cadastro_e_tratado_como_qualquer_numero(self):
        oid, _ = self.org_com_escala()
        s = self.real()
        self.assertEqual(s.enviar(oid, "turno", DONO, "oi", agora=self.DIA)["estado"], "bloqueado")
        self.assertEqual(self.falso.enviados, [])
        cad = self.a.cadastro(oid)["pessoas"] + [{"nome": "Dono Comum", "telefone": DONO, "escalas": ["plantao"]}]
        self.a.gravar_cadastro(oid, cad)
        r = s.enviar(oid, "teste", DONO, "oi", agora=self.DIA)
        self.assertEqual((r["estado"], r["autorizacao"]), ("enviado", "pessoa cadastrada na organização"))

    def test_pessoa_inativa_nao_recebe(self):
        oid, _ = self.org_com_escala()
        cad = self.a.cadastro(oid)["pessoas"]
        cad[0]["ativo"] = False
        self.a.gravar_cadastro(oid, cad)
        self.assertEqual(self.real().enviar(oid, "turno", cad[0]["telefone"], "oi", agora=self.DIA)["estado"], "bloqueado")

    def test_sem_autorizador_falha_fechada(self):
        s = envio.Saida(os.path.join(self.dir, "saida.jsonl"), {"ESCALA_GERAL_ENVIO": "real"},
                        cliente_fabrica=lambda: self.falso)
        self.assertEqual(s.enviar("o", "turno", DONO, "oi", agora=self.DIA)["estado"], "bloqueado")
        self.assertEqual(self.falso.enviados, [])

    def test_codigo_vai_ao_proprio_numero(self):
        r = self.real().enviar("acesso", "codigo", "5511977776666", "Código 123456", texto_registro="Código (******)")
        self.assertEqual((r["estado"], r["autorizacao"]), ("enviado", "código de acesso ao próprio número que o pediu"))
        self.assertNotIn("Não quer mais receber", self.falso.enviados[0][2])

    def test_demo_nunca_sai_mesmo_com_envio_real(self):
        oid, _ = self.org_com_escala()
        s = self.real()
        self.assertEqual(s.enviar(oid, "turno", "5511922220001", "oi", demo=True)["estado"], "simulado")
        self.assertEqual(self.falso.enviados, [])

    def test_registro_mascara_telefone_e_guarda_id_e_autorizacao(self):
        oid, _ = self.org_com_escala()
        self.falso.ident = "ABC123"
        r = self.real().enviar(oid, "teste", "5511922220001", "oi", agora=self.DIA)
        self.assertEqual((r["destino"], r["id"]), ("****-0001", "ABC123"))
        gravado = self.real().ler()[-1]
        self.assertEqual((gravado["estado"], gravado["autorizacao"], gravado["id"]),
                         ("enviado", "pessoa cadastrada na organização", "ABC123"))
        self.assertNotIn("redirecionado", gravado)

    def test_limite_diario_por_organizacao(self):
        oid, _ = self.org_com_escala()
        s = self.real(ESCALA_GERAL_LIMITE_DIARIO="2")
        estados = [s.enviar(oid, "teste", "5511922220001", "oi", agora=self.DIA)["estado"] for _ in range(3)]
        self.assertEqual(estados, ["enviado", "enviado", "bloqueado"])
        self.assertIn("limite diário", s.ler()[-1]["motivo"])
        self.assertEqual(s.enviar("acesso", "codigo", "5511922220001", "c")["estado"], "enviado")  # código não conta

    def test_limite_diario_nao_rele_o_historico(self):
        """SOL-20261231-75: depois da primeira conta, o limite vem de um contador pequeno, não do saida.jsonl."""
        oid, _ = self.org_com_escala()
        s = self.real(ESCALA_GERAL_LIMITE_DIARIO="2")
        self.assertEqual(s.enviar(oid, "teste", "5511922220001", "oi", agora=self.DIA)["estado"], "enviado")

        def proibido(*_a, **_k):
            raise AssertionError("o limite diário releu o saida.jsonl inteiro")
        s.ler = proibido
        estados = [s.enviar(oid, "teste", "5511922220001", "oi", agora=self.DIA)["estado"] for _ in range(2)]
        self.assertEqual(estados, ["enviado", "bloqueado"])
        contador = arm.ler_json(os.path.join(self.dir, "contagem-diaria.json"), {})
        self.assertEqual(contador[oid], {"dia": "2027-01-04", "n": 2})
        # outro processo (agendador) vê a mesma conta; o dia seguinte começa do zero
        outro = self.real(ESCALA_GERAL_LIMITE_DIARIO="2")
        outro.ler = proibido
        self.assertEqual(outro.usadas_hoje(oid, agora=self.DIA), 2)
        amanha = utc(2027, 1, 5, 10, 0)
        self.assertEqual(outro.usadas_hoje(oid, agora=amanha), 0)
        self.assertEqual(outro.enviar(oid, "teste", "5511922220001", "oi", agora=amanha)["estado"], "enviado")
        self.assertEqual(arm.ler_json(os.path.join(self.dir, "contagem-diaria.json"), {})[oid], {"dia": "2027-01-05", "n": 1})

    def test_limite_diario_semeia_do_historico_antigo_uma_vez(self):
        """Servidor que já tinha envios hoje antes do contador existir não ganha limite novo no meio do dia."""
        oid, _ = self.org_com_escala()
        with open(os.path.join(self.dir, "saida.jsonl"), "w", encoding="utf-8") as f:
            for estado in ("enviado", "incerto", "falhou"):
                f.write(json.dumps({"em": "2027-01-04T12:00:00+00:00", "org": oid, "estado": estado}) + "\n")
            f.write(json.dumps({"em": "2027-01-03T12:00:00+00:00", "org": oid, "estado": "enviado"}) + "\n")
        s = self.real(ESCALA_GERAL_LIMITE_DIARIO="3")
        self.assertEqual(s.usadas_hoje(oid, agora=self.DIA), 2)  # enviado + incerto de hoje
        self.assertEqual(s.enviar(oid, "teste", "5511922220001", "oi", agora=self.DIA)["estado"], "enviado")
        self.assertEqual(s.enviar(oid, "teste", "5511922220001", "oi", agora=self.DIA)["estado"], "bloqueado")

    def test_link_nao_receber_e_opaco(self):
        """SOL-20261231-76: a URL não carrega o telefone (nem em base64) — fica só um identificador aleatório."""
        oid, _ = self.org_com_escala()
        s = self.real()
        s.enviar(oid, "turno", "5511922220001", "oi", agora=self.DIA)
        link = self.falso.enviados[0][2].rsplit("/api/receber/", 1)[1].strip()
        self.assertRegex(link, r"^[A-Za-z0-9_-]{22}$")
        self.assertNotIn(base64.urlsafe_b64encode(b"5511922220001").decode().rstrip("="), link)
        self.assertNotIn("0001", link)
        self.assertEqual(link, s.nao_receber.token("5511922220001"))  # o mesmo número recebe sempre o mesmo link
        self.assertNotEqual(link, s.nao_receber.token("5511922220002"))
        with open(os.path.join(self.dir, "links-receber.json"), encoding="utf-8") as f:
            self.assertNotIn("5511922220001", f.read())  # o mapa guarda só hash e final do número
        self.assertEqual(s.nao_receber.resolver(link)["fim"], "0001")
        self.assertIsNone(s.nao_receber.resolver("A" * 22))

    def test_link_antigo_em_base64_continua_valendo(self):
        s = self.real()
        antigo = s.nao_receber.token_legado("5511922220001")
        self.assertIn(".", antigo)
        self.assertEqual(s.nao_receber.resolver(antigo)["fim"], "0001")
        s.nao_receber.marcar_link(antigo, sair=True)
        self.assertTrue(s.nao_receber.bloqueado("5511922220001"))
        self.assertTrue(s.nao_receber.bloqueado_link(s.nao_receber.token("5511922220001")))
        self.assertIsNone(s.nao_receber.resolver(antigo[:-1] + ("0" if antigo[-1] != "0" else "1")))

    def test_nao_quero_receber_e_voltar(self):
        oid, _ = self.org_com_escala()
        s = self.real()
        r = s.enviar(oid, "turno", "5511922220001", "oi", agora=self.DIA)
        self.assertIn("/api/receber/", self.falso.enviados[0][2])
        token = s.nao_receber.token("5511922220001")
        self.assertEqual(s.nao_receber.resolver(token)["fim"], "0001")
        self.assertIsNone(s.nao_receber.resolver(token[:-1] + ("0" if token[-1] != "0" else "1")))
        s.nao_receber.marcar("5511922220001", sair=True)
        r = s.enviar(oid, "turno", "5511922220001", "oi", agora=self.DIA)
        self.assertEqual((r["estado"], r["motivo"]), ("bloqueado", "a pessoa pediu para não receber"))
        self.assertEqual(s.enviar("acesso", "codigo", "5511922220001", "c")["estado"], "enviado")  # o próprio pedido passa
        s.nao_receber.marcar("5511922220001", sair=False)
        self.assertEqual(s.enviar(oid, "turno", "5511922220001", "oi", agora=self.DIA)["estado"], "enviado")

    def test_silencio_noturno_para_automatico_mas_nao_para_codigo_e_teste(self):
        oid, _ = self.org_com_escala()
        s = self.real()
        noite = utc(2027, 1, 4, 23, 0)
        r = s.enviar(oid, "turno", "5511922220001", "oi", agora=noite)
        self.assertEqual((r["estado"], r["motivo"]), ("bloqueado", "silêncio noturno (22h às 6h)"))
        self.assertEqual(s.enviar(oid, "teste", "5511922220001", "oi", agora=noite)["estado"], "enviado")
        self.assertEqual(s.enviar("acesso", "codigo", "5511922220001", "c", agora=noite)["estado"], "enviado")
        # 22h em São Paulo ainda é 21h em Manaus
        self.assertEqual(s.enviar(oid, "turno", "5511922220001", "oi", agora=utc(2027, 1, 4, 22, 30),
                                  fuso="America/Manaus")["estado"], "enviado")

    def test_lembrete_no_silencio_e_recusado_na_validacao(self):
        lem = msg.lembretes_padrao("neutro")[1]
        for hora in ("23:00", "21:59", "05:59"):  # 21:59 só seria visto pelo cron às 22:00 (achado R1)
            lem["hora"] = hora
            self.assertTrue(any("06:00 e 21:30" in e for e in msg.erros_do_lembrete(lem)), hora)
        lem["hora"] = "21:30"
        self.assertEqual(msg.erros_do_lembrete(lem), [])

    def test_agendador_no_silencio_nao_grava_chave(self):
        oid, _ = self.org_com_escala()
        esc = self.a.escala(oid, "plantao")
        for l in esc["lembretes"]:
            l["hora"] = "22:00" if l["cobertura"] == "turno" else l["hora"]
        self.a.gravar_escala(oid, esc)
        s = self.real()
        self.assertEqual([x for x in ag.Agendador(self.a, s).executar(utc(2027, 1, 4, 22, 0)) if x["tipo"] == "turno"], [])
        self.assertFalse([k for k in arm.ler_json(os.path.join(self.dir, "registro-agendador.json"), {}) if "|vespera|" in k])

    def test_id_acesso_e_reservado(self):
        o = self.a.criar_org("Acesso", "outro", "America/Sao_Paulo", "5511911110001")
        self.assertNotEqual(o["id"], "acesso")
        with self.assertRaises(arm.ErroRequisicao):
            self.a.criar_org("X", "outro", "America/Sao_Paulo", "5511911110001", org_id="acesso")

    def test_chave_vazia_dos_links_falha_fechada(self):
        with open(os.path.join(self.dir, "segredo-links.key"), "w") as f:
            f.write("")
        with self.assertRaises(envio.Recusado):
            self.real().nao_receber.token("5511922220001")


class TestIsolamento(Base):
    def test_admin_de_uma_org_nao_ve_a_outra(self):
        self.org_com_escala("org-a", "5511911110001")
        self.org_com_escala("org-b", "5511911110002")
        sessao_a = {"telefone": "5511911110001", "demo": False}
        self.a.exigir_acesso(sessao_a, "org-a")
        with self.assertRaises(arm.ErroRequisicao) as c:
            self.a.exigir_acesso(sessao_a, "org-b")
        self.assertEqual(c.exception.status, 404)

    def test_sessao_demo_nao_entra_em_org_real(self):
        self.org_com_escala("org-a", semente.ADMIN_DEMO)
        with self.assertRaises(arm.ErroRequisicao):
            self.a.exigir_acesso({"telefone": semente.ADMIN_DEMO, "demo": True}, "org-a")

    def test_identificador_com_caminho_e_recusado(self):
        for ruim in ("../x", "A", "a/b", "", "a" * 60):
            with self.assertRaises(arm.ErroRequisicao):
                self.a.p_org(ruim)

    def test_cadastro_fica_na_pasta_da_org(self):
        self.org_com_escala("org-a", "5511911110001")
        self.org_com_escala("org-b", "5511911110002", nomes=("Zeca Lima",))
        self.assertEqual([p["nome"] for p in self.a.cadastro("org-b")["pessoas"]], ["Zeca Lima"])


class TestPrivacidade(Base):
    def test_publico_nunca_recebe_telefone(self):
        oid, ids = self.org_com_escala()
        publico = json.dumps(self.a.publicado(oid, "plantao", "pessoas.json"))
        self.assertNotIn("55119222200", publico)
        self.assertNotIn("telefone", publico)

    def test_publicar_campo_privado_e_recusado(self):
        oid, _ = self.org_com_escala()
        with self.assertRaises(arm.ErroRequisicao):
            self.a.publicar(oid, "plantao", "config.json", {"versao": 1, "telefone": "x"})
        with self.assertRaises(arm.ErroRequisicao):
            self.a.publicar(oid, "plantao", "config.json", {"versao": 1, "nota": "ligue 11 98888-2614"})

    def test_pessoas_publicas_perde_campos_privados(self):
        oid, _ = self.org_com_escala()
        r = self.a.publicar(oid, "plantao", "pessoas.json", {"versao": 1, "pessoas": [
            {"id": "x1", "nome": "X", "telefone": "5511999990000", "restricoes": {"celular": "1", "diasPermitidos": [0]}}]})
        self.assertEqual(r["novo"]["pessoas"][0], {"id": "x1", "nome": "X", "ativo": True, "restricoes": {"diasPermitidos": [0]}})

    def test_cadastro_sincroniza_nome_e_situacao(self):
        oid, ids = self.org_com_escala()
        cad = self.a.cadastro(oid)["pessoas"]
        cad[0]["nome"] = "Ana Renomeada"
        cad[1]["ativo"] = False
        self.a.gravar_cadastro(oid, cad)
        pub = {p["id"]: p for p in self.a.publicado(oid, "plantao", "pessoas.json")["pessoas"]}
        self.assertEqual(pub[ids[0]]["nome"], "Ana Renomeada")
        self.assertFalse(pub[ids[1]]["ativo"])

    def test_cadastro_recusa_telefone_invalido(self):
        oid, _ = self.org_com_escala()
        with self.assertRaises(arm.ErroRequisicao):
            self.a.gravar_cadastro(oid, [{"nome": "X", "telefone": "123"}])


class TestSessao(Base):
    def test_sessao_vale_30_dias_e_expira(self):
        t0 = 1_800_000_000
        token = self.a.criar_sessao(DONO, agora=t0)
        self.assertIsNotNone(self.a.sessao(token, agora=t0 + 29 * 86400))
        self.assertIsNone(self.a.sessao(token, agora=t0 + 30 * 86400 + 1))

    def test_token_fica_so_como_hash(self):
        token = self.a.criar_sessao(DONO)
        with open(os.path.join(self.dir, "sessoes.json"), encoding="utf-8") as f:
            self.assertNotIn(token, f.read())

    def test_sair_encerra(self):
        token = self.a.criar_sessao(DONO)
        self.a.encerrar_sessao(token)
        self.assertIsNone(self.a.sessao(token))

    def test_codigo_um_uso_validade_e_tentativas(self):
        c = eg.Codigos()
        cod = c.gerar(DONO, agora=1000)
        self.assertFalse(c.conferir(DONO, "000000" if cod != "000000" else "111111", agora=1001))
        self.assertTrue(c.conferir(DONO, cod, agora=1002))
        self.assertFalse(c.conferir(DONO, cod, agora=1003))  # um uso só
        cod2 = c.gerar(DONO, agora=2000)
        self.assertFalse(c.conferir(DONO, cod2, agora=2000 + 301))  # 5 minutos
        cod3 = c.gerar(DONO, agora=3000)
        for _ in range(5):
            c.conferir(DONO, "999999" if cod3 != "999999" else "888888", agora=3001)
        self.assertFalse(c.conferir(DONO, cod3, agora=3002))  # 5 erros travam

    def test_limite_de_pedidos(self):
        c = eg.Codigos()
        for i in range(3):
            c.gerar(DONO, agora=100 + i)
        with self.assertRaises(arm.ErroRequisicao):
            c.gerar(DONO, agora=110)


class TestModelos(Base):
    def test_cria_tipos_diferentes_de_escala(self):
        self.a.criar_org("Org", "outro", "America/Sao_Paulo", DONO, org_id="org-m")
        for mid in modelos.MODELOS:
            cfg = modelos.config_do_modelo(mid, "Org", mid)
            e = self.a.criar_escala("org-m", f"Escala {mid}", mid, cfg, lembretes=modelos.lembretes_do_modelo(mid))
            self.assertEqual(self.a.publicado("org-m", e["id"], "config.json")["malhaPadrao"]["regras"],
                             modelos.MODELOS[mid]["regras"])
        self.assertEqual(len(self.a.ids_escalas("org-m")), len(modelos.MODELOS))

    def test_plantao_vira_a_meia_noite(self):
        noite = [r for r in modelos.MODELOS["plantao-24h"]["regras"] if r["turnos"] == ["NOITE"]][0]
        self.assertLess(noite["horaFim"], noite["horaInicio"])

    def test_pacote_igreja_e_opcional(self):
        igreja = modelos.lembretes_do_modelo("plantao-24h", "igreja")
        neutro = modelos.lembretes_do_modelo("plantao-24h")
        self.assertIn("A paz de Deus", igreja[0]["modelo"]["texto"])
        self.assertNotIn("A paz de Deus", neutro[0]["modelo"]["texto"])


class TestMensagens(unittest.TestCase):
    def test_horario_exato_do_turno(self):
        t = {"data": "2027-01-04", "tipo": "NOITE", "horaInicio": "19:00", "horaFim": "07:00"}
        self.assertEqual(msg.horario_do_turno(t, {}), "19:00–07:00")

    def test_variavel_desconhecida_e_erro(self):
        self.assertTrue(msg.erros_do_texto("Olá {nme} {data}", "turno"))

    def test_mensal_exige_mes(self):
        self.assertTrue(msg.erros_do_texto("Escala {escala}", "mensal"))
        self.assertFalse(msg.erros_do_texto("Escala {escala} de {mes}", "mensal"))

    def test_sugestao_sem_motor_respeita_tom_e_variaveis(self):
        for cob in msg.COBERTURAS:
            r = motor_modelo.sugestao_sem_motor("tom formal para a empresa", "medio", cob)
            self.assertEqual(r["erros"], [], cob)
        self.assertIn("Prezado", motor_modelo.sugestao_sem_motor("formal", "curto", "turno")["texto"])
        self.assertIn("A paz de Deus", motor_modelo.sugestao_sem_motor("igreja", "curto", "turno")["texto"])

    def test_alteracao_de_texto_exige_versao_e_historico(self):
        antigo = msg.lembretes_padrao()[0]["modelo"]
        novo = {**antigo, "texto": antigo["texto"] + "!"}
        with self.assertRaises(msg.ModeloInvalido):
            msg.conferir_alteracao_de_modelo(antigo, novo)
        ok = {**novo, "versao": 2, "historico": [{"texto": antigo["texto"], "versao": 1}]}
        msg.conferir_alteracao_de_modelo(antigo, ok)


class TestAgendador(Base):
    def rodar(self, quando_utc, **amb):
        s = self.saida(ESCALA_GERAL_ENVIO="real", **amb)
        return ag.Agendador(self.a, s, "https://exemplo").executar(quando_utc)

    def test_vespera_as_18h_no_fuso_da_org(self):
        oid, ids = self.org_com_escala()
        r = self.rodar(utc(2027, 1, 4, 18, 1))
        vesp = [x for x in r if x["tipo"] == "turno"]
        self.assertTrue(vesp)
        self.assertTrue(all(x["estado"] == "enviado" for x in vesp))  # pessoas cadastradas recebem de verdade
        self.assertTrue(all(x["autorizacao"] == "pessoa cadastrada na organização" for x in vesp))
        self.assertEqual(len(self.falso.enviados), len(vesp))
        self.assertEqual(self.rodar(utc(2027, 1, 4, 17, 59)), [])

    def test_fuso_diferente_desloca_o_horario(self):
        oid, _ = self.org_com_escala()
        org = self.a.org(oid)
        org["fuso"] = "America/Manaus"  # UTC−4
        self.a.gravar_org(org)
        self.assertEqual([x for x in self.rodar(utc(2027, 1, 4, 18, 1)) if x["tipo"] == "turno"], [])  # 17:01 em Manaus
        self.assertTrue([x for x in self.rodar(utc(2027, 1, 4, 19, 1)) if x["tipo"] == "turno"])  # 18:01 em Manaus

    def test_nao_repete_o_mesmo_envio(self):
        self.org_com_escala()
        primeiro = self.rodar(utc(2027, 1, 4, 18, 1))
        self.assertTrue(primeiro)
        self.assertEqual(self.rodar(utc(2027, 1, 4, 18, 3)), [])

    def test_resumo_semanal_segunda_8h(self):
        self.org_com_escala()
        r = self.rodar(utc(2027, 1, 4, 8, 0))  # 04/01/2027 é segunda
        self.assertTrue([x for x in r if x["tipo"] == "semana"])
        self.assertFalse([x for x in self.rodar(utc(2027, 1, 5, 8, 0)) if x["tipo"] == "semana"])

    def test_mensal_previa_na_vespera_e_grupo_no_ultimo_dia(self):
        oid, _ = self.org_com_escala()
        previa = [x for x in self.rodar(utc(2027, 1, 30, 18, 0)) if x["tipo"].startswith("mensal")]
        self.assertEqual([x["tipo"] for x in previa], ["mensal-previa"])
        self.assertTrue(previa[0]["imagem"])
        grupo = [x for x in self.rodar(utc(2027, 1, 31, 18, 0)) if x["tipo"].startswith("mensal")]
        self.assertEqual([(x["tipo"], x["estado"], x["destino"]) for x in grupo], [("mensal", "enviado", "grupo")])
        self.assertEqual(self.falso.enviados[-1][:2], ("imagem", "120363000000000009@g.us"))

    def test_mes_cancelado_nao_vai_ao_grupo(self):
        oid, _ = self.org_com_escala()
        esc = self.a.escala(oid, "plantao")
        esc["mensal"] = {"cancelados": ["2027-02"]}
        self.a.gravar_escala(oid, esc)
        self.assertFalse([x for x in self.rodar(utc(2027, 1, 31, 18, 0)) if x["tipo"] == "mensal"])

    def test_alteracao_espera_5_min_e_respeita_silencio(self):
        oid, ids = self.org_com_escala()
        antes = self.a.publicado(oid, "plantao", "blocos.json")
        depois = json.loads(json.dumps(antes))
        t = next(t for t in depois["blocos"][0]["turnos"]
                 if t["data"] >= "2027-01-15" and ids[0] in t["pessoas"] and ids[2] not in t["pessoas"])
        t["pessoas"] = [ids[2] if p == ids[0] else p for p in t["pessoas"]]
        difs = ag.diferencas(antes, depois, "2027-01-10")
        self.assertTrue(difs)
        publicado_em = int(utc(2027, 1, 10, 21, 50).timestamp())
        ag.acumular_pendencias(self.a, oid, "plantao", difs, publicado_em)
        self.assertFalse([x for x in self.rodar(utc(2027, 1, 10, 21, 53)) if x["tipo"] == "alteracao"])  # < 5 min
        self.assertFalse([x for x in self.rodar(utc(2027, 1, 10, 22, 30)) if x["tipo"] == "alteracao"])  # silêncio
        self.assertFalse([x for x in self.rodar(utc(2027, 1, 11, 5, 59)) if x["tipo"] == "alteracao"])
        manha = [x for x in self.rodar(utc(2027, 1, 11, 6, 0)) if x["tipo"] == "alteracao"]
        self.assertEqual(len(manha), len(difs))
        self.assertFalse([x for x in self.rodar(utc(2027, 1, 11, 6, 2)) if x["tipo"] == "alteracao"])  # não repete

    def test_entrar_e_sair_do_mesmo_turno_se_anulam(self):
        oid, ids = self.org_com_escala()
        turno = {"data": "2027-01-20", "tipo": "NOITE", "pessoas": [ids[0]]}
        ag.acumular_pendencias(self.a, oid, "plantao", {ids[0]: {"entrou": [turno], "saiu": []}}, 1)
        pend = ag.acumular_pendencias(self.a, oid, "plantao", {ids[0]: {"entrou": [], "saiu": [turno]}}, 2)
        self.assertEqual(pend, {})

    def test_ensaio_nao_grava_registro(self):
        self.org_com_escala()
        s = self.saida()
        rel = ag.Agendador(self.a, s).executar(utc(2027, 1, 4, 18, 1), ensaio=True)
        self.assertTrue(rel and all(x["estado"] == "simulado" for x in rel))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "registro-agendador.json")))

    def test_primeira_publicacao_e_meses_novos_nao_sao_alteracao(self):
        oid, ids = self.org_com_escala()
        atual = self.a.publicado(oid, "plantao", "blocos.json")
        self.assertEqual(ag.diferencas({"versao": 1, "blocos": []}, atual, "2027-01-01"), {})
        cfg = self.a.publicado(oid, "plantao", "config.json")
        mais = semente.bloco_de_rodizio(cfg, ids, dt.date(2027, 3, 1), dt.date(2027, 3, 31), "b2")
        estendida = {"versao": 1, "blocos": atual["blocos"] + mais["blocos"]}
        self.assertEqual(ag.diferencas(atual, estendida, "2027-01-01"), {})

    def test_passado_nao_gera_aviso_de_alteracao(self):
        oid, ids = self.org_com_escala()
        antes = self.a.publicado(oid, "plantao", "blocos.json")
        depois = json.loads(json.dumps(antes))
        depois["blocos"][0]["turnos"][0]["pessoas"] = []
        self.assertEqual(ag.diferencas(antes, depois, "2027-02-01"), {})

    def test_proximos_envios_lista_sem_enviar(self):
        oid, _ = self.org_com_escala()
        itens = ag.proximos_envios(self.a, oid, "plantao", utc(2027, 1, 25, 12), dias=8)
        self.assertTrue(any(i["tipo"] == "imagem ao grupo" for i in itens))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "saida.jsonl")))


class TestImagem(unittest.TestCase):
    def test_png_valido(self):
        png = imagem.renderizar_mes("Org", "Plantão", "janeiro de 2027",
                                    [{"data": "2027-01-04", "tipo": "NOITE", "horaInicio": "19:00", "horaFim": "07:00", "pessoas": ["a"]}],
                                    {"a": "Ana"})
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


class TestDemonstracao(Base):
    def test_reinicio_recria_demos_e_preserva_org_real(self):
        self.org_com_escala("org-real", DONO)
        orgs = semente.reiniciar_demonstracao(self.a, porteiros=PORTEIROS_FIXO, hoje=dt.date(2027, 1, 1))
        self.assertIn("demo-jardim-sao-luiz", orgs)
        self.assertIn("demo-hospital-exemplo", orgs)
        self.assertGreaterEqual(len(self.a.ids_escalas("demo-hospital-exemplo")), 2)
        semente.reiniciar_demonstracao(self.a, porteiros=PORTEIROS_FIXO)
        self.assertEqual(self.a.org("org-real")["admins"][0]["telefone"], DONO)

    def test_migracao_preserva_a_demonstracao_antiga(self):
        semente.reiniciar_demonstracao(self.a, porteiros=PORTEIROS_FIXO)
        antigos = arm.ler_json(os.path.join(semente.RAIZ_REPO, "public", "dados", "blocos.json"))
        self.assertEqual(self.a.publicado("demo-condominio-exemplo", "portaria", "blocos.json"), antigos)

    def test_demo_usa_telefones_ficticios(self):
        semente.reiniciar_demonstracao(self.a, porteiros=PORTEIROS_FIXO)
        for oid in self.a.ids_orgs():
            for p in self.a.cadastro(oid)["pessoas"]:
                self.assertTrue(p["telefone"].startswith("5511900000"), p)


class TestHTTP(Base):
    """Servidor de verdade numa porta livre: rotas, cookie, isolamento pela API."""

    def setUp(self):
        super().setUp()
        site = os.path.join(self.dir, "site")
        os.makedirs(os.path.join(site, "assets"))
        with open(os.path.join(site, "index.html"), "w", encoding="utf-8") as f:
            f.write("<html>ok</html>")
        self.amb = {"ESCALA_GERAL_DADOS": os.path.join(self.dir, "dados"), "ESCALA_GERAL_SITE": site,
                    "ESCALA_GERAL_SHA": "abc1234"}
        self.app = eg.Aplicacao(self.amb)
        self.app.saida = envio.Saida(os.path.join(self.dir, "dados", "saida.jsonl"), {"ESCALA_GERAL_ENVIO": "real"},
                                     cliente_fabrica=lambda: self.falso, autorizador=self.app.armazem.motivo_destino)
        self.app.porteiros_semente = PORTEIROS_FIXO
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), eg.criar_manipulador(self.app))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.porta = self.srv.server_address[1]

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        super().tearDown()

    def pedir(self, metodo, caminho, corpo=None, cookie=None):
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        cab = {"Content-Type": "application/json"}
        if cookie:
            cab["Cookie"] = cookie
            if cookie.startswith(eg.COOKIE_DEMO + "="):
                cab[eg.CABECALHO_MODO] = "demo"  # como a tela faz em `#/demo/...` (SOL-20261231-63)
        c.request(metodo, caminho, body=json.dumps(corpo) if corpo is not None else None, headers=cab)
        r = c.getresponse()
        dados = r.read()
        biscoito = r.getheader("Set-Cookie")
        tipo = r.getheader("Content-Type") or ""
        c.close()
        return r.status, (json.loads(dados) if tipo.startswith("application/json") else dados), biscoito

    def entrar(self, tel):
        codigos = []
        original = self.app.codigos.gerar
        self.app.codigos.gerar = lambda t, agora=None, origem="": codigos.append(original(t)) or codigos[-1]
        self.assertEqual(self.pedir("POST", "/api/auth/codigo", {"telefone": tel})[0], 200)
        st, _, biscoito = self.pedir("POST", "/api/auth/entrar", {"telefone": tel, "codigo": codigos[-1]})
        self.assertEqual(st, 200)
        return biscoito.split(";")[0]

    def test_versao_expoe_sha(self):
        st, r, _ = self.pedir("GET", "/api/versao")
        self.assertEqual((st, r["sha"]), (200, "abc1234"))

    def test_site_e_servido_e_caminho_maldoso_nao(self):
        self.assertEqual(self.pedir("GET", "/")[0], 200)
        self.assertEqual(self.pedir("GET", "/escala-geral/../../etc/passwd")[0], 404)

    def test_sem_sessao_401(self):
        self.assertEqual(self.pedir("GET", "/api/orgs")[0], 401)

    def test_numero_novo_recebe_codigo_entra_e_cria_organizacao(self):
        novo = "5521977776666"  # nenhum cadastro, nenhuma lista: o login é aberto
        biscoito = self.entrar(novo)
        self.assertEqual([(e[1], "Código" in e[2]) for e in self.falso.enviados], [(novo, True)])
        registro = self.app.saida.ler()[-1]
        self.assertEqual((registro["estado"], registro["autorizacao"]), ("enviado", "código de acesso ao próprio número que o pediu"))
        st, r, _ = self.pedir("POST", "/api/orgs", {"nome": "Minha Equipe", "tipo": "outro"}, biscoito)
        self.assertEqual(st, 200)
        self.assertEqual(r["organizacao"]["admins"][0]["telefone"], novo)

    def pedir_modo(self, metodo, caminho, cookie, modo=None):
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        cab = {"Content-Type": "application/json", "Cookie": cookie}
        if modo:
            cab[eg.CABECALHO_MODO] = modo
        c.request(metodo, caminho, body=b"{}" if metodo == "POST" else None, headers=cab)
        r = c.getresponse()
        dados, biscoito = r.read(), r.getheader("Set-Cookie")
        c.close()
        return r.status, json.loads(dados), biscoito

    def test_demonstracao_nao_substitui_a_sessao_real_no_mesmo_aparelho(self):
        # SOL-20261231-63 — medido na prova ao vivo de 31/12/2026: abrir a demonstração trocava o
        # cookie da sessão real pelo de exemplo; o administrador voltava ao painel como visitante.
        real = self.entrar(DONO)
        st, _, biscoito = self.pedir_modo("POST", "/api/demo/entrar", real, "demo")
        self.assertEqual(st, 200)
        self.assertTrue(biscoito.startswith(eg.COOKIE_DEMO + "="), biscoito)  # cookie próprio, não o real
        aparelho = f"{real}; {biscoito.split(';')[0]}"  # o navegador guarda os dois
        self.assertEqual(self.pedir_modo("GET", "/api/auth/sessao", aparelho)[1]["demo"], False)
        self.assertEqual(self.pedir_modo("GET", "/api/auth/sessao", aparelho, "demo")[1]["demo"], True)
        # Sair da demonstração não derruba a sessão real.
        self.pedir_modo("POST", "/api/auth/sair", aparelho, "demo")
        self.assertEqual(self.pedir_modo("GET", "/api/auth/sessao", aparelho)[1]["ativa"], True)

    def test_modo_demo_nunca_usa_o_cookie_real(self):
        real = self.entrar(DONO)
        st, r, _ = self.pedir_modo("GET", "/api/auth/sessao", real, "demo")
        self.assertEqual((st, r["ativa"]), (200, False))

    def test_2614_entra_como_qualquer_numero(self):
        self.entrar(DONO)
        self.assertEqual(self.app.saida.ler()[-1]["autorizacao"], "código de acesso ao próprio número que o pediu")

    def test_limite_de_codigo_por_origem(self):
        for k in range(eg.MAX_PEDIDOS_ORIGEM_HORA):
            self.assertEqual(self.pedir("POST", "/api/auth/codigo", {"telefone": f"55219777700{k:02d}"})[0], 200)
        st, r, _ = self.pedir("POST", "/api/auth/codigo", {"telefone": "5521977770099"})
        self.assertEqual(st, 429)
        self.assertIn("conexão", r["erro"])
        # Primeiro valor do X-Forwarded-For vem do cliente: trocá-lo não fura o limite (achado R3).
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        c.request("POST", "/api/auth/codigo", body=json.dumps({"telefone": "5521977770098"}),
                  headers={"Content-Type": "application/json", "X-Forwarded-For": "203.0.113.9, 127.0.0.1"})
        self.assertEqual(c.getresponse().status, 429)
        c.close()

    def test_pessoa_cadastrada_recebe_teste_e_quem_nao_esta_no_cadastro_nao(self):
        dono = self.entrar(DONO)
        oid = self.pedir("POST", "/api/orgs", {"nome": "Org Envio"}, dono)[1]["organizacao"]["id"]
        eid = self.pedir("POST", f"/api/orgs/{oid}/escalas", {"modelo": "plantao-24h"}, dono)[1]["escala"]["id"]
        st, cad, _ = self.pedir("PUT", f"/api/orgs/{oid}/cadastro",
                                {"pessoas": [{"nome": "Rita", "telefone": "31 98888-7777", "escalas": [eid]}]}, dono)
        self.assertEqual(st, 200)
        pid = cad["pessoas"][0]["id"]
        lem = self.pedir("GET", f"/api/orgs/{oid}/escalas/{eid}", None, dono)[1]["escala"]["lembretes"][0]["id"]
        st, r, _ = self.pedir("POST", f"/api/orgs/{oid}/escalas/{eid}/testar-envio", {"lembrete": lem, "pessoa": pid}, dono)
        self.assertEqual((st, r["envio"]["estado"], r["envio"]["autorizacao"]), (200, "enviado", "pessoa cadastrada na organização"))
        self.assertEqual(self.falso.enviados[-1][1], "5531988887777")
        self.assertIn("Rita", self.falso.enviados[-1][2])
        self.assertEqual(self.pedir("POST", f"/api/orgs/{oid}/escalas/{eid}/testar-envio",
                                    {"lembrete": lem, "pessoa": "nao-existe"}, dono)[0], 404)
        st, ag_r, _ = self.pedir("GET", f"/api/orgs/{oid}/escalas/{eid}/agenda", None, dono)
        self.assertEqual((ag_r["envio"]["modo"], ag_r["envio"]["usadasHoje"]), ("real", 1))
        self.assertNotIn("trava", ag_r)

    def test_pagina_nao_quero_receber_e_voltar(self):
        token = self.app.saida.nao_receber.token("5531988887777")
        st, html, _ = self.pedir("GET", f"/api/receber/{token}")
        self.assertEqual(st, 200)
        self.assertIn("Não quero mais receber", html.decode())
        self.assertFalse(self.app.saida.nao_receber.bloqueado("5531988887777"))  # GET não muda nada
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        c.request("POST", f"/api/receber/{token}", body="acao=sair", headers={"Content-Type": "application/x-www-form-urlencoded"})
        resp = c.getresponse()
        self.assertEqual(resp.status, 200)
        self.assertIn("não recebe mais", resp.read().decode())
        c.close()
        self.assertTrue(self.app.saida.nao_receber.bloqueado("5531988887777"))
        self.assertIn("Quero voltar a receber", self.pedir("GET", f"/api/receber/{token}")[1].decode())
        self.assertEqual(self.pedir("POST", f"/api/receber/{token}", {"acao": "voltar"})[1], {"ok": True, "recebe": True})
        self.assertFalse(self.app.saida.nao_receber.bloqueado("5531988887777"))
        falso = token[:-1] + ("0" if token[-1] != "0" else "1")
        self.assertEqual(self.pedir("GET", f"/api/receber/{falso}")[0], 404)

    def test_pagina_com_link_antigo_em_base64(self):
        """Links já enviados antes da SOL-20261231-76 seguem abrindo e gravando a preferência."""
        antigo = self.app.saida.nao_receber.token_legado("5531988887777")
        st, html, _ = self.pedir("GET", f"/api/receber/{antigo}")
        self.assertEqual(st, 200)
        self.assertIn("****-7777", html.decode())
        self.assertEqual(self.pedir("POST", f"/api/receber/{antigo}", {"acao": "sair"})[1], {"ok": True, "recebe": False})
        self.assertTrue(self.app.saida.nao_receber.bloqueado("5531988887777"))

    def test_codigo_errado_401(self):
        self.pedir("POST", "/api/auth/codigo", {"telefone": DONO})
        self.assertEqual(self.pedir("POST", "/api/auth/entrar", {"telefone": DONO, "codigo": "12345x"})[0], 401)

    def test_codigo_nao_fica_no_registro(self):
        self.entrar(DONO)
        registros = self.app.saida.ler()
        self.assertEqual(registros[0]["tipo"], "codigo")
        self.assertNotRegex(registros[0]["texto"], r"\d{6}")

    def test_fluxo_completo_e_isolamento_pela_api(self):
        dono = self.entrar(DONO)
        st, r, _ = self.pedir("POST", "/api/orgs", {"nome": "Equipe de Plantão", "tipo": "saude"}, dono)
        self.assertEqual(st, 200)
        oid = r["organizacao"]["id"]
        for modelo in ("plantao-24h", "equipe-trabalho"):
            self.assertEqual(self.pedir("POST", f"/api/orgs/{oid}/escalas", {"modelo": modelo}, dono)[0], 200)
        st, r, _ = self.pedir("GET", f"/api/orgs/{oid}", None, dono)
        self.assertEqual(len(r["escalas"]), 2)
        # outra organização, outro administrador
        org_b = self.app.armazem.criar_org("Outra", "outro", "America/Sao_Paulo", "5511933334444", org_id="outra")
        self.app.armazem.criar_escala("outra", "Secreta", "vazio", modelos.config_do_modelo("vazio", "x"), esc_id="secreta")
        self.assertEqual(self.pedir("GET", "/api/orgs/outra", None, dono)[0], 404)
        self.assertEqual(self.pedir("GET", "/api/orgs/outra/cadastro", None, dono)[0], 404)
        self.assertEqual(self.pedir("PUT", "/api/orgs/outra/cadastro", {"pessoas": []}, dono)[0], 404)
        self.assertEqual(self.pedir("POST", "/api/orgs/outra/escalas/secreta/publicar",
                                    {"arquivo": "blocos.json", "conteudo": {"versao": 1, "blocos": []}}, dono)[0], 404)
        nomes = [o["id"] for o in self.pedir("GET", "/api/orgs", None, dono)[1]["organizacoes"]]
        self.assertEqual(nomes, [oid])
        del org_b

    def test_testar_publicacao_nao_muda_o_publico(self):
        dono = self.entrar(DONO)
        oid = self.pedir("POST", "/api/orgs", {"nome": "Org Teste"}, dono)[1]["organizacao"]["id"]
        eid = self.pedir("POST", f"/api/orgs/{oid}/escalas", {"modelo": "eventos"}, dono)[1]["escala"]["id"]
        novo = {"versao": 1, "blocos": [{"id": "b", "inicio": "2027-01-01", "fim": "2027-01-02", "turnos": []}]}
        st, r, _ = self.pedir("POST", f"/api/orgs/{oid}/escalas/{eid}/publicar", {"arquivo": "blocos.json", "conteudo": novo, "testar": True}, dono)
        self.assertTrue(r["testar"])
        self.assertEqual(self.pedir("GET", f"/api/publico/{oid}/{eid}/blocos.json")[1]["blocos"], [])
        self.assertEqual(self.pedir("GET", f"/api/orgs/{oid}/escalas/{eid}/previa/blocos.json", None, dono)[1], novo)
        self.pedir("POST", f"/api/orgs/{oid}/escalas/{eid}/publicar", {"arquivo": "blocos.json", "conteudo": novo}, dono)
        self.assertEqual(self.pedir("GET", f"/api/publico/{oid}/{eid}/blocos.json")[1], novo)

    def test_demo_entra_sem_codigo_ve_mensagens_e_reinicia(self):
        semente.reiniciar_demonstracao(self.app.armazem, porteiros=PORTEIROS_FIXO)
        st, _, biscoito = self.pedir("POST", "/api/demo/entrar")
        demo = biscoito.split(";")[0]
        orgs = [o["id"] for o in self.pedir("GET", "/api/orgs", None, demo)[1]["organizacoes"]]
        self.assertIn("demo-hospital-exemplo", orgs)
        st, r, _ = self.pedir("POST", "/api/orgs/demo-hospital-exemplo/escalas/enfermagem/agenda/simular",
                              {"quando": f"{dt.date.today().replace(day=1).isoformat()}T18:00"}, demo)
        self.assertEqual(st, 200)
        st, r, _ = self.pedir("GET", "/api/demo/mensagens")
        self.assertEqual(st, 200)
        mes = (dt.date.today().replace(day=1)).strftime("%Y-%m")
        st, png, _ = self.pedir("GET", f"/api/orgs/demo-hospital-exemplo/escalas/enfermagem/imagem?mes={mes}", None, demo)
        self.assertEqual(png[:4], b"\x89PNG")
        self.assertEqual(self.pedir("POST", "/api/demo/reiniciar")[0], 200)

    def test_previa_e_sugestao_de_mensagem(self):
        semente.reiniciar_demonstracao(self.app.armazem, porteiros=PORTEIROS_FIXO)
        demo = self.pedir("POST", "/api/demo/entrar")[2].split(";")[0]
        esc = self.pedir("GET", "/api/orgs/demo-hospital-exemplo/escalas/enfermagem", None, demo)[1]["escala"]
        lem = next(l for l in esc["lembretes"] if l["id"] == "vespera")
        st, r, _ = self.pedir("POST", "/api/orgs/demo-hospital-exemplo/escalas/enfermagem/mensagens/previa", {"lembrete": lem}, demo)
        self.assertTrue(r["ok"] and r["exemplos"])
        st, r, _ = self.pedir("POST", "/api/orgs/demo-hospital-exemplo/escalas/enfermagem/mensagens/sugerir",
                              {"objetivo": "lembrar com tom formal", "cobertura": "turno"}, demo)
        self.assertEqual((st, r["erros"]), (200, []))

    def test_origem_estranha_e_recusada(self):
        self.app.origem = "https://escalas.exemplo"
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        c.request("POST", "/api/auth/codigo", body="{}", headers={"Content-Type": "application/json", "Origin": "https://mal.exemplo"})
        self.assertEqual(c.getresponse().status, 403)
        c.close()


if __name__ == "__main__":
    unittest.main()
