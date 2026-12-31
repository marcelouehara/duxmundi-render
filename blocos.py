"""Blocos da biblioteca do HyperFrames (registry, MIT) adaptados ao modo ritmo (31/12/2026, pedido do Marcelo: mais variedade de motion).

Cada uso gera uma COPIA do bloco com ids unicos (o mesmo bloco pode aparecer varias vezes no video),
o texto do beat, a duracao do beat e as cores/fonte da marca. Arquivos originais em blocos/*.html, fontes em blocos/fonts.

Tipos de beat:
  marcador   {"texto", "destaque" (palavra da frase), "estilo": highlight|circle|underline|scribble}   (marker-highlight)
  troca      {"antes", "depois", "sublinhar"?}   frase A some e entra a frase B   (line-swap)
  construir  {"texto"}   palavras entram empurrando a frase   (kinetic-center-build)
  cartao     {"topo", "circulado", "resto"?, "itens": [{"rotulo", "valor"}] x3}   cartao de caderno com checklist   (marker-checklist-card)
  balao      {"texto"}   balao de fala desenhado   (hw-text-cloud)
  manuscrito {"texto"}   titulo escrito a mao com grifo   (hw-title)
Transicao: rabisco (hw-scribble-transition), montada por transicao_rabisco().
"""
import json
import os
import re
import shutil

import geo_hf as g

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(AQUI, "blocos")
TIPOS = ("marcador", "troca", "construir", "cartao", "balao", "manuscrito")
ARQ = {"marcador": "marker-highlight", "troca": "line-swap", "construir": "kinetic-center-build", "cartao": "marker-checklist-card",
       "balao": "hw-text-cloud", "manuscrito": "hw-title"}
PREFIXO = {"hw-title": "hw-t-", "hw-text-cloud": "hw-tc-", "hw-scribble-transition": "hw-st-", "marker-checklist-card": "mcc-", "kinetic-center-build": "kcb-"}


def _fontes(pasta):
    os.makedirs(f"{pasta}/assets/fonts", exist_ok=True)
    for f in os.listdir(f"{DIR}/fonts"):
        if not os.path.exists(f"{pasta}/assets/fonts/{f}"):
            shutil.copy(f"{DIR}/fonts/{f}", f"{pasta}/assets/fonts/{f}")


def _ids(s, nome, pid):
    """troca o id do bloco e os ids internos por ids unicos deste beat."""
    if nome in PREFIXO:
        s = s.replace(PREFIXO[nome], f"{pid}-{PREFIXO[nome]}")
    return s.replace(f'"{nome}"', f'"{pid}"').replace(f"'{nome}'", f"'{pid}'").replace(f"{nome}-clip", f"{pid}-clip")


def _fundo(escuro):
    return f"background:{'#1b1b1b' if escuro else g.OC};" + ("" if escuro else g.fundo_css(1).split(";", 1)[1] + ";")


def _componente(nome, pid, dur, valores, escuro):
    """componentes com <template> e data-composition-variables: valores entram por cima do getVariables()."""
    s = open(f"{DIR}/{nome}.html").read()
    s = _ids(s, nome, pid)
    s = re.sub(r'data-duration="[\d.]+"', f'data-duration="{dur:.2f}"', s)
    s = re.sub(r'data-composition-duration="[\d.]+"', f'data-composition-duration="{dur:.2f}"', s)
    s = s.replace("window.__hyperframes.getVariables()", f"Object.assign({{}}, window.__hyperframes.getVariables(), {json.dumps(valores, ensure_ascii=False)})")
    fg = "#fffdf7" if escuro else g.TINTA
    s = (s.replace("var(--bg, #0b0c0e)", "transparent").replace("var(--bg, transparent)", "transparent")
          .replace("var(--fg, #f8fafc)", fg).replace("var(--color, #171717)", fg)
          .replace("var(--font-display, Inter, system-ui, sans-serif)", f"'{g.FT}', sans-serif")
          .replace("var(--font-display, Geist, system-ui, sans-serif)", f"'{g.FT}', sans-serif")
          .replace("var(--brand, #71f5a7)", g.CORES["rosa"]).replace("var(--accent, #61a8ff)", g.CORES["azul"])
          .replace("var(--accent-2, #c5a3ff)", g.CORES["vinho"]))
    s = s.replace(f'<div id="root" data-composition-id="{pid}"', f'<div id="root" style="position:absolute;inset:0;{_fundo(escuro)}" data-composition-id="{pid}"', 1)
    return s


def _bloco(nome, pid, dur, config, escuro):
    """blocos de documento inteiro (familia hw) com var CONFIG / var DUR."""
    s = open(f"{DIR}/{nome}.html").read()
    s = _ids(s, nome, pid)
    s = re.sub(r'data-duration="[\d.]+"', f'data-duration="{dur:.2f}"', s)
    s = re.sub(r"var DUR = [\d.]+;", f"Object.assign(CONFIG, {json.dumps(config, ensure_ascii=False)});\n        var DUR = {dur:.2f};", s, count=1)
    s = s.replace("background: transparent; /* overlays footage or a board */", _fundo(escuro))
    s = s.replace("background: transparent; /* overlays footage */", _fundo(escuro))
    return s


def montar(pid, b, dur, pasta):
    """devolve o html da composicao do beat (ou levanta erro: o ritmo cai no tipo reserva)."""
    tp = b["tipo"]
    nome = ARQ[tp]
    esc_ = bool(b.get("escuro"))
    _fontes(pasta)
    if tp == "marcador":
        txt = str(b.get("texto") or "").strip()
        if not txt:
            raise ValueError("marcador sem texto")
        return _componente(nome, pid, dur, {"text": txt, "emphasis_word": str(b.get("destaque") or txt.split()[-1]),
                                            "style": b.get("estilo") if b.get("estilo") in ("highlight", "circle", "underline", "scribble") else "highlight",
                                            "draw_at": round(min(0.7, dur * 0.25), 2), "accent": "green", "exit": "none"}, esc_)
    if tp == "troca":
        a, d = str(b.get("antes") or "").strip(), str(b.get("depois") or "").strip()
        if not (a and d):
            raise ValueError("troca sem as duas frases")
        return _componente(nome, pid, dur, {"line_a": a, "line_b": d, "swap_at": round(dur * 0.45, 2),
                                            "underline_word": str(b.get("sublinhar") or d.split()[-1]), "accent": "blue", "exit": "none"}, esc_)
    if tp == "construir":
        txt = str(b.get("texto") or "").strip()
        if not txt:
            raise ValueError("construir sem texto")
        fs = 120 if len(txt) < 22 else 96 if len(txt) < 34 else 76
        return _componente(nome, pid, dur, {"text": txt, "font_size": fs, "entry_offset": 120, "font_weight": "800"}, esc_)
    if tp == "cartao":
        its = [x for x in (b.get("itens") or []) if isinstance(x, dict)][:3]
        while len(its) < 3:
            its.append({"rotulo": "", "valor": ""})
        v = {"top": str(b.get("topo") or "").upper(), "mid": "", "circled": str(b.get("circulado") or "").upper(), "rest": str(b.get("resto") or "").upper()}
        for k, it in enumerate(its, 1):
            v[f"l{k}"], v[f"v{k}"] = str(it.get("rotulo") or "").upper(), str(it.get("valor") or "").upper()
        if not v["circled"]:
            raise ValueError("cartao sem palavra circulada")
        return _componente(nome, pid, dur, v, esc_)
    if tp == "balao":
        txt = str(b.get("texto") or "").strip()
        if not txt:
            raise ValueError("balao sem texto")
        fs = 104 if len(txt) < 24 else 86 if len(txt) < 40 else 70
        return _bloco(nome, pid, dur, {"text": txt, "x": 380, "y": 170, "w": 1160, "h": 600, "fontSize": fs, "typeCharDelay": min(0.03, dur * 0.3 / max(len(txt), 1))}, esc_)
    if tp == "manuscrito":
        txt = str(b.get("texto") or "").strip()
        if not txt:
            raise ValueError("manuscrito sem texto")
        fs = 150 if len(txt) < 16 else 120 if len(txt) < 26 else 92
        return _bloco(nome, pid, dur, {"text": txt, "fontSize": fs, "scheme": "chalk" if esc_ else "ink",
                                       "sweep": {"enabled": True, "start": round(dur * 0.2, 2), "end": round(dur * 0.75, 2)}}, esc_)
    raise ValueError(tp)


def transicao_rabisco(pid, pasta, cor):
    """faixas de rabisco cobrindo a tela (2,2 s, cobre no meio): o corte acontece em data-start + 1,1."""
    _fontes(pasta)
    s = open(f"{DIR}/hw-scribble-transition.html").read()
    s = _ids(s, "hw-scribble-transition", pid)
    s = s.replace("color: null,", f'color: "{cor}",', 1)
    # versao rapida (1,2 s): a original cobre a tela por 1 s, demais para cena de 3,4 s
    for a, z in [('data-duration="2.2"', 'data-duration="1.2"'), ("DUR = 2.2", "DUR = 1.2"),
                 ('duration: 0.55, ease: "power2.in" }, 0.04 * i', 'duration: 0.3, ease: "power2.in" }, 0.022 * i'),
                 ('duration: 0.12, ease: "none" }, 0.8)', 'duration: 0.08, ease: "none" }, 0.44)'),
                 ('duration: 0.15, ease: "none" }, 1.42)', 'duration: 0.1, ease: "none" }, 0.72)'),
                 ('duration: 0.5, ease: "power2.out" },\n            1.42 + 0.035 * i', 'duration: 0.28, ease: "power2.out" },\n            0.72 + 0.02 * i'),
                 ('{ visibility: "hidden" }, 2.17)', '{ visibility: "hidden" }, 1.18)')]:
        assert a in s, a
        s = s.replace(a, z)
    return s
