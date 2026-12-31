"""Agendador do escala-geral (SOL-20261229-83) — roda pelo cron a cada 2 minutos.

Para cada organização e cada escala publicada, no FUSO DA ORGANIZAÇÃO:
- lembrete de véspera e resumo semanal (`mensagens.vencimento`, janela de 180 min, sem repetir);
- imagem do mês: PRÉVIA aos administradores na véspera do último dia e envio ao grupo no último dia,
  no horário do lembrete `mensal` (padrão 18:00), salvo se o mês foi cancelado na tela;
- aviso de alteração: só aos afetados, depois de 5 minutos sem nova publicação, e nunca entre 22h e 6h.

Cada envio tem uma chave (`org|escala|lembrete|referência|pessoa`) gravada em
`registro-agendador.json`: a mesma mensagem nunca sai duas vezes. O ensaio (`ensaio=True`) usa uma
hora qualquer, não grava chave e marca tudo como simulado — é o que a demonstração mostra.

Regras de origem: escala-porteiros scripts/vps/disparo.py e divulgacao.py (5b19a0c), reescritas
para várias organizações e várias escalas.
"""
import base64
import datetime as dt
import json
import os
from zoneinfo import ZoneInfo

import armazem as arm
import imagem
import mensagens as msg

MINUTOS_ESTABILIDADE = 5
HORA_INICIO_ENVIO = 6
HORA_FIM_ENVIO = 22
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]


def turnos_por_data(blocos):
    """O bloco que começa depois manda no trecho compartilhado (mesma regra de src/dados/carregar.ts)."""
    por_data = {}
    for b in sorted((blocos or {}).get("blocos", []), key=lambda b: b.get("inicio", "")):
        for d in list(por_data):
            if b["inicio"] <= d <= b["fim"]:
                del por_data[d]
        for t in b.get("turnos", []):
            if b["inicio"] <= t["data"] <= b["fim"]:
                por_data.setdefault(t["data"], []).append(t)
    return por_data


def _chave_turno(t):
    return f"{t['data']}|{t.get('tipo')}|{t.get('rotulo') or ''}|{t.get('horaInicio') or ''}"


def turnos_da_pessoa(por_data, pid, inicio, fim):
    return sorted((t for d, ts in por_data.items() if inicio <= d <= fim for t in ts if pid in t.get("pessoas", [])),
                  key=lambda t: (t["data"], t.get("horaInicio") or "", t.get("tipo")))


def diferencas(blocos_antes, blocos_depois, hoje_iso):
    """{pessoa: {"entrou": [turno], "saiu": [turno]}} só para turnos de HOJE em diante e DENTRO do
    período que já estava publicado. Estender a escala para meses novos, ou a primeira publicação,
    não é "alteração": ninguém tinha sido avisado daqueles dias (achado da prova ao vivo, 31/12/2026)."""
    a, d = turnos_por_data(blocos_antes), turnos_por_data(blocos_depois)
    janelas = [(b["inicio"], b["fim"]) for b in (blocos_antes or {}).get("blocos", []) if b.get("turnos")]
    def mapa(por_data):
        m = {}
        for data, ts in por_data.items():
            if data < hoje_iso or not any(i <= data <= f for i, f in janelas):
                continue
            for t in ts:
                for p in t.get("pessoas", []):
                    m.setdefault(p, {})[_chave_turno(t)] = t
        return m
    ma, md = mapa(a), mapa(d)
    saida = {}
    for p in set(ma) | set(md):
        antes, depois = ma.get(p, {}), md.get(p, {})
        entrou = [depois[k] for k in sorted(set(depois) - set(antes))]
        saiu = [antes[k] for k in sorted(set(antes) - set(depois))]
        if entrou or saiu:
            saida[p] = {"entrou": entrou, "saiu": saiu}
    return saida


def acumular_pendencias(armazem, org, esc, difs, agora_ts):
    """Junta mudanças da mesma pessoa; entrar e sair do mesmo turno se anulam."""
    caminho = armazem.p_org(org, "pendencias.json")
    pend = arm.ler_json(caminho, {}) or {}
    for pid, mud in difs.items():
        chave = f"{esc}|{pid}"
        atual = pend.get(chave, {"entrou": {}, "saiu": {}})
        for t in mud["entrou"]:
            k = _chave_turno(t)
            if k in atual["saiu"]:
                del atual["saiu"][k]
            else:
                atual["entrou"][k] = t
        for t in mud["saiu"]:
            k = _chave_turno(t)
            if k in atual["entrou"]:
                del atual["entrou"][k]
            else:
                atual["saiu"][k] = t
        atual["ultima"] = agora_ts
        if atual["entrou"] or atual["saiu"]:
            pend[chave] = atual
        else:
            pend.pop(chave, None)
    arm.gravar_json(caminho, pend)
    return pend


def hora_permitida(local):
    return HORA_INICIO_ENVIO <= local.hour < HORA_FIM_ENVIO


def texto_mudancas(mud, horarios=None):
    linhas = [f"➕ {msg.linha_do_turno(t, horarios)[2:]}" for t in sorted(mud["entrou"].values(), key=lambda t: t["data"])]
    linhas += [f"➖ {msg.linha_do_turno(t, horarios)[2:]} (não está mais escalado)"
               for t in sorted(mud["saiu"].values(), key=lambda t: t["data"])]
    return "\n".join(linhas)


def nome_mes(ym):
    a, m = ym.split("-")
    return f"{MESES[int(m) - 1]} de {a}"


def ultimo_dia(d):
    return (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)


def proximo_mes(d):
    return (ultimo_dia(d) + dt.timedelta(days=1)).strftime("%Y-%m")


class Agendador:
    def __init__(self, armazem, saida, link_base=""):
        self.a, self.saida, self.link_base = armazem, saida, link_base.rstrip("/")
        self.p_registro = os.path.join(armazem.raiz, "registro-agendador.json")
        self.agora = None

    def link(self, org, esc):
        return f"{self.link_base}/#/e/{org}/{esc}" if self.link_base else ""

    def _ja(self, registro, chave):
        return chave in registro

    def executar(self, agora_utc=None, so_org=None, so_escala=None, ensaio=False):
        agora_utc = agora_utc or dt.datetime.now(dt.timezone.utc)
        self.agora = agora_utc
        registro = {} if ensaio else (arm.ler_json(self.p_registro, {}) or {})
        relatorio = []
        for oid in self.a.ids_orgs():
            if so_org and oid != so_org:
                continue
            org = self.a.org(oid)
            local = agora_utc.astimezone(ZoneInfo(org.get("fuso") or "America/Sao_Paulo"))
            cadastro = {p["id"]: p for p in self.a.cadastro(oid).get("pessoas", [])}
            for eid in self.a.ids_escalas(oid):
                if so_escala and eid != so_escala:
                    continue
                relatorio += self._escala(org, eid, local, cadastro, registro, ensaio)
            relatorio += self._alteracoes(org, local, cadastro, registro, ensaio, so_escala)
        if not ensaio:
            arm.gravar_json(self.p_registro, registro)
        return relatorio

    def _enviar(self, org, esc, tipo, destino, texto, chave, registro, ensaio, imagem_b64=None):
        if self._ja(registro, chave):
            return None
        r = self.saida.enviar(org["id"], tipo, destino, texto, demo=bool(org.get("demo")) or ensaio,
                              imagem_b64=imagem_b64, escala_id=esc, chave=chave, fuso=org.get("fuso"),
                              agora=self.agora)
        if ensaio:
            r["motivo"] = "ensaio do agendador"
        else:
            registro[chave] = {"estado": r["estado"], "em": r["em"]}
        return r

    def _escala(self, org, eid, local, cadastro, registro, ensaio):
        esc = self.a.escala(org["id"], eid)
        blocos = self.a.publicado(org["id"], eid, "blocos.json") or {}
        por_data = turnos_por_data(blocos)
        if not por_data:
            return []
        if not hora_permitida(local):
            # Silêncio das 22h às 6h: nada automático é tentado, nem gravado como já enviado.
            return []
        titulo = esc.get("nome") or eid
        saidas = []
        for lem in esc.get("lembretes", []):
            if not lem.get("ativo"):
                continue
            if lem.get("cobertura") == "mensal":
                saidas += self._mensal(org, esc, lem, local, por_data, registro, ensaio)
                continue
            venc = msg.vencimento(lem, local.replace(tzinfo=None))
            if not venc:
                continue
            ref, inicio, fim = venc
            pessoas = {p for d, ts in por_data.items() if inicio <= d <= fim for t in ts for p in t.get("pessoas", [])}
            for pid in sorted(pessoas):
                c = cadastro.get(pid)
                chave = f"{org['id']}|{eid}|{lem['id']}|{ref}|{pid}"
                if not c or not c.get("ativo") or not c.get("telefone"):
                    continue
                turnos = turnos_da_pessoa(por_data, pid, inicio, fim)
                valores = msg.contexto(c.get("comoChamar") or c["nome"], titulo, turnos, inicio, fim,
                                       self.link(org["id"], eid), esc.get("horarios"))
                texto = msg.preencher(lem["modelo"]["texto"], valores)
                r = self._enviar(org, eid, lem["cobertura"], c["telefone"], texto, chave, registro, ensaio)
                if r:
                    saidas.append(r)
        return saidas

    def imagem_do_mes(self, org, esc, ym):
        blocos = self.a.publicado(org["id"], esc["id"], "blocos.json") or {}
        pessoas = {p["id"]: p["nome"] for p in (self.a.publicado(org["id"], esc["id"], "pessoas.json") or {}).get("pessoas", [])}
        por_data = turnos_por_data(blocos)
        turnos = sorted((t for d, ts in por_data.items() if d.startswith(ym) for t in ts),
                        key=lambda t: (t["data"], t.get("horaInicio") or "", t.get("tipo")))
        ident = org.get("identidade") or {}
        return imagem.renderizar_mes(ident.get("titulo") or org["nome"], esc.get("nome") or esc["id"], nome_mes(ym),
                                     turnos, pessoas, cor=ident.get("cor") or "#1e3a5f")

    def _mensal(self, org, esc, lem, local, por_data, registro, ensaio):
        h, m = map(int, lem["hora"].split(":"))
        marcado = local.replace(hour=h, minute=m, second=0, microsecond=0)
        if not (marcado <= local < marcado + dt.timedelta(minutes=msg.JANELA_MINUTOS)):
            return []
        hoje = local.date()
        fim_mes = ultimo_dia(hoje)
        if hoje == fim_mes - dt.timedelta(days=1):
            etapa = "previa"
        elif hoje == fim_mes:
            etapa = "grupo"
        else:
            return []
        ym = proximo_mes(hoje)
        if not any(d.startswith(ym) for d in por_data):
            return []
        cancelado = ym in (esc.get("mensal") or {}).get("cancelados", [])
        legenda = msg.preencher(lem["modelo"]["texto"], {"escala": esc.get("nome"), "mes": nome_mes(ym),
                                                         "link": self.link(org["id"], esc["id"])})
        png = base64.b64encode(self.imagem_do_mes(org, esc, ym)).decode()
        saidas = []
        if etapa == "previa":
            aviso = (f"👀 Prévia: amanhã às {lem['hora']} esta imagem vai para o grupo da escala {esc.get('nome')}."
                     + ("\n⛔ Este mês está CANCELADO e não será enviado." if cancelado else
                        "\nPara cancelar, abra o painel → Imagem do mês → Cancelar envio.") + "\n\n" + legenda)
            for adm in org.get("admins", []):
                chave = f"{org['id']}|{esc['id']}|mensal-previa|{ym}|{adm['telefone']}"
                r = self._enviar(org, esc["id"], "mensal-previa", adm["telefone"], aviso, chave, registro, ensaio, png)
                if r:
                    saidas.append(r)
        elif not cancelado and esc.get("grupo"):
            chave = f"{org['id']}|{esc['id']}|mensal|{ym}|grupo"
            r = self._enviar(org, esc["id"], "mensal", esc["grupo"], legenda, chave, registro, ensaio, png)
            if r:
                saidas.append(r)
        return saidas

    def _alteracoes(self, org, local, cadastro, registro, ensaio, so_escala=None):
        caminho = self.a.p_org(org["id"], "pendencias.json")
        pend = arm.ler_json(caminho, {}) or {}
        if not pend:
            return []
        saidas, restantes = [], {}
        agora_ts = int(local.timestamp())
        for chave_p, mud in pend.items():
            eid, pid = chave_p.split("|", 1)
            if so_escala and eid != so_escala:
                restantes[chave_p] = mud
                continue
            estavel = agora_ts - int(mud.get("ultima", 0)) >= MINUTOS_ESTABILIDADE * 60
            if not estavel or not hora_permitida(local):
                restantes[chave_p] = mud
                continue
            try:
                esc = self.a.escala(org["id"], eid)
            except arm.ErroRequisicao:
                continue
            lem = next((l for l in esc.get("lembretes", []) if l.get("cobertura") == "alteracao" and l.get("ativo")), None)
            c = cadastro.get(pid)
            if not lem or not c or not c.get("ativo") or not c.get("telefone"):
                continue  # sem aviso ligado ou sem contato: a pendência é descartada (nada a avisar)
            texto = msg.preencher(lem["modelo"]["texto"], {
                "nome": c.get("comoChamar") or c["nome"], "escala": esc.get("nome"),
                "mudancas": texto_mudancas(mud, esc.get("horarios")), "link": self.link(org["id"], eid)})
            chave = f"{org['id']}|{eid}|alteracao|{mud.get('ultima')}|{pid}"
            r = self._enviar(org, eid, "alteracao", c["telefone"], texto, chave, registro, ensaio)
            if r:
                saidas.append(r)
            if ensaio:
                restantes[chave_p] = mud
        if not ensaio:
            arm.gravar_json(caminho, restantes)
        return saidas


def proximos_envios(armazem, org_id, esc_id, a_partir_utc, dias=14):
    """Lista o que o agendador fará nos próximos dias (sem enviar nada): para a tela de agenda."""
    org = armazem.org(org_id)
    esc = armazem.escala(org_id, esc_id)
    fuso = ZoneInfo(org.get("fuso") or "America/Sao_Paulo")
    inicio = a_partir_utc.astimezone(fuso)
    por_data = turnos_por_data(armazem.publicado(org_id, esc_id, "blocos.json") or {})
    itens = []
    for n in range(dias):
        dia = (inicio + dt.timedelta(days=n)).date()
        for lem in esc.get("lembretes", []):
            if not lem.get("ativo") or lem.get("cobertura") == "alteracao":
                continue
            h, m = map(int, lem["hora"].split(":"))
            quando = dt.datetime(dia.year, dia.month, dia.day, h, m)
            if lem["cobertura"] == "mensal":
                fim = ultimo_dia(dia)
                if dia in (fim - dt.timedelta(days=1), fim) and any(d.startswith(proximo_mes(dia)) for d in por_data):
                    itens.append({"quando": quando.isoformat(), "lembrete": lem["nome"],
                                  "tipo": "prévia aos administradores" if dia != fim else "imagem ao grupo",
                                  "mes": proximo_mes(dia),
                                  "cancelado": proximo_mes(dia) in (esc.get("mensal") or {}).get("cancelados", [])})
                continue
            venc = msg.vencimento(lem, quando)
            if not venc:
                continue
            _, a, b = venc
            qtd = len({p for d, ts in por_data.items() if a <= d <= b for t in ts for p in t.get("pessoas", [])})
            if qtd:
                itens.append({"quando": quando.isoformat(), "lembrete": lem["nome"], "tipo": lem["cobertura"], "pessoas": qtd})
    return [i for i in itens if i["quando"] >= inicio.replace(tzinfo=None).isoformat(timespec="minutes")]


def principal():
    """`python -m servidor.agendador` (cron). Lê o mesmo ambiente do servidor."""
    import envio
    import escala_geral
    amb = escala_geral.ambiente_do_servidor()
    a = arm.Armazem(amb["ESCALA_GERAL_DADOS"])
    saida = envio.Saida(os.path.join(a.raiz, "saida.jsonl"), amb, autorizador=a.motivo_destino)
    rel = Agendador(a, saida, amb.get("ESCALA_GERAL_ORIGEM", "")).executar()
    print(json.dumps({"em": arm.agora_iso(), "mensagens": len(rel),
                      "estados": {e: sum(1 for r in rel if r["estado"] == e) for e in {r["estado"] for r in rel}}},
                     ensure_ascii=False))


if __name__ == "__main__":
    principal()
