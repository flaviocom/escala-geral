"""Modelos prontos de escala (SOL-20261229-83): o ponto de partida de "criar escala" na tela.

Cada modelo devolve a `config.json` no formato do domínio (src/dominio/tipos.ts, `Configuracao`) e o
pacote de mensagens. Tudo é editável depois pela tela — nomes, funções, dias, horários exatos
(inclusive virando a meia-noite), quantidade de pessoas por turno e as regras de distribuição.
"""
import copy

import mensagens as msg


def _r(dia, turno, inicio=None, fim=None, capacidade=None, rotulo=None, ocorrencia=None):
    r = {"diaSemana": dia, "turnos": [turno]}
    if inicio:
        r["horaInicio"] = inicio
    if fim:
        r["horaFim"] = fim
    if capacidade:
        r["capacidade"] = capacidade
    if rotulo:
        r["rotulo"] = rotulo
    if ocorrencia:
        r["somenteOcorrencia"] = ocorrencia
    return r


MODELOS = {
    "portaria-igreja": {
        "nome": "Portaria de igreja", "descricao": "Domingo manhã e noite, quarta e sábado à noite, ensaio no 1º sábado.",
        "pessoa": ("Porteiro", "porteiros"), "pacote": "igreja", "capacidade": 3,
        "regras": [_r(0, "MANHA", "09:00", "11:30"), _r(0, "NOITE", "18:00", "20:30"), _r(3, "NOITE", "19:30", "21:30"),
                   _r(6, "NOITE", "19:30", "21:30"), _r(6, "TARDE", "15:00", "17:00", rotulo="ENSAIO", ocorrencia=1)],
    },
    "som-igreja": {
        "nome": "Equipe de som", "descricao": "Operadores de som nos cultos de domingo e quarta.",
        "pessoa": ("Operador de som", "operadores de som"), "pacote": "igreja", "capacidade": 2,
        "regras": [_r(0, "MANHA", "08:30", "12:00"), _r(0, "NOITE", "17:30", "21:00"), _r(3, "NOITE", "19:00", "21:30", 1)],
    },
    "plantao-24h": {
        "nome": "Plantão 24 horas", "descricao": "Dia (07h–19h) e noite (19h–07h, virando a meia-noite), todos os dias.",
        "pessoa": ("Plantonista", "plantonistas"), "pacote": "neutro", "capacidade": 2,
        "regras": [r for d in range(7) for r in (_r(d, "MANHA", "07:00", "19:00", rotulo="Dia"),
                                                  _r(d, "NOITE", "19:00", "07:00", rotulo="Noite"))],
    },
    "equipe-trabalho": {
        "nome": "Equipe de trabalho", "descricao": "Dois turnos de segunda a sexta (08h–14h e 14h–20h).",
        "pessoa": ("Colaborador", "colaboradores"), "pacote": "neutro", "capacidade": 2,
        "regras": [r for d in range(1, 6) for r in (_r(d, "MANHA", "08:00", "14:00"), _r(d, "TARDE", "14:00", "20:00"))],
    },
    "eventos": {
        "nome": "Eventos de fim de semana", "descricao": "Sábado à tarde e domingo à noite, equipes maiores.",
        "pessoa": ("Voluntário", "voluntários"), "pacote": "neutro", "capacidade": 4,
        "regras": [_r(6, "TARDE", "14:00", "22:00"), _r(0, "NOITE", "18:00", "23:30")],
    },
    "vazio": {
        "nome": "Começar do zero", "descricao": "Sem dias nem turnos: monte tudo pela tela.",
        "pessoa": ("Pessoa", "pessoas"), "pacote": "neutro", "capacidade": 1, "regras": [],
    },
}


def catalogo():
    return [{"id": k, "nome": v["nome"], "descricao": v["descricao"], "pacote": v["pacote"]} for k, v in MODELOS.items()]


def config_do_modelo(modelo_id, titulo, subtitulo=""):
    m = MODELOS.get(modelo_id)
    if not m:
        raise KeyError(modelo_id)
    return {"versao": 1, "capacidadePadrao": m["capacidade"], "malhaPadrao": {"regras": copy.deepcopy(m["regras"])},
            "eventosSemEscala": [],
            "identidade": {"titulo": titulo, "subtitulo": subtitulo or m["nome"], "logo": "",
                           "pessoa": {"singular": m["pessoa"][0], "plural": m["pessoa"][1]}}}


def lembretes_do_modelo(modelo_id, pacote=None):
    return msg.lembretes_padrao(pacote or MODELOS[modelo_id]["pacote"])
