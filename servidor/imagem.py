"""Imagem PNG da escala de um mês, para o grupo do WhatsApp (SOL-20261229-83).

Gerada no servidor (o envio mensal é agendado, não há navegador aberto). Pillow; fonte DejaVu quando
existe (VPS), senão a fonte embutida do Pillow. Largura 1080 px, como a divulgação dos porteiros
(escala-porteiros scripts/vps/divulgacao.py, 5b19a0c).
"""
import datetime as dt
import io
import os

from PIL import Image, ImageDraw, ImageFont

DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
ROTULO = {"MANHA": "Manhã", "TARDE": "Tarde", "NOITE": "Noite"}
FONTES = ("/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf", "C:/Windows/Fonts/arial{}.ttf")


def _fonte(tamanho, negrito=False):
    for modelo in FONTES:
        caminho = modelo.format("-Bold" if negrito and "dejavu" in modelo else ("bd" if negrito else ""))
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default(size=tamanho)


def _cor(hexa, padrao=(30, 58, 95)):
    try:
        h = hexa.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except (AttributeError, ValueError):
        return padrao


def _rotulo(t):
    r = t.get("rotulo") or ROTULO.get(t.get("tipo"), t.get("tipo") or "")
    r = r.lower() if r.isupper() else r
    hora = t.get("horaInicio")
    return (r[:1].upper() + r[1:]) + (f" {hora}" + (f"–{t['horaFim']}" if t.get("horaFim") else "") if hora else "")


def renderizar_mes(titulo, subtitulo, mes_texto, turnos, nomes, cor="#1e3a5f"):
    largura, margem, linha_h = 1080, 48, 64
    linhas = [t for t in turnos if not t.get("santaCeia")]
    altura = 260 + max(1, len(linhas)) * linha_h + 90
    img = Image.new("RGB", (largura, altura), (248, 250, 252))
    d = ImageDraw.Draw(img)
    principal = _cor(cor)
    d.rectangle([0, 0, largura, 200], fill=principal)
    d.text((margem, 40), titulo[:48], font=_fonte(46, True), fill=(255, 255, 255))
    d.text((margem, 104), f"{subtitulo[:40]} · {mes_texto}", font=_fonte(32), fill=(226, 232, 240))
    y = 230
    f_dia, f_txt = _fonte(28, True), _fonte(28)
    if not linhas:
        d.text((margem, y), "Nenhum turno neste mês.", font=f_txt, fill=(71, 85, 105))
    for i, t in enumerate(linhas):
        if i % 2 == 0:
            d.rectangle([margem - 16, y - 10, largura - margem + 16, y + linha_h - 14], fill=(241, 245, 249))
        data = dt.date.fromisoformat(t["data"])
        d.text((margem, y), f"{DIAS[data.weekday()]} {data.strftime('%d/%m')}", font=f_dia, fill=principal)
        d.text((margem + 190, y), _rotulo(t)[:22], font=f_txt, fill=(51, 65, 85))
        pessoas = ", ".join(nomes.get(p, p) for p in t.get("pessoas", [])) or "—"
        d.text((margem + 470, y), pessoas[:42], font=f_txt, fill=(15, 23, 42))
        y += linha_h
    d.text((margem, altura - 60), "Gerado pelo escala-geral", font=_fonte(22), fill=(148, 163, 184))
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()
