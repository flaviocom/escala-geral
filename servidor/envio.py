"""Saída de mensagens do escala-geral (SOL-20261229-83 · envio real liberado na SOL-20261231-64).

Toda mensagem do produto (código de acesso, teste, lembrete, resumo, aviso de alteração, imagem do mês)
passa por `Saida.enviar`. Nada mais no servidor fala com o WhatsApp.

Decisão do dono DEC-20261231-08 (31/12/2026): quem testar pode cadastrar números e enviar mensagens
reais. A antiga lista branca de telefones (só o número do dono) e o redirecionamento ao dono foram
REMOVIDOS. O que decide se uma mensagem sai é o CADASTRO da própria organização:

1. Organização de DEMONSTRAÇÃO → sempre `simulado` (fica na caixa de mensagens simuladas).
2. `ESCALA_GERAL_ENVIO` diferente de `real` (padrão: `simulado`) → `simulado`.
3. Conferência do destino (`autorizador`, que lê o armazém): só sai para telefone cadastrado como
   pessoa ou administrador DAQUELA organização, ou para o grupo cadastrado numa escala dela. O código
   de acesso vai só ao próprio número que o pediu. Qualquer outro destino → `bloqueado`. Sem
   autorizador, nada sai (falha fechada).
4. Salvaguardas: quem pediu para não receber (`NaoReceber`) → `bloqueado`; limite diário por
   organização (`ESCALA_GERAL_LIMITE_DIARIO`, padrão 300) → `bloqueado`; silêncio das 22h às 6h no
   fuso da organização para tudo o que é automático (códigos e testes pedidos na hora passam).
5. Só então o envio real pela Evolution, com conferência do número remetente.

Cada registro grava `autorizacao` (por que o destino podia receber) e `id` (identificador da mensagem
devolvido pelo WhatsApp). O cliente Evolution e os utilitários de telefone vêm de escala-porteiros
scripts/vps/avisos_whatsapp.py (origin/main 5b19a0c), sem mudança de comportamento.
"""
import base64
import contextlib
import hashlib
import hmac
import json
import os
import re
import socket
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

RETENTAVEIS = {429, 503}    # recusados ANTES de processar — seguro repetir
AMBIGUOS = {500, 502, 504}  # pode ter sido aceito antes do erro — nunca repetir
_TRAVA_ARQUIVO = threading.RLock()  # reentrante: `NaoReceber.marcar` lê a chave segurando a trava


@contextlib.contextmanager
def _trava_entre_processos(caminho):
    """Servidor e agendador (cron) são processos diferentes e mexem nos mesmos arquivos pequenos."""
    with _TRAVA_ARQUIVO:
        os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
        with open(caminho + ".lock", "a") as f:
            try:
                import fcntl  # só existe no Linux (VPS); no Windows basta a trava da thread
                fcntl.flock(f, fcntl.LOCK_EX)
            except ImportError:
                pass
            yield


def _ler_json(caminho):
    if not os.path.exists(caminho):
        return {}
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f) or {}
    except ValueError:
        return {}  # arquivo cortado: o chamador decide (o contador volta a semear do histórico)


def _gravar_json(caminho, dado):
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    tmp = f"{caminho}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dado, f, ensure_ascii=False, indent=2)
    os.replace(tmp, caminho)


class Recusado(Exception):
    """Pré-condição de segurança não atendida — nada foi enviado."""


def carregar_env_arquivo(caminho, ambiente):
    """Lê `CHAVE=valor` de um arquivo `.env` SEM sobrescrever o que já está no ambiente."""
    if not caminho or not os.path.exists(caminho):
        return
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            nome, valor = linha.split("=", 1)
            nome, valor = nome.strip(), valor.strip().strip('"').strip("'")
            if nome and nome not in ambiente:
                ambiente[nome] = valor


def ler_variavel_de_arquivo(apontador):
    """`/caminho/.env#NOME` → valor de NOME naquele arquivo (a chave continua vivendo num lugar só)."""
    if "#" not in apontador:
        raise Recusado("o apontador da chave precisa do formato caminho#NOME")
    caminho, nome = apontador.rsplit("#", 1)
    if not os.path.exists(caminho):
        raise Recusado("arquivo da chave não encontrado")
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            m = re.match(r"^\s*" + re.escape(nome) + r"\s*=\s*(.*)$", linha)
            if m and m.group(1).strip().strip('"').strip("'"):
                return m.group(1).strip().strip('"').strip("'")
    raise Recusado("variável da chave não encontrada")


def normalizar_telefone(texto):
    """Qualquer formatação → dígitos com DDI 55, ou "" se não reconhecível."""
    d = re.sub(r"\D", "", str(texto or ""))
    if len(d) in (10, 11):
        d = "55" + d
    if len(d) in (12, 13) and d.startswith("55"):
        return d
    return ""


def mascarar_telefone(tel):
    d = re.sub(r"\D", "", str(tel or ""))
    if str(tel or "").endswith("@g.us"):
        return "grupo"
    return f"****-{d[-4:]}" if len(d) >= 4 else "****"


def agora_utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Evolution:
    """Cliente mínimo da Evolution API. `abrir` e `dormir` são injetáveis (nenhum teste toca a rede)."""

    def __init__(self, url, chave, instancia, abrir=urllib.request.urlopen, dormir=time.sleep,
                 tentativas=3, espera_base=2.0, timeout=30):
        self.url, self.chave, self.instancia = url.rstrip("/"), chave, instancia
        self.abrir, self.dormir = abrir, dormir
        self.tentativas, self.espera_base, self.timeout = tentativas, espera_base, timeout

    def _pedir(self, metodo, caminho, corpo=None):
        dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
        req = urllib.request.Request(f"{self.url}{caminho}", data=dados, method=metodo,
                                     headers={"Content-Type": "application/json", "apikey": self.chave})
        with self.abrir(req, timeout=self.timeout) as r:
            texto = r.read().decode("utf-8", errors="replace")
            try:
                return r.status, (json.loads(texto) if texto.strip() else {})
            except ValueError:
                return r.status, {}

    def estado(self):
        _, conn = self._pedir("GET", f"/instance/connectionState/{self.instancia}")
        estado = ((conn or {}).get("instance") or {}).get("state") or (conn or {}).get("state")
        _, lista = self._pedir("GET", f"/instance/fetchInstances?instanceName={self.instancia}")
        dono = ""
        for i in (lista if isinstance(lista, list) else []):
            if i.get("name") == self.instancia:
                dono = re.sub(r"\D", "", str(i.get("ownerJid") or "").split("@")[0])
        return {"estado": estado, "dono": dono}

    def conferir_remetente(self, sufixo):
        e = self.estado()
        if e["estado"] != "open":
            raise Recusado("a instância de envio não está conectada")
        if sufixo and not e["dono"].endswith(sufixo):
            raise Recusado("a instância configurada pertence a outro número; envio recusado")
        return e

    def enviar_texto(self, telefone, texto):
        return self._enviar(f"/message/sendText/{self.instancia}", {"number": telefone, "text": texto})

    def enviar_imagem(self, destino, png_base64, legenda, nome_arquivo="escala.png"):
        return self._enviar(f"/message/sendMedia/{self.instancia}", {
            "number": destino, "mediatype": "image", "mimetype": "image/png",
            "caption": legenda, "media": png_base64, "fileName": nome_arquivo})

    def _enviar(self, caminho, corpo):
        ultimo = None
        for n in range(1, self.tentativas + 1):
            try:
                status, resp = self._pedir("POST", caminho, corpo)
                ident = ((resp or {}).get("key") or {}).get("id") if isinstance(resp, dict) else None
                return {"resultado": "enviado", "http": status, "id": ident, "tentativas": n}
            except urllib.error.HTTPError as e:
                if e.code in AMBIGUOS:
                    return {"resultado": "incerto", "http": e.code, "erro": f"HTTP {e.code} (gateway)", "tentativas": n}
                ultimo = {"resultado": "falhou", "http": e.code, "erro": f"HTTP {e.code}", "tentativas": n}
                if e.code not in RETENTAVEIS:
                    return ultimo
            except urllib.error.URLError as e:
                motivo = getattr(e, "reason", e)
                if not isinstance(motivo, (ConnectionRefusedError, socket.gaierror)):
                    return {"resultado": "incerto", "erro": f"conexão: {motivo}", "tentativas": n}
                ultimo = {"resultado": "falhou", "erro": f"conexão: {motivo}", "tentativas": n}
            except Exception as e:  # timeout, reset, resposta cortada: pode ter saído
                return {"resultado": "incerto", "erro": f"{type(e).__name__}", "tentativas": n}
            if n < self.tentativas:
                self.dormir(self.espera_base * (2 ** (n - 1)))
        return ultimo


LIMITE_DIARIO_PADRAO = 300
TIPOS_NA_HORA = {"codigo", "teste"}  # pedidos por alguém naquele momento: não esperam o silêncio noturno
HORA_INICIO_ENVIO, HORA_FIM_ENVIO = 6, 22
ESTADOS_QUE_CONTAM = {"enviado", "incerto"}  # incerto pode ter saído: conta no limite


def hora_local(fuso, agora=None):
    from zoneinfo import ZoneInfo
    return (agora or datetime.now(timezone.utc)).astimezone(ZoneInfo(fuso or "America/Sao_Paulo"))


def em_silencio(fuso, agora=None):
    h = hora_local(fuso, agora).hour
    return not (HORA_INICIO_ENVIO <= h < HORA_FIM_ENVIO)


def _segredo(raiz):
    """Chave do link "não quero receber". Fica na pasta de dados (chmod 600), nunca no repositório."""
    caminho = os.path.join(raiz, "segredo-links.key")
    with _TRAVA_ARQUIVO:
        if not os.path.exists(caminho):
            os.makedirs(raiz, exist_ok=True)
            tmp = f"{caminho}.{os.getpid()}.tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as f:
                f.write(base64.urlsafe_b64encode(os.urandom(32)).decode())
            os.replace(tmp, caminho)  # escrita atômica: nunca fica um arquivo de chave vazio
        with open(caminho, encoding="utf-8") as f:
            chave = f.read().strip().encode()
    if len(chave) < 40:  # chave curta ou vazia permitiria forjar links: falha fechada
        raise Recusado("chave dos links de opt-out inválida")
    return chave


class NaoReceber:
    """Lista de quem pediu para não receber (opt-out), por telefone, valendo para todas as organizações.

    O link vai no rodapé de cada mensagem a uma pessoa. Desde a SOL-20261231-76 (01/01/2027) o link
    é um IDENTIFICADOR OPACO de 22 caracteres (HMAC do telefone com a chave do servidor, 128 bits): a
    URL não carrega mais o telefone, que antes ia em base64 e ficava nos logs do Traefik. O mapa
    `links-receber.json` liga o identificador ao hash do telefone e aos 4 últimos dígitos (para a
    página mostrar `****-1234`); o telefone inteiro não é gravado em lugar nenhum.

    Compatibilidade: os links antigos (`<telefone em base64>.<assinatura HMAC>`), já enviados, seguem
    valendo — `resolver` confere a assinatura e aceita. Voltar a receber é o mesmo link."""

    def __init__(self, raiz):
        self.raiz = raiz
        self.arquivo = os.path.join(raiz, "nao-receber.json")
        self.arquivo_links = os.path.join(raiz, "links-receber.json")
        self._links_gravados = set()  # evita reler o mapa a cada envio ao mesmo número

    def _hash(self, tel):
        # HMAC com a chave do servidor: o arquivo sozinho não permite descobrir os telefones por força bruta.
        return hmac.new(_segredo(self.raiz), f"nao-receber:{normalizar_telefone(tel)}".encode(), hashlib.sha256).hexdigest()

    def _ler(self):
        return _ler_json(self.arquivo)

    def _gravar(self, dado):
        _gravar_json(self.arquivo, dado)

    def token(self, tel):
        """Identificador opaco e estável do link (o mesmo número recebe sempre o mesmo)."""
        d = normalizar_telefone(tel)
        mac = hmac.new(_segredo(self.raiz), f"link-receber:{d}".encode(), hashlib.sha256).digest()
        ident = base64.urlsafe_b64encode(mac[:16]).decode().rstrip("=")
        if ident not in self._links_gravados:
            with _trava_entre_processos(self.arquivo_links):
                mapa = _ler_json(self.arquivo_links)
                if ident not in mapa:
                    mapa[ident] = {"h": self._hash(d), "fim": d[-4:], "desde": agora_utc()}
                    _gravar_json(self.arquivo_links, mapa)
            self._links_gravados.add(ident)
        return ident

    def token_legado(self, tel):
        """Formato antigo (telefone em base64 + assinatura). Não é mais enviado; existe para provar a compatibilidade."""
        d = normalizar_telefone(tel)
        corpo = base64.urlsafe_b64encode(d.encode()).decode().rstrip("=")
        return f"{corpo}.{hmac.new(_segredo(self.raiz), d.encode(), hashlib.sha256).hexdigest()[:20]}"

    def _telefone_legado(self, token):
        try:
            corpo, assinatura = str(token or "").split(".", 1)
            d = base64.urlsafe_b64decode(corpo + "=" * (-len(corpo) % 4)).decode()
        except (ValueError, UnicodeDecodeError):
            return ""
        esperado = hmac.new(_segredo(self.raiz), d.encode(), hashlib.sha256).hexdigest()[:20]
        return d if normalizar_telefone(d) and hmac.compare_digest(esperado, assinatura) else ""

    def resolver(self, token):
        """Token do link → {"h": hash do telefone, "fim": 4 últimos dígitos} ou None (link inválido)."""
        t = str(token or "")
        if "." in t:
            tel = normalizar_telefone(self._telefone_legado(t))
            return {"h": self._hash(tel), "fim": tel[-4:]} if tel else None
        alvo = _ler_json(self.arquivo_links).get(t)
        return alvo if isinstance(alvo, dict) and alvo.get("h") else None

    def bloqueado(self, tel):
        return bool(tel) and self._hash(tel) in self._ler()

    def bloqueado_link(self, token):
        alvo = self.resolver(token)
        return bool(alvo) and alvo["h"] in self._ler()

    def _marcar_hash(self, h, sair):
        with _trava_entre_processos(self.arquivo):
            dado = self._ler()
            if sair:
                dado[h] = {"desde": agora_utc()}
            else:
                dado.pop(h, None)
            self._gravar(dado)

    def marcar(self, tel, sair):
        self._marcar_hash(self._hash(tel), sair)

    def marcar_link(self, token, sair):
        alvo = self.resolver(token)
        if not alvo:
            raise Recusado("link inválido")
        self._marcar_hash(alvo["h"], sair)


class Saida:
    """Única porta de saída. Registra TUDO em `saida.jsonl` (simulado, bloqueado, enviado, incerto, falhou).

    `autorizador(org, destino, escala) -> motivo | None` diz se o destino está cadastrado naquela
    organização. Quem cria a Saida (servidor e agendador) passa `Armazem.motivo_destino`."""

    def __init__(self, arquivo, ambiente, cliente_fabrica=None, autorizador=None):
        self.arquivo = arquivo
        self.raiz = os.path.dirname(os.path.abspath(arquivo))
        self.ambiente = dict(ambiente or {})
        self.modo = "real" if self.ambiente.get("ESCALA_GERAL_ENVIO") == "real" else "simulado"
        try:
            self.limite_diario = max(1, int(self.ambiente.get("ESCALA_GERAL_LIMITE_DIARIO") or LIMITE_DIARIO_PADRAO))
        except ValueError:
            self.limite_diario = LIMITE_DIARIO_PADRAO
        self.link_base = (self.ambiente.get("ESCALA_GERAL_ORIGEM") or "").rstrip("/")
        self.autorizador = autorizador
        self.nao_receber = NaoReceber(self.raiz)
        self.contador = os.path.join(self.raiz, "contagem-diaria.json")
        self._fabrica = cliente_fabrica or self._cliente_evolution
        self._cliente = None

    def _cliente_evolution(self):
        a = self.ambiente
        url, inst = (a.get("EVOLUTION_API_URL") or "").rstrip("/"), a.get("EVOLUTION_INSTANCE") or ""
        chave = a.get("EVOLUTION_API_KEY") or (ler_variavel_de_arquivo(a["EVOLUTION_API_KEY_ARQUIVO"])
                                               if a.get("EVOLUTION_API_KEY_ARQUIVO") else "")
        if not url or not inst or not chave:
            raise Recusado("envio real sem configuração da Evolution")
        cliente = Evolution(url, chave, inst, tentativas=1)
        cliente.conferir_remetente(re.sub(r"\D", "", a.get("EVOLUTION_NUMERO_SUFIXO") or ""))
        return cliente

    def _anotar(self, registro):
        with _TRAVA_ARQUIVO:
            os.makedirs(os.path.dirname(self.arquivo) or ".", exist_ok=True)
            with open(self.arquivo, "a", encoding="utf-8") as f:
                f.write(json.dumps(registro, ensure_ascii=False) + "\n")
        return registro

    def link_nao_receber(self, destino):
        caminho = f"/api/receber/{self.nao_receber.token(destino)}"
        return f"{self.link_base}{caminho}" if self.link_base else caminho

    def rodape(self, tipo, destino):
        """Rodapé de opt-out: toda mensagem a uma PESSOA (grupo e código de acesso não levam)."""
        if tipo == "codigo" or str(destino).endswith("@g.us") or not normalizar_telefone(destino):
            return ""
        return f"\n\n—\nNão quer mais receber estas mensagens? {self.link_nao_receber(destino)}"

    def _contar_no_historico(self, org_id, fuso, dia):
        """Leitura do saida.jsonl inteiro — só para semear o contador (uma vez por organização) ou dia passado."""
        total = 0
        for r in self.ler(lambda r: r.get("org") == org_id and r.get("estado") in ESTADOS_QUE_CONTAM, limite=None):
            try:
                quando = datetime.fromisoformat(r["em"])
            except (KeyError, ValueError, TypeError):
                continue
            if hora_local(fuso, quando).date().isoformat() == dia:
                total += 1
        return total

    def usadas_hoje(self, org_id, fuso=None, agora=None):
        """Mensagens que contam no limite diário (SOL-20261231-75). Lê `contagem-diaria.json`
        ({org: {"dia", "n"}}, um item por organização) em vez de reler todo o saida.jsonl a cada envio."""
        dia = hora_local(fuso, agora).date().isoformat()
        with _trava_entre_processos(self.contador):
            contagem = _ler_json(self.contador)
            atual = contagem.get(org_id)
            if isinstance(atual, dict) and atual.get("dia") == dia:
                return int(atual.get("n") or 0)
            if isinstance(atual, dict) and str(atual.get("dia") or "") > dia:
                return self._contar_no_historico(org_id, fuso, dia)  # pergunta sobre dia passado: raro
            if isinstance(atual, dict):
                return 0  # dia novo: começa do zero sem ler nada
            n = self._contar_no_historico(org_id, fuso, dia)  # organização ainda sem contador: semeia uma vez
            contagem[org_id] = {"dia": dia, "n": n}
            _gravar_json(self.contador, contagem)
            return n

    def _somar_no_dia(self, org_id, fuso, em):
        dia = hora_local(fuso, datetime.fromisoformat(em)).date().isoformat()
        with _trava_entre_processos(self.contador):
            contagem = _ler_json(self.contador)
            atual = contagem.get(org_id)
            if not isinstance(atual, dict):
                contagem[org_id] = {"dia": dia, "n": self._contar_no_historico(org_id, fuso, dia)}  # já inclui este
            elif atual.get("dia") == dia:
                contagem[org_id] = {"dia": dia, "n": int(atual.get("n") or 0) + 1}
            elif str(atual.get("dia") or "") < dia:
                contagem[org_id] = {"dia": dia, "n": 1}
            else:
                return  # registro de um dia que já passou: não mexe na conta de hoje
            _gravar_json(self.contador, contagem)

    def enviar(self, org_id, tipo, destino, texto, demo=False, imagem_b64=None, escala_id=None, chave=None,
               texto_registro=None, fuso=None, agora=None):
        """Devolve o registro gravado. `texto_registro` substitui o texto no log (ex.: código mascarado)."""
        texto = texto + self.rodape(tipo, destino)
        em = agora.astimezone(timezone.utc).isoformat(timespec="seconds") if agora else agora_utc()
        base = {"em": em, "org": org_id, "escala": escala_id, "tipo": tipo, "chave": chave,
                "destino": destino if demo else mascarar_telefone(destino),
                "texto": texto if texto_registro is None else texto_registro, "imagem": bool(imagem_b64)}
        if demo or self.modo != "real":
            return self._anotar({**base, "estado": "simulado",
                                 "motivo": "demonstração" if demo else "envio real desligado no servidor"})
        if tipo == "codigo" and org_id == "acesso":
            autorizacao = "código de acesso ao próprio número que o pediu"
        else:
            autorizacao = self.autorizador(org_id, destino, escala_id) if self.autorizador else None
        if not autorizacao:
            return self._anotar({**base, "estado": "bloqueado", "motivo": "destino não cadastrado nesta organização"})
        base["autorizacao"] = autorizacao
        if tipo != "codigo" and self.nao_receber.bloqueado(destino):
            return self._anotar({**base, "estado": "bloqueado", "motivo": "a pessoa pediu para não receber"})
        if tipo not in TIPOS_NA_HORA and em_silencio(fuso, agora):
            return self._anotar({**base, "estado": "bloqueado", "motivo": "silêncio noturno (22h às 6h)"})
        if org_id != "acesso" and self.usadas_hoje(org_id, fuso, agora) >= self.limite_diario:
            return self._anotar({**base, "estado": "bloqueado",
                                 "motivo": f"limite diário da organização atingido ({self.limite_diario} mensagens)"})
        alvo = normalizar_telefone(destino) or destino
        try:
            if self._cliente is None:
                self._cliente = self._fabrica()
            if imagem_b64:
                r = self._cliente.enviar_imagem(alvo, imagem_b64, texto)
            else:
                r = self._cliente.enviar_texto(alvo, texto)
        except Recusado as e:
            return self._anotar({**base, "estado": "falhou", "motivo": str(e)})
        estado = {"enviado": "enviado", "incerto": "incerto"}.get(r.get("resultado"), "falhou")
        registro = self._anotar({**base, "estado": estado, "http": r.get("http"), "id": r.get("id"),
                                 "motivo": r.get("erro")})
        if estado in ESTADOS_QUE_CONTAM and org_id != "acesso":
            self._somar_no_dia(org_id, fuso, em)
        return registro

    def ler(self, filtro=None, limite=200):
        if not os.path.exists(self.arquivo):
            return []
        linhas = []
        with open(self.arquivo, encoding="utf-8") as f:
            for l in f:
                if not l.strip():
                    continue
                try:
                    linhas.append(json.loads(l))
                except ValueError:
                    continue  # linha cortada (queda no meio da escrita) não derruba os envios
        if filtro:
            linhas = [l for l in linhas if filtro(l)]
        return linhas if limite is None else linhas[-limite:]
