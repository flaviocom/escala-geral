"""Armazém do escala-geral: organizações, escalas, cadastro privado e sessões (SOL-20261229-83).

Uma pasta por organização, uma subpasta por escala — o isolamento começa no disco:

    <raiz>/orgs/<org>/org.json                 identidade, fuso, administradores (telefone privado)
    <raiz>/orgs/<org>/cadastro.json            pessoas: nome, nome completo, como chamar, telefone, ativo
    <raiz>/orgs/<org>/pendencias.json          avisos de alteração esperando os 5 minutos
    <raiz>/orgs/<org>/escalas/<esc>/escala.json        nome, modelo, lembretes, grupo, divulgação
    <raiz>/orgs/<org>/escalas/<esc>/publicado/*.json   pessoas.json · config.json · blocos.json (públicos)
    <raiz>/orgs/<org>/escalas/<esc>/previa/*.json      "Testar publicação" grava aqui, nunca no público
    <raiz>/orgs/<org>/escalas/<esc>/versoes/           cada publicação, numerada (nada é apagado)
    <raiz>/sessoes.json · <raiz>/registro-agendador.json · <raiz>/saida.jsonl

Identificador de organização e de escala é validado por expressão fechada ANTES de virar caminho:
não há `..`, barra nem maiúscula que chegue ao sistema de arquivos.
"""
import copy
import hashlib
import json
import os
import re
import secrets
import tempfile
import threading
import time
from datetime import datetime, timezone

RE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,47}$")
RE_PESSOA = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")  # ids herdados usam sublinhado (carlos_henrique)
ARQUIVOS_PUBLICOS = ("pessoas.json", "config.json", "blocos.json")
FUSOS = ("America/Sao_Paulo", "America/Manaus", "America/Belem", "America/Fortaleza", "America/Recife",
         "America/Cuiaba", "America/Porto_Velho", "America/Rio_Branco", "America/Noronha", "Europe/Lisbon",
         "America/New_York", "Europe/Berlin", "Asia/Tokyo")
CHAVES_PRIVADAS = {"telefone", "fone", "phone", "phonenumber", "mobile", "mobilenumber", "celular", "whatsapp",
                   "whatsappnumber", "jid", "nomecompleto", "fullname", "comochamar", "callingname"}
VIDA_SESSAO_S = 30 * 24 * 3600
IDS_RESERVADOS = {"acesso"}  # `acesso` é a origem dos códigos de login em saida.jsonl (fora do limite diário)
_TRAVA = threading.RLock()


class ErroRequisicao(Exception):
    def __init__(self, status, mensagem):
        super().__init__(mensagem)
        self.status, self.mensagem = status, mensagem


def agora_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def gravar_json(caminho, dado):
    """Escrita atômica: arquivo temporário na mesma pasta + `os.replace`."""
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(caminho), prefix=".tmp-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dado, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, caminho)


def ler_json(caminho, padrao=None):
    if not os.path.exists(caminho):
        return copy.deepcopy(padrao)
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def exigir_id(valor, rotulo="identificador"):
    if not isinstance(valor, str) or not RE_ID.match(valor):
        raise ErroRequisicao(400, f"{rotulo} inválido")
    return valor


def gerar_id(nome, existentes):
    base = re.sub(r"[^a-z0-9]+", "-", _sem_acento(str(nome or "")).lower()).strip("-")[:40] or "item"
    if len(base) < 2:
        base = f"{base}-x"
    candidato, n = base, 2
    while candidato in existentes:
        candidato, n = f"{base}-{n}", n + 1
    return candidato


def _sem_acento(texto):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def contem_telefone(valor):
    if not isinstance(valor, str):
        return False
    sem_datas = re.sub(r"\b(?:\d{4}[-/]\d{2}[-/]\d{2}|\d{2}[-/]\d{2}[-/]\d{4})\b", "", valor)
    return re.search(r"\+?\d(?:[\s().-]*\d){7,14}", sem_datas) is not None


def preparar_dado_publico(nome, conteudo):
    """Allowlist antes de qualquer escrita pública (origem: escala-porteiros api_escalas.py, 5b19a0c).
    Telefone, nome completo e "como chamar" nunca chegam ao arquivo público."""
    if nome not in ARQUIVOS_PUBLICOS or not isinstance(conteudo, dict):
        raise ErroRequisicao(400, "arquivo de publicação inválido")
    if nome == "pessoas.json":
        pessoas = conteudo.get("pessoas")
        if conteudo.get("versao") != 1 or not isinstance(pessoas, list):
            raise ErroRequisicao(400, "lista pública de pessoas inválida")
        limpas = []
        for p in pessoas:
            if not isinstance(p, dict) or not isinstance(p.get("id"), str) or not isinstance(p.get("nome"), str):
                raise ErroRequisicao(400, "pessoa pública inválida")
            if contem_telefone(p["id"]) or contem_telefone(p["nome"]):
                raise ErroRequisicao(400, "nome ou identificador parece conter telefone")
            restricoes = _limpar(p.get("restricoes") or {})
            limpas.append({"id": p["id"], "nome": p["nome"], "ativo": p.get("ativo", True) is not False,
                           "restricoes": restricoes if isinstance(restricoes, dict) else {}})
        return {"versao": 1, "pessoas": limpas}
    _conferir(conteudo)
    return conteudo


def _limpar(valor):
    if isinstance(valor, str):
        return None if contem_telefone(valor) else valor
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return valor if abs(valor) < 10_000_000 else None
    if isinstance(valor, list):
        return [i for e in valor if (i := _limpar(e)) is not None]
    if isinstance(valor, dict):
        return {k: i for k, e in valor.items()
                if re.sub(r"[^a-z0-9]", "", str(k).lower()) not in CHAVES_PRIVADAS and (i := _limpar(e)) is not None}
    return valor


def _conferir(valor):
    if isinstance(valor, str) and contem_telefone(valor):
        raise ErroRequisicao(400, "conteúdo contém dado de contato privado")
    if isinstance(valor, list):
        for item in valor:
            _conferir(item)
    elif isinstance(valor, dict):
        for chave, item in valor.items():
            if re.sub(r"[^a-z0-9]", "", str(chave).lower()) in CHAVES_PRIVADAS:
                raise ErroRequisicao(400, "conteúdo contém campo privado")
            _conferir(item)


def digitos(tel):
    d = re.sub(r"\D", "", str(tel or ""))
    if len(d) in (10, 11):
        d = "55" + d
    return d if len(d) in (12, 13) else ""


class Armazem:
    def __init__(self, raiz):
        self.raiz = os.path.abspath(raiz)
        os.makedirs(os.path.join(self.raiz, "orgs"), exist_ok=True)

    # ── caminhos ──────────────────────────────────────────────────────────────────────────────────
    def p_org(self, org, *resto):
        return os.path.join(self.raiz, "orgs", exigir_id(org, "organização"), *resto)

    def p_esc(self, org, esc, *resto):
        return self.p_org(org, "escalas", exigir_id(esc, "escala"), *resto)

    # ── organizações ──────────────────────────────────────────────────────────────────────────────
    def ids_orgs(self):
        base = os.path.join(self.raiz, "orgs")
        return sorted(n for n in os.listdir(base) if RE_ID.match(n) and os.path.exists(os.path.join(base, n, "org.json")))

    def org(self, org):
        dado = ler_json(self.p_org(org, "org.json"))
        if dado is None:
            raise ErroRequisicao(404, "organização não encontrada")
        return dado

    def gravar_org(self, dado):
        with _TRAVA:
            gravar_json(self.p_org(dado["id"], "org.json"), dado)

    def criar_org(self, nome, tipo, fuso, admin_telefone, admin_nome="", demo=False, org_id=None, identidade=None):
        if not isinstance(nome, str) or not 2 <= len(nome.strip()) <= 80:
            raise ErroRequisicao(400, "nome da organização inválido")
        if fuso not in FUSOS:
            raise ErroRequisicao(400, "fuso horário inválido")
        tel = digitos(admin_telefone)
        if not tel:
            raise ErroRequisicao(400, "telefone do administrador inválido")
        with _TRAVA:
            oid = org_id or gerar_id(nome, set(self.ids_orgs()) | IDS_RESERVADOS)
            exigir_id(oid, "organização")
            if oid in IDS_RESERVADOS:
                raise ErroRequisicao(400, "identificador de organização reservado")
            if os.path.exists(self.p_org(oid, "org.json")):
                raise ErroRequisicao(409, "organização já existe")
            dado = {"id": oid, "nome": nome.strip(), "tipo": str(tipo or "outro")[:40], "fuso": fuso, "demo": bool(demo),
                    "identidade": identidade or {"titulo": nome.strip(), "subtitulo": "", "logo": "", "cor": "#1e3a5f"},
                    "admins": [{"telefone": tel, "nome": str(admin_nome or "")[:60]}], "criadaEm": agora_iso()}
            self.gravar_org(dado)
            gravar_json(self.p_org(oid, "cadastro.json"), {"versao": 1, "pessoas": []})
            return dado

    def orgs_do_telefone(self, telefone, demo):
        tel = digitos(telefone)
        saida = []
        for oid in self.ids_orgs():
            o = self.org(oid)
            if bool(o.get("demo")) != bool(demo):
                continue
            if any(a.get("telefone") == tel for a in o.get("admins", [])):
                saida.append(o)
        return saida

    def exigir_acesso(self, sessao, org):
        """404 (não 403) para quem não é administrador: não revela que a organização existe."""
        try:
            o = self.org(org)
        except ErroRequisicao:
            raise ErroRequisicao(404, "organização não encontrada") from None
        tel = digitos(sessao.get("telefone"))
        if bool(o.get("demo")) != bool(sessao.get("demo")) or not any(a.get("telefone") == tel for a in o.get("admins", [])):
            raise ErroRequisicao(404, "organização não encontrada")
        return o

    def motivo_destino(self, org, destino, escala=None):
        """Por que `destino` pode receber mensagem DESTA organização — ou None (não recebe).

        É a conferência que substituiu a lista branca de telefones (DEC-20261231-08): vale o cadastro
        da própria organização, e nada de outra organização conta. Grupo só vale se estiver cadastrado
        numa escala dela (na escala da mensagem, quando ela é informada)."""
        try:
            o = self.org(org)
        except ErroRequisicao:
            return None
        alvo = str(destino or "").strip()
        escalas = [escala] if escala else self.ids_escalas(org)
        grupos = set()
        for eid in escalas:
            try:
                g = str(self.escala(org, eid).get("grupo") or "").strip()
            except ErroRequisicao:
                continue
            if g:
                grupos.add(g)
        if alvo.endswith("@g.us"):
            return "grupo cadastrado na escala" if alvo in grupos else None
        tel = digitos(alvo)
        if not tel:
            return None
        if tel in grupos:
            return "destino do grupo cadastrado na escala"
        for p in self.cadastro(org).get("pessoas", []):
            if p.get("telefone") == tel and p.get("ativo", True):
                return "pessoa cadastrada na organização"
        if any(a.get("telefone") == tel for a in o.get("admins", [])):
            return "administrador da organização"
        return None

    # ── cadastro (privado) ────────────────────────────────────────────────────────────────────────
    def cadastro(self, org):
        return ler_json(self.p_org(org, "cadastro.json"), {"versao": 1, "pessoas": []})

    def gravar_cadastro(self, org, pessoas):
        if not isinstance(pessoas, list) or len(pessoas) > 500:
            raise ErroRequisicao(400, "cadastro inválido")
        escalas = set(self.ids_escalas(org))
        vistos, limpas = set(), []
        for p in pessoas:
            if not isinstance(p, dict):
                raise ErroRequisicao(400, "pessoa inválida")
            nome = str(p.get("nome") or "").strip()
            if not 1 <= len(nome) <= 60 or contem_telefone(nome):
                raise ErroRequisicao(400, "nome de exibição inválido")
            pid = p.get("id") or gerar_id(nome, vistos)
            if not isinstance(pid, str) or not RE_PESSOA.match(pid):
                raise ErroRequisicao(400, "identificador de pessoa inválido")
            if pid in vistos:
                raise ErroRequisicao(400, "duas pessoas com o mesmo identificador")
            vistos.add(pid)
            tel = str(p.get("telefone") or "").strip()
            if tel and not digitos(tel):
                raise ErroRequisicao(400, f"telefone inválido para {nome}")
            membros = [e for e in (p.get("escalas") or []) if e in escalas]
            limpas.append({"id": pid, "nome": nome, "nomeCompleto": str(p.get("nomeCompleto") or nome).strip()[:120],
                           "comoChamar": str(p.get("comoChamar") or nome.split(" ")[0]).strip()[:60],
                           "telefone": digitos(tel), "ativo": p.get("ativo", True) is not False, "escalas": membros})
        with _TRAVA:
            gravar_json(self.p_org(org, "cadastro.json"), {"versao": 1, "pessoas": limpas})
            for esc in escalas:
                self._sincronizar_elenco(org, esc, limpas)
        return limpas

    def _sincronizar_elenco(self, org, esc, cadastro):
        """O cadastro manda no NOME e na SITUAÇÃO; a escala guarda as restrições de cada um."""
        atual = self.publicado(org, esc, "pessoas.json") or {"versao": 1, "pessoas": []}
        por_id = {p["id"]: p for p in atual.get("pessoas", [])}
        novos = []
        for c in cadastro:
            if esc not in c["escalas"] and c["id"] not in por_id:
                continue
            antigo = por_id.pop(c["id"], {"restricoes": {}})
            novos.append({"id": c["id"], "nome": c["nome"], "ativo": c["ativo"] and esc in c["escalas"],
                          "restricoes": antigo.get("restricoes") or {}})
        novos += list(por_id.values())  # quem está na escala sem cadastro continua (nada some)
        if novos != atual.get("pessoas"):
            self.publicar(org, esc, "pessoas.json", {"versao": 1, "pessoas": novos}, "cadastro atualizado")

    # ── escalas ───────────────────────────────────────────────────────────────────────────────────
    def ids_escalas(self, org):
        base = self.p_org(org, "escalas")
        if not os.path.isdir(base):
            return []
        return sorted(n for n in os.listdir(base) if RE_ID.match(n) and os.path.exists(os.path.join(base, n, "escala.json")))

    def escala(self, org, esc):
        dado = ler_json(self.p_esc(org, esc, "escala.json"))
        if dado is None:
            raise ErroRequisicao(404, "escala não encontrada")
        return dado

    def gravar_escala(self, org, dado):
        with _TRAVA:
            gravar_json(self.p_esc(org, dado["id"], "escala.json"), dado)

    def criar_escala(self, org, nome, modelo, config, pessoas=None, blocos=None, lembretes=None, esc_id=None, grupo=""):
        if not isinstance(nome, str) or not 2 <= len(nome.strip()) <= 80:
            raise ErroRequisicao(400, "nome da escala inválido")
        with _TRAVA:
            eid = esc_id or gerar_id(nome, set(self.ids_escalas(org)))
            if os.path.exists(self.p_esc(org, eid, "escala.json")):
                raise ErroRequisicao(409, "escala já existe")
            dado = {"id": eid, "nome": nome.strip(), "modelo": modelo, "criadaEm": agora_iso(), "versao": 0,
                    "lembretes": lembretes or [], "horarios": {}, "grupo": grupo, "mensal": {"cancelados": []}}
            self.gravar_escala(org, dado)
            self.publicar(org, eid, "config.json", config, "configuração inicial do modelo")
            self.publicar(org, eid, "pessoas.json", pessoas or {"versao": 1, "pessoas": []}, "elenco inicial")
            self.publicar(org, eid, "blocos.json", blocos or {"versao": 1, "blocos": []}, "escala vazia")
            return self.escala(org, eid)

    def publicado(self, org, esc, arquivo):
        if arquivo not in ARQUIVOS_PUBLICOS:
            raise ErroRequisicao(404, "arquivo não encontrado")
        return ler_json(self.p_esc(org, esc, "publicado", arquivo))

    def previa(self, org, esc, arquivo):
        if arquivo not in ARQUIVOS_PUBLICOS:
            raise ErroRequisicao(404, "arquivo não encontrado")
        return ler_json(self.p_esc(org, esc, "previa", arquivo)) or self.publicado(org, esc, arquivo)

    def publicar(self, org, esc, arquivo, conteudo, mensagem="", testar=False):
        """Grava o arquivo público (ou só a prévia, em `testar`). Devolve o anterior e o novo."""
        limpo = preparar_dado_publico(arquivo, conteudo)
        with _TRAVA:
            dado = self.escala(org, esc)
            if testar:
                gravar_json(self.p_esc(org, esc, "previa", arquivo), limpo)
                return {"anterior": self.publicado(org, esc, arquivo), "novo": limpo, "versao": dado.get("versao", 0)}
            anterior = self.publicado(org, esc, arquivo)
            gravar_json(self.p_esc(org, esc, "publicado", arquivo), limpo)
            dado["versao"] = int(dado.get("versao") or 0) + 1
            dado["publicadaEm"] = agora_iso()
            gravar_json(self.p_esc(org, esc, "versoes", f"{dado['versao']:05d}-{arquivo}"),
                        {"em": dado["publicadaEm"], "mensagem": str(mensagem)[:200], "conteudo": limpo})
            self.gravar_escala(org, dado)
            prev = self.p_esc(org, esc, "previa", arquivo)
            if os.path.exists(prev):
                os.remove(prev)
            return {"anterior": anterior, "novo": limpo, "versao": dado["versao"]}

    def historico(self, org, esc, limite=30):
        base = self.p_esc(org, esc, "versoes")
        if not os.path.isdir(base):
            return []
        itens = []
        for n in sorted(os.listdir(base))[-limite:]:
            d = ler_json(os.path.join(base, n), {})
            itens.append({"versao": int(n[:5]), "arquivo": n[6:], "em": d.get("em"), "mensagem": d.get("mensagem")})
        return list(reversed(itens))

    # ── sessões ───────────────────────────────────────────────────────────────────────────────────
    def _p_sessoes(self):
        return os.path.join(self.raiz, "sessoes.json")

    def criar_sessao(self, telefone, demo=False, agora=None):
        token = secrets.token_urlsafe(32)
        t = int(agora or time.time())
        with _TRAVA:
            todas = {h: s for h, s in (ler_json(self._p_sessoes(), {}) or {}).items() if s.get("expira", 0) > t}
            todas[hashlib.sha256(token.encode()).hexdigest()] = {"telefone": digitos(telefone), "demo": bool(demo),
                                                                  "criada": t, "expira": t + VIDA_SESSAO_S}
            gravar_json(self._p_sessoes(), todas)
        return token

    def sessao(self, token, agora=None):
        if not token or len(token) > 100:
            return None
        s = (ler_json(self._p_sessoes(), {}) or {}).get(hashlib.sha256(token.encode()).hexdigest())
        if not s or s.get("expira", 0) <= int(agora or time.time()):
            return None
        return s

    def encerrar_sessao(self, token):
        with _TRAVA:
            todas = ler_json(self._p_sessoes(), {}) or {}
            todas.pop(hashlib.sha256(str(token or "").encode()).hexdigest(), None)
            gravar_json(self._p_sessoes(), todas)
