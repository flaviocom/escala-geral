"""Saída de mensagens do escala-geral — com TRAVA no servidor (SOL-20261229-83).

Toda mensagem do produto (código de acesso, lembrete, resumo, aviso de alteração, imagem do mês)
passa por `Saida.enviar`. Nada mais no servidor fala com o WhatsApp.

A trava, em ordem:
1. Organização de DEMONSTRAÇÃO → sempre `simulado` (fica na caixa de mensagens simuladas).
2. `ESCALA_GERAL_ENVIO` diferente de `real` (padrão: `simulado`) → `simulado`.
3. Destino fora de `ESCALA_GERAL_DESTINOS_PERMITIDOS` (sufixos de telefone separados por vírgula;
   grupo do WhatsApp nunca casa com sufixo) → `bloqueado`. Com `ESCALA_GERAL_REDIRECIONAR=1` a
   mensagem vai ao primeiro destino permitido, com o aviso de que era para outra pessoa.
4. Só então o envio real pela Evolution, com conferência do número remetente.

Enquanto o dono não liberar o envio real a terceiros, a lista de permitidos tem só o número dele.
Lista vazia com modo `real` = nada sai (falha fechada).

O cliente Evolution e os utilitários de telefone vêm de escala-porteiros
scripts/vps/avisos_whatsapp.py (origin/main 5b19a0c), sem mudança de comportamento.
"""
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
_TRAVA_ARQUIVO = threading.Lock()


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


def sufixos_permitidos(ambiente):
    bruto = (ambiente or {}).get("ESCALA_GERAL_DESTINOS_PERMITIDOS") or ""
    return [s for s in (re.sub(r"\D", "", p) for p in bruto.split(",")) if len(s) >= 4]


def destino_permitido(destino, sufixos):
    """Grupo nunca casa; telefone casa quando termina num sufixo permitido (≥ 4 dígitos)."""
    if not destino or str(destino).endswith("@g.us"):
        return False
    d = normalizar_telefone(destino)
    return bool(d) and any(d.endswith(s) for s in sufixos)


class Saida:
    """Única porta de saída. Registra TUDO em `saida.jsonl` (simulado, bloqueado, enviado)."""

    def __init__(self, arquivo, ambiente, cliente_fabrica=None):
        self.arquivo = arquivo
        self.ambiente = dict(ambiente or {})
        self.modo = "real" if self.ambiente.get("ESCALA_GERAL_ENVIO") == "real" else "simulado"
        self.sufixos = sufixos_permitidos(self.ambiente)
        self.redirecionar = self.ambiente.get("ESCALA_GERAL_REDIRECIONAR") == "1"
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

    def enviar(self, org_id, tipo, destino, texto, demo=False, imagem_b64=None, escala_id=None, chave=None,
               texto_registro=None):
        """Devolve o registro gravado. `texto_registro` substitui o texto no log (ex.: código mascarado)."""
        base = {"em": agora_utc(), "org": org_id, "escala": escala_id, "tipo": tipo, "chave": chave,
                "destino": destino if demo else mascarar_telefone(destino),
                "texto": texto if texto_registro is None else texto_registro, "imagem": bool(imagem_b64)}
        if demo or self.modo != "real":
            return self._anotar({**base, "estado": "simulado",
                                 "motivo": "demonstração" if demo else "envio real desligado no servidor"})
        alvo, prefixo = destino, ""
        if not destino_permitido(destino, self.sufixos):
            if not (self.redirecionar and self.sufixos):
                return self._anotar({**base, "estado": "bloqueado", "motivo": "destino fora da lista liberada pelo dono"})
            alvo = self.sufixos[0]
            prefixo = f"[TESTE — mensagem destinada a {mascarar_telefone(destino)}]\n\n"
        try:
            if self._cliente is None:
                self._cliente = self._fabrica()
            if imagem_b64:
                r = self._cliente.enviar_imagem(normalizar_telefone(alvo) or alvo, imagem_b64, prefixo + texto)
            else:
                r = self._cliente.enviar_texto(normalizar_telefone(alvo) or alvo, prefixo + texto)
        except Recusado as e:
            return self._anotar({**base, "estado": "falhou", "motivo": str(e)})
        estado = {"enviado": "enviado", "incerto": "incerto"}.get(r.get("resultado"), "falhou")
        return self._anotar({**base, "estado": estado, "redirecionado": bool(prefixo), "http": r.get("http"),
                             "motivo": r.get("erro")})

    def ler(self, filtro=None, limite=200):
        if not os.path.exists(self.arquivo):
            return []
        with open(self.arquivo, encoding="utf-8") as f:
            linhas = [json.loads(l) for l in f if l.strip()]
        if filtro:
            linhas = [l for l in linhas if filtro(l)]
        return linhas[-limite:]
