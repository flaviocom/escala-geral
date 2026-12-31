"""Demonstração e migração preservadora do escala-geral (SOL-20261229-83).

`reiniciar_demonstracao` apaga SOMENTE as organizações marcadas `demo: true` e as recria:

1. **Igreja Jardim São Luiz — Porteiros**: o piloto. Nomes, configuração e escala vêm do site
   PÚBLICO da escala dos porteiros (só leitura; nada é escrito lá), guardados em cache na primeira
   vez. Os telefones são FICTÍCIOS (5511900000NNN). Segunda escala: equipe de som, nomes fictícios.
2. **Hospital Exemplo — Plantões**: outro tipo de escala — plantão 24 h virando a meia-noite e
   recepção em dois turnos. Nomes e telefones fictícios.
3. **Condomínio Exemplo — Portaria**: a migração preservadora da demonstração antiga do
   escala-geral (16 pessoas, 183 turnos de 2026, `public/dados/`). O endereço antigo no GitHub Pages
   continua servindo os mesmos arquivos; aqui eles ganham cadastro e lembretes.

Organizações reais (`demo: false`) nunca são tocadas por este arquivo.
"""
import datetime as dt
import json
import os
import shutil
import urllib.request

import armazem as arm
import modelos
import mensagens as msg

SITE_PORTEIROS = "https://flaviocom.github.io/escala-porteiros/dados/"
ADMIN_DEMO = "5511900000000"
GRUPO_FICTICIO = "120363000000000001@g.us"
RAIZ_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NOMES_SOM = ["Ana Souza", "Bruno Lima", "Carla Dias", "Diego Rocha", "Elisa Prado", "Fábio Nunes"]
NOMES_ENFERMAGEM = ["Juliana Alves", "Marcos Teixeira", "Patrícia Gomes", "Rafael Moura", "Sabrina Costa",
                    "Tiago Ferraz", "Vanessa Lopes", "William Duarte"]
NOMES_RECEPCAO = ["Larissa Pinto", "Otávio Ramos", "Renata Melo", "Igor Batista", "Camila Freitas"]


def _telefone(n):
    return f"5511900000{n:03d}"


def _baixar_porteiros(cache):
    """Lê o site público dos porteiros uma vez e guarda em cache (o reinício seguinte não usa rede)."""
    os.makedirs(cache, exist_ok=True)
    saida = {}
    for nome in arm.ARQUIVOS_PUBLICOS:
        caminho = os.path.join(cache, nome)
        if not os.path.exists(caminho):
            with urllib.request.urlopen(SITE_PORTEIROS + nome, timeout=30) as r:
                dado = json.loads(r.read().decode("utf-8"))
            arm.gravar_json(caminho, dado)
        saida[nome] = arm.ler_json(caminho)
    return saida


def _expandir(config, inicio, fim):
    """Malha → turnos vazios (mesma leitura de src/dominio/malha.ts: diaSemana 0 = domingo)."""
    d, turnos = inicio, []
    while d <= fim:
        js = (d.weekday() + 1) % 7
        ocorrencia = (d.day - 1) // 7 + 1
        for r in config["malhaPadrao"]["regras"]:
            if r["diaSemana"] != js or (r.get("somenteOcorrencia") and r["somenteOcorrencia"] != ocorrencia):
                continue
            for tipo in r["turnos"]:
                t = {"data": d.isoformat(), "tipo": tipo, "pessoas": [], "capacidade": r.get("capacidade") or config["capacidadePadrao"]}
                for k in ("rotulo", "horaInicio", "horaFim"):
                    if r.get(k):
                        t[k] = r[k]
                turnos.append(t)
        d += dt.timedelta(days=1)
    return turnos


def bloco_de_rodizio(config, ids, inicio, fim, bloco_id):
    """Rodízio simples para a demonstração nascer com escala publicada. O botão Gerar da tela usa
    o motor completo (src/dominio/gerador.ts) e substitui este bloco quando o visitante quiser."""
    turnos, i = _expandir(config, inicio, fim), 0
    for t in turnos:
        escolhidos = []
        while len(escolhidos) < min(t["capacidade"], len(ids)):
            p = ids[i % len(ids)]
            i += 1
            if p not in escolhidos:
                escolhidos.append(p)
        t["pessoas"] = escolhidos
    return {"versao": 1, "blocos": [{"id": bloco_id, "inicio": inicio.isoformat(), "fim": fim.isoformat(),
                                     "geradoEm": dt.date.today().isoformat(), "origem": "algoritmo", "pisoAlcancado": None,
                                     "elenco": ids, "malha": config["malhaPadrao"], "turnos": turnos}]}


def _ligar(lembretes, *ids):
    for l in lembretes:
        l["ativo"] = l["id"] in ids
    return lembretes


def _cadastrar(a, org, pessoas_por_escala, base_tel):
    """pessoas_por_escala: {escala: [(id, nome)]} → cadastro único, telefone fictício por pessoa."""
    unicos = {}
    for esc, lista in pessoas_por_escala.items():
        for pid, nome in lista:
            p = unicos.setdefault(pid, {"id": pid, "nome": nome, "nomeCompleto": nome, "comoChamar": nome.split(" ")[0],
                                        "telefone": _telefone(base_tel + len(unicos)), "ativo": True, "escalas": []})
            p["escalas"].append(esc)
    a.gravar_cadastro(org, list(unicos.values()))


def _ids(nomes):
    return [(arm.gerar_id(n, set()), n) for n in nomes]


def _org_demo(a, oid, nome, tipo, cor):
    return a.criar_org(nome, tipo, "America/Sao_Paulo", ADMIN_DEMO, "Visitante da demonstração", demo=True, org_id=oid,
                       identidade={"titulo": nome, "subtitulo": "Demonstração", "logo": "", "cor": cor})


def _escala_fixa(a, org, eid, nome, modelo, titulo, nomes, inicio, fim, pacote=None, ligados=("semanal", "vespera", "alteracao", "mensal")):
    config = modelos.config_do_modelo(modelo, titulo, nome)
    ids = [i for i, _ in nomes]
    pessoas = {"versao": 1, "pessoas": [{"id": i, "nome": n, "ativo": True, "restricoes": {}} for i, n in nomes]}
    a.criar_escala(org, nome, modelo, config, pessoas=pessoas, blocos=bloco_de_rodizio(config, ids, inicio, fim, f"bloco-{eid}"),
                   lembretes=_ligar(modelos.lembretes_do_modelo(modelo, pacote), *ligados), esc_id=eid, grupo=GRUPO_FICTICIO)


def reiniciar_demonstracao(a, porteiros=None, hoje=None):
    hoje = hoje or dt.date.today()
    for oid in a.ids_orgs():
        if a.org(oid).get("demo"):
            shutil.rmtree(a.p_org(oid))
    inicio = hoje.replace(day=1)
    fim = (inicio + dt.timedelta(days=95)).replace(day=1) - dt.timedelta(days=1)

    # 1 · Porteiros (piloto) + equipe de som
    org1 = "demo-jardim-sao-luiz"
    _org_demo(a, org1, "Igreja Jardim São Luiz", "igreja", "#1e3a5f")
    try:
        dados = porteiros or _baixar_porteiros(os.path.join(a.raiz, "semente-cache", "porteiros"))
        pessoas_p = [(p["id"], p["nome"]) for p in dados["pessoas.json"]["pessoas"] if p.get("ativo", True)]
        cfg = dados["config.json"]
        cfg.setdefault("identidade", {}).update({"titulo": "Igreja Jardim São Luiz", "subtitulo": "Escala dos porteiros — demonstração", "logo": ""})
        a.criar_escala(org1, "Porteiros", "portaria-igreja", cfg, pessoas={"versao": 1, "pessoas": dados["pessoas.json"]["pessoas"]},
                       blocos=dados["blocos.json"], lembretes=_ligar(msg.lembretes_padrao("igreja"), "semanal", "vespera", "alteracao", "mensal"),
                       esc_id="porteiros", grupo=GRUPO_FICTICIO)
    except (OSError, ValueError, KeyError):
        pessoas_p = _ids(["Paulo Exemplo", "Pedro Exemplo", "João Exemplo", "Tiago Exemplo", "André Exemplo", "Filipe Exemplo"])
        _escala_fixa(a, org1, "porteiros", "Porteiros", "portaria-igreja", "Igreja Jardim São Luiz", pessoas_p, inicio, fim, "igreja")
    som = _ids(NOMES_SOM)
    _escala_fixa(a, org1, "som", "Equipe de som", "som-igreja", "Igreja Jardim São Luiz", som, inicio, fim, "igreja")
    _cadastrar(a, org1, {"porteiros": pessoas_p, "som": som}, 100)

    # 2 · Hospital: plantão 24 h (virada da meia-noite) + recepção
    org2 = "demo-hospital-exemplo"
    _org_demo(a, org2, "Hospital Exemplo", "saude", "#0f766e")
    enf, rec = _ids(NOMES_ENFERMAGEM), _ids(NOMES_RECEPCAO)
    _escala_fixa(a, org2, "enfermagem", "Plantão de enfermagem", "plantao-24h", "Hospital Exemplo", enf, inicio, fim)
    _escala_fixa(a, org2, "recepcao", "Recepção", "equipe-trabalho", "Hospital Exemplo", rec, inicio, fim)
    _cadastrar(a, org2, {"enfermagem": enf, "recepcao": rec}, 300)

    # 3 · Migração preservadora: a demonstração antiga do escala-geral (public/dados)
    org3 = "demo-condominio-exemplo"
    antigos = os.path.join(RAIZ_REPO, "public", "dados")
    if os.path.exists(os.path.join(antigos, "blocos.json")):
        _org_demo(a, org3, "Condomínio Exemplo", "portaria", "#7c2d12")
        p3 = arm.ler_json(os.path.join(antigos, "pessoas.json"))
        a.criar_escala(org3, "Plantões da portaria", "portaria-igreja", arm.ler_json(os.path.join(antigos, "config.json")),
                       pessoas=p3, blocos=arm.ler_json(os.path.join(antigos, "blocos.json")),
                       lembretes=_ligar(msg.lembretes_padrao("neutro"), "semanal", "vespera"), esc_id="portaria", grupo=GRUPO_FICTICIO)
        _cadastrar(a, org3, {"portaria": [(p["id"], p["nome"]) for p in p3["pessoas"]]}, 500)
    return [o for o in a.ids_orgs() if a.org(o).get("demo")]


def principal(amb):
    a = arm.Armazem(amb["ESCALA_GERAL_DADOS"])
    print(json.dumps({"demonstracao": reiniciar_demonstracao(a)}, ensure_ascii=False))
