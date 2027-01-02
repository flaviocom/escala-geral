#!/usr/bin/env python3
"""Servidor do escala-geral — várias organizações, várias escalas (SOL-20261229-83).

Só biblioteca padrão + Pillow (imagem do mês). Atende a API em `/api/...` e o próprio site (a mesma
construção publicada no GitHub Pages, pasta `docs/`), na MESMA origem — o cookie de sessão nunca
atravessa domínio.

Ambiente (nomes; valores ficam no arquivo `.env` do serviço, fora do repositório):
  ESCALA_GERAL_DADOS            pasta dos dados (organizações, sessões, registros)
  ESCALA_GERAL_SITE             pasta do site construído (padrão: ../docs)
  ESCALA_GERAL_HOST / _PORTA    onde escutar (padrão 127.0.0.1:18790)
  ESCALA_GERAL_ORIGEM           https://… público (cookie Secure, conferência de Origin, links)
  ESCALA_GERAL_SHA              commit publicado (exposto em /api/versao)
  ESCALA_GERAL_ENVIO            simulado (padrão) | real — ver envio.py
  ESCALA_GERAL_LIMITE_DIARIO    mensagens por organização por dia (padrão 300) — ver envio.py
  Login aberto (DEC-20261231-08): qualquer número recebe o código e cria a sua organização; os
  limites de pedido de código por número e por origem estão em `Codigos`.
  EVOLUTION_API_URL, EVOLUTION_INSTANCE, EVOLUTION_API_KEY_ARQUIVO, EVOLUTION_NUMERO_SUFIXO
  LITELLM_KEY_ARQUIVO (opcional) — sugestão de texto pelo motor; sem ele, sugestão por regras
"""
import datetime as dt
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import sys
import threading
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

import agendador as ag  # noqa: E402
import armazem as arm  # noqa: E402
import envio  # noqa: E402
import mensagens as msg  # noqa: E402
import modelos  # noqa: E402
import motor_modelo  # noqa: E402
from armazem import ErroRequisicao  # noqa: E402

COOKIE = "eg_sessao"
# Demonstração e sessão real no mesmo aparelho (SOL-20261231-63): a demonstração tem cookie próprio
# e a tela diz qual das duas quer pelo cabeçalho abaixo. Sem o cabeçalho, vale sempre a sessão real.
COOKIE_DEMO = "eg_demo"
CABECALHO_MODO = "X-Escala-Sessao"
VIDA_CODIGO_S = 5 * 60
MAX_PEDIDOS_CODIGO = 3
MAX_PEDIDOS_DIA = 10
MAX_PEDIDOS_ORIGEM_HORA = 10
MAX_PEDIDOS_SERVIDOR_HORA = 300
MAX_TENTATIVAS = 5
LIMITE_CORPO = 2 * 1024 * 1024
DEMO_TELEFONE = "5511900000000"


def ambiente_do_servidor(base=None):
    amb = dict(os.environ if base is None else base)
    envio.carregar_env_arquivo(os.path.join(AQUI, ".env"), amb)
    amb.setdefault("ESCALA_GERAL_DADOS", os.path.join(AQUI, "dados"))
    amb.setdefault("ESCALA_GERAL_SITE", os.path.join(os.path.dirname(AQUI), "docs"))
    return amb


class Codigos:
    """Código de 6 dígitos: só o hash fica na memória; 5 min; 5 tentativas.

    Limites de pedido (o login é aberto a qualquer número desde DEC-20261231-08):
    por número, 3 em 15 min e 10 por dia; por origem (endereço de quem pede), 10 por hora;
    no servidor inteiro, 300 por hora — protege a linha de WhatsApp contra disparo em massa."""

    def __init__(self):
        self.itens, self.trava = {}, threading.Lock()
        self.por_origem, self.todos = {}, []

    def gerar(self, tel, agora=None, origem=""):
        t = agora or time.time()
        with self.trava:
            item = self.itens.get(tel, {"pedidos": []})
            item["pedidos"] = [p for p in item["pedidos"] if t - p < 24 * 3600]
            if sum(1 for p in item["pedidos"] if t - p < 15 * 60) >= MAX_PEDIDOS_CODIGO:
                raise ErroRequisicao(429, "muitos pedidos de código para este número; espere alguns minutos")
            if len(item["pedidos"]) >= MAX_PEDIDOS_DIA:
                raise ErroRequisicao(429, "limite diário de códigos para este número; tente amanhã")
            if origem:
                pedidos_origem = [p for p in self.por_origem.get(origem, []) if t - p < 3600]
                if len(pedidos_origem) >= MAX_PEDIDOS_ORIGEM_HORA:
                    raise ErroRequisicao(429, "muitos pedidos de código a partir desta conexão; espere uma hora")
                if len(self.por_origem) > 5000:  # poda: origens sem pedido na última hora saem da memória
                    self.por_origem = {k: v for k, v in self.por_origem.items() if v and t - v[-1] < 3600}
                self.por_origem[origem] = pedidos_origem + [t]
            self.todos = [p for p in self.todos if t - p < 3600]
            if len(self.todos) >= MAX_PEDIDOS_SERVIDOR_HORA:
                raise ErroRequisicao(429, "muitos pedidos de código agora; tente em alguns minutos")
            self.todos.append(t)
            codigo = f"{secrets.randbelow(1_000_000):06d}"
            item.update({"hash": hashlib.sha256(f"{tel}:{codigo}".encode()).hexdigest(), "expira": t + VIDA_CODIGO_S,
                         "erros": 0})
            item["pedidos"].append(t)
            self.itens[tel] = item
            return codigo

    def conferir(self, tel, codigo, agora=None):
        t = agora or time.time()
        with self.trava:
            item = self.itens.get(tel)
            if not item or not item.get("hash") or item["expira"] < t or item["erros"] >= MAX_TENTATIVAS:
                return False
            esperado = hashlib.sha256(f"{tel}:{codigo}".encode()).hexdigest()
            if hmac.compare_digest(esperado, item["hash"]):
                item["hash"] = None
                return True
            item["erros"] += 1
            return False


class Aplicacao:
    def __init__(self, ambiente):
        self.amb = ambiente
        self.armazem = arm.Armazem(ambiente["ESCALA_GERAL_DADOS"])
        self.saida = envio.Saida(os.path.join(self.armazem.raiz, "saida.jsonl"), ambiente,
                                 autorizador=self.armazem.motivo_destino)
        self.agendador = ag.Agendador(self.armazem, self.saida, ambiente.get("ESCALA_GERAL_ORIGEM", ""))
        self.codigos = Codigos()
        self.origem = (ambiente.get("ESCALA_GERAL_ORIGEM") or "").rstrip("/")
        self.site = os.path.abspath(ambiente["ESCALA_GERAL_SITE"])
        self._ultimo_reinicio = 0.0
        self.porteiros_semente = None  # teste injeta um retrato fixo; produção lê o site público (com cache)
        self.rotas = [
            ("GET", r"/api/versao", self.versao, False),
            ("GET", r"/api/modelos", self.catalogo, False),
            ("POST", r"/api/auth/codigo", self.pedir_codigo, False),
            ("POST", r"/api/auth/entrar", self.entrar, False),
            ("GET", r"/api/auth/sessao", self.ver_sessao, False),
            ("POST", r"/api/auth/sair", self.sair, False),
            ("GET", r"/api/receber/(?P<token>[A-Za-z0-9_-]{22}|[A-Za-z0-9_-]{8,40}\.[0-9a-f]{20})", self.pagina_receber, False),
            ("POST", r"/api/receber/(?P<token>[A-Za-z0-9_-]{22}|[A-Za-z0-9_-]{8,40}\.[0-9a-f]{20})", self.mudar_receber, False),
            ("POST", r"/api/demo/entrar", self.demo_entrar, False),
            ("POST", r"/api/demo/reiniciar", self.demo_reiniciar, False),
            ("GET", r"/api/demo/mensagens", self.demo_mensagens, False),
            ("GET", r"/api/publico/(?P<o>[a-z0-9-]+)/(?P<e>[a-z0-9-]+)/resumo", self.publico_resumo, False),
            ("GET", r"/api/publico/(?P<o>[a-z0-9-]+)/(?P<e>[a-z0-9-]+)/(?P<arq>[a-z]+\.json)", self.publico_arquivo, False),
            ("GET", r"/api/orgs", self.listar_orgs, True),
            ("POST", r"/api/orgs", self.criar_org, True),
            ("GET", r"/api/orgs/(?P<o>[a-z0-9-]+)", self.ver_org, True),
            ("PUT", r"/api/orgs/(?P<o>[a-z0-9-]+)", self.editar_org, True),
            ("GET", r"/api/orgs/(?P<o>[a-z0-9-]+)/cadastro", self.ver_cadastro, True),
            ("PUT", r"/api/orgs/(?P<o>[a-z0-9-]+)/cadastro", self.gravar_cadastro, True),
            ("POST", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas", self.criar_escala, True),
            ("GET", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)", self.ver_escala, True),
            ("PUT", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)", self.editar_escala, True),
            ("POST", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/publicar", self.publicar, True),
            ("GET", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/previa/(?P<arq>[a-z]+\.json)", self.ver_previa, True),
            ("POST", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/mensagens/previa", self.previa_mensagem, True),
            ("POST", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/mensagens/sugerir", self.sugerir_mensagem, True),
            ("GET", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/agenda", self.ver_agenda, True),
            ("POST", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/agenda/simular", self.ensaio_agenda, True),
            ("GET", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/imagem", self.imagem_mes, True),
            ("POST", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/mensal", self.mensal, True),
            ("POST", r"/api/orgs/(?P<o>[a-z0-9-]+)/escalas/(?P<e>[a-z0-9-]+)/testar-envio", self.testar_envio, True),
        ]
        self.rotas = [(m, re.compile(f"^{p}$"), f, s) for m, p, f, s in self.rotas]

    # ── utilidades ────────────────────────────────────────────────────────────────────────────────
    def link_publico(self, org, esc):
        return f"{self.origem}/#/e/{org}/{esc}" if self.origem else f"/#/e/{org}/{esc}"

    def _escala_acessivel(self, sessao, org, esc):
        self.armazem.exigir_acesso(sessao, org)
        return self.armazem.escala(org, esc)

    # ── rotas abertas ─────────────────────────────────────────────────────────────────────────────
    def versao(self, req, **_):
        return {"produto": "escala-geral", "sha": self.amb.get("ESCALA_GERAL_SHA", "desenvolvimento"),
                "envio": self.saida.modo, "agora": arm.agora_iso()}

    def catalogo(self, req, **_):
        return {"escalas": modelos.catalogo(), "variaveis": msg.VARIAVEIS,
                "mensagens": {k: {"nome": v["nome"], "texto": v["texto"]} for k, v in msg.MODELOS_APROVADOS.items()},
                "fusos": list(arm.FUSOS)}

    def pedir_codigo(self, req, corpo, **_):
        tel = arm.digitos((corpo or {}).get("telefone"))
        if not tel:
            raise ErroRequisicao(400, "informe o número do WhatsApp com DDD")
        # Login aberto (DEC-20261231-08): qualquer número recebe o código no PRÓPRIO WhatsApp, entra e
        # cria a sua organização. Quem confirma o código prova que é dono daquele número.
        codigo = self.codigos.gerar(tel, origem=getattr(req, "origem_ip", ""))
        r = self.saida.enviar("acesso", "codigo", tel, f"Código para entrar no escala-geral: {codigo}. "
                              "Válido por 5 minutos. Não compartilhe.", texto_registro="Código de acesso (******)")
        if r["estado"] in ("falhou", "bloqueado"):
            raise ErroRequisicao(503, "não foi possível enviar o código agora; tente de novo em instantes")
        if r["estado"] == "simulado":
            return {"ok": True, "simulado": True,
                    "mensagem": "O envio real está desligado neste servidor: o código não sai pelo WhatsApp."}
        return {"ok": True, "mensagem": "Enviamos um código de 6 dígitos para este WhatsApp. Ele vale por 5 minutos."}

    def entrar(self, req, corpo, **_):
        tel = arm.digitos((corpo or {}).get("telefone"))
        codigo = re.sub(r"\D", "", str((corpo or {}).get("codigo") or ""))
        if not tel or len(codigo) != 6 or not self.codigos.conferir(tel, codigo):
            raise ErroRequisicao(401, "código inválido ou vencido")
        token = self.armazem.criar_sessao(tel)
        req.cookie_novo = token
        return {"ok": True, "demo": False}

    def ver_sessao(self, req, **_):
        s = req.sessao
        if not s:
            return {"ativa": False}
        return {"ativa": True, "demo": s.get("demo", False), "telefone": envio.mascarar_telefone(s["telefone"]),
                "expira": dt.datetime.fromtimestamp(s["expira"], dt.timezone.utc).isoformat()}

    def sair(self, req, **_):
        if req.token:
            self.armazem.encerrar_sessao(req.token)
        req.cookie_novo = ""
        return {"ok": True}

    def demo_entrar(self, req, **_):
        if not self.armazem.orgs_do_telefone(DEMO_TELEFONE, demo=True):
            import semente
            semente.reiniciar_demonstracao(self.armazem, porteiros=self.porteiros_semente)
        req.cookie_novo = self.armazem.criar_sessao(DEMO_TELEFONE, demo=True)
        req.cookie_demo = True  # sempre no cookie da demonstração: nunca sobrescreve a sessão real
        return {"ok": True, "demo": True}

    def demo_reiniciar(self, req, **_):
        if time.time() - self._ultimo_reinicio < 20:
            raise ErroRequisicao(429, "a demonstração acabou de ser reiniciada; espere alguns segundos")
        self._ultimo_reinicio = time.time()
        import semente
        semente.reiniciar_demonstracao(self.armazem, porteiros=self.porteiros_semente)
        demos = {o for o in self.armazem.ids_orgs() if self.armazem.org(o).get("demo")}
        return {"ok": True, "organizacoes": sorted(demos)}

    def demo_mensagens(self, req, **_):
        demos = {o for o in self.armazem.ids_orgs() if self.armazem.org(o).get("demo")}
        return {"mensagens": list(reversed(self.saida.ler(lambda r: r.get("org") in demos, 80)))}

    def publico_resumo(self, req, o, e, **_):
        org, esc = self.armazem.org(o), self.armazem.escala(o, e)
        ident = org.get("identidade") or {}
        return {"organizacao": org["nome"], "escala": esc["nome"], "identidade": ident, "demo": bool(org.get("demo")),
                "publicadaEm": esc.get("publicadaEm"), "versao": esc.get("versao")}

    def publico_arquivo(self, req, o, e, arq, **_):
        self.armazem.escala(o, e)
        dado = self.armazem.publicado(o, e, arq)
        if dado is None:
            raise ErroRequisicao(404, "arquivo não encontrado")
        return dado

    # ── organizações ──────────────────────────────────────────────────────────────────────────────
    def listar_orgs(self, req, **_):
        orgs = self.armazem.orgs_do_telefone(req.sessao["telefone"], demo=req.sessao.get("demo"))
        return {"organizacoes": [{"id": o["id"], "nome": o["nome"], "tipo": o.get("tipo"), "demo": o.get("demo"),
                                  "escalas": len(self.armazem.ids_escalas(o["id"]))} for o in orgs]}

    def criar_org(self, req, corpo, **_):
        c = corpo or {}
        o = self.armazem.criar_org(c.get("nome"), c.get("tipo"), c.get("fuso") or "America/Sao_Paulo",
                                   req.sessao["telefone"], c.get("adminNome") or "", demo=req.sessao.get("demo", False))
        return {"organizacao": o}

    def ver_org(self, req, o, **_):
        org = self.armazem.exigir_acesso(req.sessao, o)
        escalas = []
        for eid in self.armazem.ids_escalas(o):
            e = self.armazem.escala(o, eid)
            blocos = self.armazem.publicado(o, eid, "blocos.json") or {}
            escalas.append({"id": eid, "nome": e["nome"], "modelo": e.get("modelo"), "versao": e.get("versao"),
                            "publicadaEm": e.get("publicadaEm"), "link": self.link_publico(o, eid),
                            "turnos": sum(len(b.get("turnos", [])) for b in blocos.get("blocos", []))})
        return {"organizacao": org, "escalas": escalas}

    def editar_org(self, req, o, corpo, **_):
        org = self.armazem.exigir_acesso(req.sessao, o)
        c = corpo or {}
        if "nome" in c:
            if not isinstance(c["nome"], str) or not 2 <= len(c["nome"].strip()) <= 80:
                raise ErroRequisicao(400, "nome inválido")
            org["nome"] = c["nome"].strip()
        if "fuso" in c:
            if c["fuso"] not in arm.FUSOS:
                raise ErroRequisicao(400, "fuso horário inválido")
            org["fuso"] = c["fuso"]
        if "identidade" in c:
            i = c["identidade"] or {}
            logo = str(i.get("logo") or "")
            if logo and (not logo.startswith("data:image/") or len(logo) > 400_000):
                raise ErroRequisicao(400, "logotipo inválido (imagem até 300 KB)")
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(i.get("cor") or "#1e3a5f")):
                raise ErroRequisicao(400, "cor inválida")
            org["identidade"] = {"titulo": str(i.get("titulo") or org["nome"])[:80], "subtitulo": str(i.get("subtitulo") or "")[:120],
                                 "logo": logo, "cor": i.get("cor") or "#1e3a5f"}
        if "admins" in c:
            admins = []
            for a in c["admins"] or []:
                tel = arm.digitos((a or {}).get("telefone"))
                if not tel:
                    raise ErroRequisicao(400, "telefone de administrador inválido")
                admins.append({"telefone": tel, "nome": str((a or {}).get("nome") or "")[:60]})
            if arm.digitos(req.sessao["telefone"]) not in {a["telefone"] for a in admins}:
                raise ErroRequisicao(400, "você não pode remover a si mesmo dos administradores")
            org["admins"] = admins
        self.armazem.gravar_org(org)
        return {"organizacao": org}

    def ver_cadastro(self, req, o, **_):
        self.armazem.exigir_acesso(req.sessao, o)
        cad = self.armazem.cadastro(o)
        for p in cad.get("pessoas", []):
            p["naoRecebe"] = self.saida.nao_receber.bloqueado(p.get("telefone"))
        return cad

    def gravar_cadastro(self, req, o, corpo, **_):
        self.armazem.exigir_acesso(req.sessao, o)
        return {"versao": 1, "pessoas": self.armazem.gravar_cadastro(o, (corpo or {}).get("pessoas"))}

    # ── escalas ───────────────────────────────────────────────────────────────────────────────────
    def criar_escala(self, req, o, corpo, **_):
        org = self.armazem.exigir_acesso(req.sessao, o)
        c = corpo or {}
        modelo = c.get("modelo") or "vazio"
        if modelo not in modelos.MODELOS:
            raise ErroRequisicao(400, "modelo de escala desconhecido")
        pacote = c.get("pacote") or modelos.MODELOS[modelo]["pacote"]
        if pacote not in ("igreja", "neutro"):
            raise ErroRequisicao(400, "pacote de mensagens inválido")
        nome = c.get("nome") or modelos.MODELOS[modelo]["nome"]
        config = modelos.config_do_modelo(modelo, org.get("identidade", {}).get("titulo") or org["nome"], nome)
        e = self.armazem.criar_escala(o, nome, modelo, config, lembretes=modelos.lembretes_do_modelo(modelo, pacote))
        return {"escala": e, "link": self.link_publico(o, e["id"])}

    def ver_escala(self, req, o, e, **_):
        esc = self._escala_acessivel(req.sessao, o, e)
        return {"escala": esc, "link": self.link_publico(o, e), "historico": self.armazem.historico(o, e),
                "publicado": {a: self.armazem.publicado(o, e, a) for a in arm.ARQUIVOS_PUBLICOS}}

    def editar_escala(self, req, o, e, corpo, **_):
        esc = self._escala_acessivel(req.sessao, o, e)
        c = corpo or {}
        try:
            if "lembretes" in c:
                antigos = {l["id"]: l for l in esc.get("lembretes", [])}
                for novo in msg.validar_lembretes(c["lembretes"]):
                    if novo["id"] in antigos:
                        msg.conferir_alteracao_de_modelo(antigos[novo["id"]].get("modelo"), novo.get("modelo"))
                esc["lembretes"] = c["lembretes"]
            if "horarios" in c:
                esc["horarios"] = msg.validar_horarios(c["horarios"])
        except msg.ModeloInvalido as erro:
            raise ErroRequisicao(400, "; ".join(erro.erros)) from None
        if "nome" in c:
            if not isinstance(c["nome"], str) or not 2 <= len(c["nome"].strip()) <= 80:
                raise ErroRequisicao(400, "nome da escala inválido")
            esc["nome"] = c["nome"].strip()
        if "grupo" in c:
            g = str(c["grupo"] or "").strip()
            if g and not (re.fullmatch(r"[0-9-]{10,40}@g\.us", g) or arm.digitos(g)):
                raise ErroRequisicao(400, "destino do grupo inválido (identificador @g.us ou telefone)")
            esc["grupo"] = g if g.endswith("@g.us") else arm.digitos(g)
        self.armazem.gravar_escala(o, esc)
        return {"escala": esc}

    def publicar(self, req, o, e, corpo, **_):
        self._escala_acessivel(req.sessao, o, e)
        c = corpo or {}
        arquivo, testar = c.get("arquivo"), bool(c.get("testar"))
        r = self.armazem.publicar(o, e, arquivo, c.get("conteudo"), c.get("mensagem") or "", testar=testar)
        afetados = 0
        if arquivo == "blocos.json" and r["anterior"]:
            org = self.armazem.org(o)
            hoje = dt.datetime.now(ZoneInfo(org.get("fuso") or "America/Sao_Paulo")).date().isoformat()
            difs = ag.diferencas(r["anterior"], r["novo"], hoje)
            afetados = len(difs)
            if not testar and difs:
                ag.acumular_pendencias(self.armazem, o, e, difs, int(time.time()))
        turnos = sum(len(b.get("turnos", [])) for b in (r["novo"].get("blocos") or [])) if arquivo == "blocos.json" else None
        return {"ok": True, "testar": testar, "arquivo": arquivo, "versao": r["versao"], "afetados": afetados,
                "turnos": turnos, "link": self.link_publico(o, e) + ("?previa=1" if testar else ""),
                "commits": [{"caminho": f"{o}/{e}/{arquivo}"}]}

    def ver_previa(self, req, o, e, arq, **_):
        self._escala_acessivel(req.sessao, o, e)
        return self.armazem.previa(o, e, arq)

    def _amostra(self, o, e, esc, lem, data_iso):
        blocos = self.armazem.publicado(o, e, "blocos.json") or {}
        por_data = ag.turnos_por_data(blocos)
        cadastro = {p["id"]: p for p in self.armazem.cadastro(o).get("pessoas", [])}
        nomes = {p["id"]: p["nome"] for p in (self.armazem.publicado(o, e, "pessoas.json") or {}).get("pessoas", [])}
        cobertura = lem.get("cobertura")
        if cobertura == "mensal":
            ym = (data_iso or dt.date.today().isoformat())[:7]
            return [{"pessoa": "grupo", "texto": msg.preencher(lem["modelo"]["texto"], {
                "escala": esc["nome"], "mes": ag.nome_mes(ym), "link": self.link_publico(o, e)})}]
        datas = sorted(d for d in por_data if d >= (data_iso or dt.date.today().isoformat()))
        if not datas:
            raise ErroRequisicao(400, "publique uma escala com turnos futuros para ver a prévia")
        base = dt.date.fromisoformat(datas[0])
        if cobertura == "turno":
            base -= dt.timedelta(days=int(lem.get("antecedencia") or 0))
        _, inicio, fim = msg.periodo_de({**lem, "cobertura": "turno" if cobertura == "alteracao" else cobertura}, base.isoformat())
        pessoas = sorted({p for d, ts in por_data.items() if inicio <= d <= fim for t in ts for p in t.get("pessoas", [])})[:3]
        saida = []
        for pid in pessoas:
            c = cadastro.get(pid) or {"nome": nomes.get(pid, pid)}
            turnos = ag.turnos_da_pessoa(por_data, pid, inicio, fim)
            valores = msg.contexto(c.get("comoChamar") or c["nome"], esc["nome"], turnos, inicio, fim,
                                   self.link_publico(o, e), esc.get("horarios"))
            if cobertura == "alteracao":
                valores["mudancas"] = ag.texto_mudancas({"entrou": {"x": turnos[0]}, "saiu": {}}, esc.get("horarios"))
            saida.append({"pessoa": c["nome"], "texto": msg.preencher(lem["modelo"]["texto"], valores)})
        return saida

    def previa_mensagem(self, req, o, e, corpo, **_):
        esc = self._escala_acessivel(req.sessao, o, e)
        lem = (corpo or {}).get("lembrete")
        erros = msg.erros_do_lembrete(lem)
        if erros:
            return {"ok": False, "erros": erros, "exemplos": []}
        return {"ok": True, "erros": [], "exemplos": self._amostra(o, e, esc, lem, (corpo or {}).get("data"))}

    def sugerir_mensagem(self, req, o, e, corpo, **_):
        esc = self._escala_acessivel(req.sessao, o, e)
        c = corpo or {}
        args = (c.get("objetivo"), c.get("tamanho") or "medio", c.get("cobertura") or "turno", esc["nome"], c.get("atual") or "")
        try:
            if self.amb.get("LITELLM_KEY_ARQUIVO") or self.amb.get("LITELLM_KEY"):
                try:
                    r = motor_modelo.gerar(*args, self.amb)
                    return {**r, "origem": "motor"}
                except motor_modelo.MotorIndisponivel:
                    pass
            return motor_modelo.sugestao_sem_motor(*args)
        except ValueError as erro:
            raise ErroRequisicao(400, str(erro)) from None

    def ver_agenda(self, req, o, e, **_):
        self._escala_acessivel(req.sessao, o, e)
        pend = {k: v for k, v in (arm.ler_json(self.armazem.p_org(o, "pendencias.json"), {}) or {}).items()
                if k.startswith(f"{e}|")}
        return {"proximos": ag.proximos_envios(self.armazem, o, e, dt.datetime.now(dt.timezone.utc)),
                "enviados": list(reversed(self.saida.ler(lambda r: r.get("org") == o and r.get("escala") == e, 60))),
                "pendencias": [{"pessoa": k.split("|", 1)[1], "entrou": len(v["entrou"]), "saiu": len(v["saiu"]),
                                "desde": v.get("ultima")} for k, v in pend.items()],
                "envio": self.resumo_envio(o)}

    def resumo_envio(self, o):
        org = self.armazem.org(o)
        demo = bool(org.get("demo"))
        return {"modo": "simulado" if demo else self.saida.modo, "demo": demo,
                "limiteDiario": self.saida.limite_diario,
                "usadasHoje": self.saida.usadas_hoje(o, org.get("fuso"))}

    def ensaio_agenda(self, req, o, e, corpo, **_):
        org = self.armazem.exigir_acesso(req.sessao, o)
        self.armazem.escala(o, e)
        quando = str((corpo or {}).get("quando") or "")
        try:
            local = dt.datetime.fromisoformat(quando).replace(tzinfo=ZoneInfo(org.get("fuso") or "America/Sao_Paulo"))
        except ValueError:
            raise ErroRequisicao(400, "informe data e hora do ensaio (AAAA-MM-DDTHH:MM)") from None
        rel = self.agendador.executar(local.astimezone(dt.timezone.utc), so_org=o, so_escala=e, ensaio=True)
        return {"quando": local.isoformat(), "mensagens": rel}

    def imagem_mes(self, req, o, e, **_):
        org = self.armazem.exigir_acesso(req.sessao, o)
        esc = self.armazem.escala(o, e)
        mes = (req.consulta.get("mes") or [""])[0]
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", mes):
            raise ErroRequisicao(400, "mês inválido (AAAA-MM)")
        return ("image/png", self.agendador.imagem_do_mes(org, esc, mes))

    def mensal(self, req, o, e, corpo, **_):
        esc = self._escala_acessivel(req.sessao, o, e)
        mes = str((corpo or {}).get("mes") or "")
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", mes):
            raise ErroRequisicao(400, "mês inválido (AAAA-MM)")
        cancelados = set((esc.get("mensal") or {}).get("cancelados", []))
        (cancelados.add if (corpo or {}).get("cancelar") else cancelados.discard)(mes)
        esc["mensal"] = {**(esc.get("mensal") or {}), "cancelados": sorted(cancelados)}
        self.armazem.gravar_escala(o, esc)
        return {"mensal": esc["mensal"]}

    def testar_envio(self, req, o, e, corpo, **_):
        """Uma mensagem de teste ao administrador logado ou a UMA pessoa do cadastro desta organização.

        O destino sai sempre do cadastro (o corpo indica só o identificador da pessoa): não há como
        apontar um número qualquer, e a conferência de destino da `Saida` continua valendo."""
        org = self.armazem.exigir_acesso(req.sessao, o)
        esc = self.armazem.escala(o, e)
        c = corpo or {}
        lem = next((l for l in esc.get("lembretes", []) if l.get("id") == c.get("lembrete")), None)
        if not lem:
            raise ErroRequisicao(400, "lembrete não encontrado")
        destino, nome = req.sessao["telefone"], None
        if c.get("pessoa"):
            p = next((p for p in self.armazem.cadastro(o).get("pessoas", []) if p.get("id") == c["pessoa"]), None)
            if not p:
                raise ErroRequisicao(404, "pessoa não encontrada no cadastro")
            if not p.get("telefone"):
                raise ErroRequisicao(400, "esta pessoa não tem WhatsApp cadastrado")
            destino, nome = p["telefone"], p.get("comoChamar") or p["nome"]
        if nome:
            # Para uma pessoa, o teste confirma o cadastro com o nome DELA (a amostra traria outra pessoa).
            texto = (f"Olá, {nome}! Você está no cadastro da escala {esc['nome']} ({org['nome']}). "
                     f"Os lembretes e avisos desta escala vão chegar neste WhatsApp.\n{self.link_publico(o, e)}")
        else:
            try:
                exemplos = self._amostra(o, e, esc, lem, None)
            except ErroRequisicao:
                exemplos = []  # escala ainda sem turnos futuros: o teste usa o texto do modelo
            texto = exemplos[0]["texto"] if exemplos else lem["modelo"]["texto"]
        r = self.saida.enviar(o, "teste", destino, "🧪 TESTE — " + texto, demo=bool(org.get("demo")), escala_id=e,
                              fuso=org.get("fuso"))
        return {"envio": r}

    # ── não quero receber (opt-out) ───────────────────────────────────────────────────────────────
    def _pagina(self, titulo, corpo_html):
        html = ("<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'>"
                "<meta name='viewport' content='width=device-width,initial-scale=1'><meta name='robots' content='noindex'>"
                f"<title>{titulo}</title><style>body{{font-family:system-ui,sans-serif;max-width:32rem;margin:3rem auto;"
                "padding:0 1rem;color:#0f172a}button{font-size:1rem;padding:.7rem 1.2rem;border-radius:.75rem;border:0;"
                "background:#0f172a;color:#fff;cursor:pointer}button:hover{background:#334155}.s{color:#475569}</style>"
                f"</head><body><h1>{titulo}</h1>{corpo_html}</body></html>")
        return ("text/html; charset=utf-8", html.encode("utf-8"))

    def pagina_receber(self, req, token, **_):
        """GET só MOSTRA a página: a pré-visualização de link do WhatsApp faz GET e não pode descadastrar ninguém."""
        alvo = self.saida.nao_receber.resolver(token)  # link opaco ou o antigo em base64 (SOL-20261231-76)
        if not alvo:
            raise ErroRequisicao(404, "link inválido")
        fora = self.saida.nao_receber.bloqueado_link(token)
        acao, botao = ("voltar", "Quero voltar a receber") if fora else ("sair", "Não quero mais receber")
        situacao = ("Este número <strong>não recebe</strong> mensagens do escala-geral." if fora else
                    "Este número <strong>recebe</strong> lembretes e avisos das escalas em que está cadastrado.")
        return self._pagina("Mensagens do escala-geral", (
            f"<p>WhatsApp ****-{alvo['fim']}.</p><p>{situacao}</p>"
            f"<form method='post'><input type='hidden' name='acao' value='{acao}'>"
            f"<button type='submit' title='{botao}'>{botao}</button></form>"
            "<p class='s'>Vale para todas as escalas. Códigos de acesso que você mesmo pedir continuam chegando.</p>"))

    def mudar_receber(self, req, token, corpo, **_):
        if not self.saida.nao_receber.resolver(token):
            raise ErroRequisicao(404, "link inválido")
        acao = (corpo or {}).get("acao")
        if acao not in ("sair", "voltar"):
            raise ErroRequisicao(400, "ação inválida")
        self.saida.nao_receber.marcar_link(token, sair=acao == "sair")
        if getattr(req, "formulario", False):
            texto = ("Pronto: este número não recebe mais mensagens do escala-geral." if acao == "sair" else
                     "Pronto: este número volta a receber as mensagens das escalas em que está cadastrado.")
            return self._pagina("Preferência gravada", f"<p>{texto}</p><p class='s'><a href=''>Mudar de novo</a></p>")
        return {"ok": True, "recebe": acao == "voltar"}

    # ── estático ──────────────────────────────────────────────────────────────────────────────────
    def arquivo_do_site(self, caminho):
        if caminho in ("/", "/index.html", "/escala-geral", "/escala-geral/"):
            rel = "index.html"
        elif caminho.startswith("/escala-geral/"):
            rel = caminho[len("/escala-geral/"):]
        elif caminho in ("/favicon.ico", "/robots.txt"):
            rel = caminho[1:]
        else:
            return None
        if not re.fullmatch(r"[A-Za-z0-9_.\-/]+", rel) or ".." in rel:
            return None
        alvo = os.path.abspath(os.path.join(self.site, rel))
        if not alvo.startswith(self.site + os.sep) or not os.path.isfile(alvo):
            return None
        return alvo


def criar_manipulador(app):
    class Manipulador(BaseHTTPRequestHandler):
        server_version = "escala-geral"
        sys_version = ""

        def log_message(self, formato, *args):
            sys.stderr.write("%s %s\n" % (self.address_string(), formato % args))

        def _cabecalhos_comuns(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "same-origin")
            self.send_header("X-Frame-Options", "DENY")

        def _responder(self, status, corpo, tipo="application/json; charset=utf-8", extra=None):
            dados = corpo if isinstance(corpo, bytes) else json.dumps(corpo, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store" if tipo.startswith(("application/json", "text/html")) or tipo == "image/png" else "public, max-age=300")
            self._cabecalhos_comuns()
            for k, v in (extra or []):
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(dados)

        def _token(self):
            c = SimpleCookie()
            try:
                c.load(self.headers.get("Cookie") or "")
            except Exception:
                return None
            nome = self._nome_cookie()
            return c[nome].value if nome in c else None

        def _nome_cookie(self):
            return COOKIE_DEMO if (self.headers.get(CABECALHO_MODO) or "").strip().lower() == "demo" else COOKIE

        def _tratar(self, metodo):
            partes = urlsplit(self.path)
            caminho = partes.path
            if not caminho.startswith("/api/"):
                if metodo not in ("GET", "HEAD"):
                    return self._responder(405, {"erro": "método não permitido"})
                alvo = app.arquivo_do_site(caminho)
                if not alvo:
                    return self._responder(404, b"nao encontrado", "text/plain; charset=utf-8")
                tipo = mimetypes.guess_type(alvo)[0] or "application/octet-stream"
                with open(alvo, "rb") as f:
                    return self._responder(200, f.read(), tipo + ("; charset=utf-8" if tipo.startswith("text/") else ""))
            if metodo != "GET" and app.origem:
                origem = self.headers.get("Origin")
                if origem and origem.rstrip("/") != app.origem:
                    return self._responder(403, {"erro": "origem não permitida"})
            for m, padrao, funcao, exige in app.rotas:
                achou = padrao.match(caminho)
                if not achou or m != metodo:
                    continue
                self.token = self._token()
                self.sessao = app.armazem.sessao(self.token) if self.token else None
                self.consulta = parse_qs(partes.query)
                self.cookie_novo = None
                self.cookie_demo = False
                self.formulario = False
                # O servidor só escuta na ponte interna: o endereço real vem do Traefik.
                # X-Real-Ip é gravado pelo Traefik; do X-Forwarded-For vale o ÚLTIMO valor (o que o
                # Traefik acrescenta) — o primeiro vem do cliente e pode ser forjado.
                encaminhado = (self.headers.get("X-Forwarded-For") or "").split(",")[-1].strip()
                self.origem_ip = self.headers.get("X-Real-Ip") or encaminhado or self.client_address[0]
                if exige and not self.sessao:
                    return self._responder(401, {"erro": "entre de novo para continuar"})
                corpo = None
                if metodo in ("POST", "PUT"):
                    tamanho = int(self.headers.get("Content-Length") or 0)
                    if tamanho > LIMITE_CORPO:
                        return self._responder(413, {"erro": "conteúdo grande demais"})
                    bruto = self.rfile.read(tamanho) or b""
                    if caminho.startswith("/api/receber/") and \
                            (self.headers.get("Content-Type") or "").startswith("application/x-www-form-urlencoded"):
                        self.formulario = True  # só a página "não quero receber" usa formulário
                        corpo = {k: v[0] for k, v in parse_qs(bruto.decode("utf-8", "replace")).items()}
                    else:
                        try:
                            corpo = json.loads(bruto or b"{}")
                        except ValueError:
                            return self._responder(400, {"erro": "conteúdo inválido"})
                try:
                    r = funcao(self, corpo=corpo, **achou.groupdict())
                except ErroRequisicao as erro:
                    return self._responder(erro.status, {"erro": erro.mensagem})
                except Exception as erro:  # nunca derruba o servidor nem vaza detalhe interno
                    sys.stderr.write(f"erro interno em {caminho}: {type(erro).__name__}: {erro}\n")
                    return self._responder(500, {"erro": "falha interna; tente de novo"})
                extra = []
                if self.cookie_novo is not None:
                    seguro = "; Secure" if app.origem.startswith("https://") else ""
                    vida = 30 * 24 * 3600 if self.cookie_novo else 0
                    nome = COOKIE_DEMO if getattr(self, "cookie_demo", False) else self._nome_cookie()
                    extra.append(("Set-Cookie", f"{nome}={self.cookie_novo}; Path=/; HttpOnly; SameSite=Lax; Max-Age={vida}{seguro}"))
                if isinstance(r, tuple):
                    return self._responder(200, r[1], r[0], extra)
                return self._responder(200, r, extra=extra)
            return self._responder(404, {"erro": "rota não encontrada"})

        def do_GET(self):
            self._tratar("GET")

        def do_HEAD(self):
            self._tratar("HEAD")

        def do_POST(self):
            self._tratar("POST")

        def do_PUT(self):
            self._tratar("PUT")

    return Manipulador


def servir(ambiente=None):
    amb = ambiente_do_servidor(ambiente)
    app = Aplicacao(amb)
    host, porta = amb.get("ESCALA_GERAL_HOST", "127.0.0.1"), int(amb.get("ESCALA_GERAL_PORTA", "18790"))
    servidor = ThreadingHTTPServer((host, porta), criar_manipulador(app))
    print(f"escala-geral em http://{host}:{porta} (envio: {app.saida.modo})", flush=True)
    servidor.serve_forever()


if __name__ == "__main__":
    if "--agendador" in sys.argv:
        ag.principal()
    elif "--semear" in sys.argv:
        import semente
        semente.principal(ambiente_do_servidor())
    else:
        servir()
