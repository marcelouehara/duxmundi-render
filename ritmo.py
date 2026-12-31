"""Modo RITMO (31/12/2026, pedido do Marcelo para o longo do BVAMR): a tela muda a cada ~3,4 s (1o teste com 2 s; ele pediu 3,4).
Imagens: so ilustracao de IA (Cloudflare, cartoon sem rosto); foto real nao ficou boa no BVAMR.

Cada fala (narration, 1 audio do Fish) vem com "beats": pedacos da fala, cada um com UMA imagem.
  {"narration": "...", "beats": [{"fala": "trecho exato da fala", "tipo": "palavra", ...}, ...]}
O tempo de cada beat e proporcional ao tamanho do trecho dentro da fala (o Fish fala num ritmo quase constante).

Regras visuais (referencia do Marcelo):
- uma ideia, uma imagem; imagem literal do que e dito
- nunca o mesmo tipo em sequencia; contraste claro/escuro ("escuro": true nas cenas novas)
- movimento dentro do plano (numero subindo, barra carregando, texto digitando, zoom)
- transicao como estimulo (clarao, borrao, glitch, painel), legenda com a palavra atual em parte das cenas

Tipos novos (rapidos, feitos para 1,5 a 3 s): palavra, contador, barra, icone, seta, lista.
Tipos do motor reaproveitados: foto, documento, jornal, grafico, versus, linha_do_tempo, citacao, titulo, icones, numero.
"""
import json
import os
import subprocess
import urllib.parse
import re
import shutil

import blocos
import geo_hf as g

ESC = "#1b1b1b"          # fundo da cena escura (quadro-negro)
GIZ = "#fffdf7"          # texto na cena escura
NOVOS = ("palavra", "contador", "barra", "icone", "seta", "lista")
TRANS = ["seco", "clarao", "seco", "rabisco", "glitch", "seco", "borrao", "seco", "painel", "rabisco", "seco", "clarao", "glitch", "seco", "borrao", "rabisco"]


def _l(v, n):
    """lista ou valor solto -> lista (o lst do motor descarta texto solto)."""
    return [x for x in (v if isinstance(v, list) else [v]) if x not in (None, "", [])][:n]


def _cores(c, d):
    esc_ = bool(d.get("escuro"))
    return esc_, (GIZ if esc_ else g.TINTA), (g.CORES["rosa"] if esc_ else g.CORES["amarelo"])


def _fundo(c, esc_):
    if esc_:
        u = c.u
        c.back.insert(0, f'<div style="position:absolute;left:{-150*u:.0f}px;top:{-150*u:.0f}px;width:{c.W + 300*u:.0f}px;height:{c.H + 300*u:.0f}px;background:{ESC};'
                         f'background-image:radial-gradient(rgba(255,255,255,0.05) 1px, transparent 1.5px);background-size:{14*u:.0f}px {14*u:.0f}px"></div>')


def _punch(c, el, t=0.0):
    c.js.append(f'tl.fromTo("#{el}", {{ scale: 1.12 }}, {{ scale: 1, duration: 0.5, ease: "expo.out" }}, {t:.2f});')


def t_palavra(c, d):
    """1 a 3 palavras gigantes. efeito: carimbo (bate na tela), digitar (letra a letra com cursor) ou subir (palavra por palavra)."""
    esc_, tx, dest = _cores(c, d)
    _fundo(c, esc_)
    u, W, H = c.u, c.W, c.H
    txt = str(d.get("texto") or g.palavras_fortes(c.narr, 3)).strip()
    sub = str(d.get("sub") or "").strip()
    ef = d.get("efeito") or ("digitar" if len(txt) > 14 else "carimbo")
    fs = g.fit(txt, W - 260 * u, 230 * u, k=0.58, minimo=90 * u)
    e = c.uid("pw")
    y = H / 2 - fs * 0.62 - (40 * u if sub else 0)
    cor_txt = dest if d.get("destaque") else tx
    if ef == "digitar":
        chars = "".join(f'<span id="{e}c{i}" style="opacity:0">{"&nbsp;" if ch == " " else g.esc(ch)}</span>' for i, ch in enumerate(txt))
        c.front.append(f'<div id="{e}" style="position:absolute;left:{130*u:.0f}px;top:{y:.0f}px;width:{W - 260*u:.0f}px;text-align:center;font-family:\'{g.FT}\';'
                       f'font-weight:900;font-size:{fs:.0f}px;line-height:1.1;color:{cor_txt};white-space:nowrap">{chars}'
                       f'<span id="{e}k" style="display:inline-block;width:{fs*0.08:.0f}px;height:{fs*0.9:.0f}px;background:{dest};margin-left:{8*u:.0f}px;vertical-align:-8%"></span></div>')
        passo = min(0.06, max(0.025, (c.d * 0.45) / max(len(txt), 1)))
        for i in range(len(txt)):
            c.js.append(f'tl.set("#{e}c{i}", {{ opacity: 1 }}, {0.08 + i * passo:.2f});')
        c.js.append(f'tl.to("#{e}k", {{ opacity: 0, duration: 0.01, yoyo: true, repeat: {max(1, int(c.d / 0.45))}, repeatDelay: 0.22 }}, 0.1);')
    elif ef == "subir":
        ws = txt.split()
        spans = " ".join(f'<span id="{e}w{i}" style="display:inline-block">{g.esc(w)}</span>' for i, w in enumerate(ws))
        c.front.append(f'<div id="{e}" style="position:absolute;left:{130*u:.0f}px;top:{y:.0f}px;width:{W - 260*u:.0f}px;text-align:center;font-family:\'{g.FT}\';'
                       f'font-weight:900;font-size:{fs:.0f}px;line-height:1.1;color:{cor_txt}">{spans}</div>')
        for i in range(len(ws)):
            c.js.append(f'tl.fromTo("#{e}w{i}", {{ opacity: 0, y: {90*u:.0f} }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)" }}, {0.06 + i * 0.16:.2f});')
    else:  # carimbo
        rot = -4 if g._semente(e) % 2 else 3
        c.front.append(f'<div id="{e}" style="position:absolute;left:{130*u:.0f}px;top:{y:.0f}px;width:{W - 260*u:.0f}px;text-align:center;font-family:\'{g.FT}\';'
                       f'font-weight:900;font-size:{fs:.0f}px;line-height:1.1;color:{cor_txt}">{g.esc(txt)}</div>')
        c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 2.4, rotation: {rot * 3} }}, {{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.28, ease: "power4.in" }}, 0.04);')
        c.js.append(f'tl.fromTo("#{e}", {{ y: 0 }}, {{ y: {8*u:.0f}, duration: 0.06, yoyo: true, repeat: 3 }}, 0.32);')
    if d.get("destaque") is None and not esc_:
        # sublinhado rabiscado embaixo da palavra (marca do caderno)
        es = c.uid("sl")
        larg = min(W - 300 * u, len(txt) * fs * 0.52)
        c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}"><g id="{es}" fill="none" stroke="{g.CORES["vinho"]}" '
                       f'stroke-width="{12*u:.1f}" stroke-linecap="round"><path d="{g.rabisco_linha(W/2 - larg/2, W/2 + larg/2, y + fs * 1.18, g._semente(es), 8*u)}"/></g></svg>')
        c.desenhar(es, 0.45, 0.35)
    if sub:
        es = c.uid("sb")
        fs2 = g.fit(sub, W - 400 * u, 64 * u, k=0.58, minimo=36 * u)
        c.front.append(f'<div id="{es}" style="position:absolute;left:{200*u:.0f}px;top:{y + fs * 1.35:.0f}px;width:{W - 400*u:.0f}px;text-align:center;font-family:\'{g.FT}\';'
                       f'font-weight:800;font-size:{fs2:.0f}px;color:{dest if not esc_ else GIZ};opacity:0.92">{g.esc(sub)}</div>')
        c.anim(es, 0.35, "{ opacity: 0, y: 30 }")
    import caderno as _cd  # elementos de apoio nos cantos (a palavra fica no meio)
    _cd.extras(c, d, ["te", "td", "be", "bd"], n=3 if c.d >= 3.2 else 2)


def _numero(v):
    s = re.sub(r"[^\d,.\-]", "", str(v))
    if not s:
        raise ValueError("contador sem numero")
    dec = 0
    if "," in s:
        a, b = s.rsplit(",", 1)
        s, dec = a.replace(".", "") + "." + b, len(b)
    elif s.count(".") == 1 and len(s.split(".")[1]) != 3:
        dec = len(s.split(".")[1])
    else:
        s = s.replace(".", "")
    return float(s), dec


def t_contador(c, d):
    """numero gigante rolando rapido do 0 (ou "de") ate o valor, com prefixo/sufixo e rotulo."""
    esc_, tx, dest = _cores(c, d)
    _fundo(c, esc_)
    u, W, H = c.u, c.W, c.H
    alvo, dec = _numero(d.get("valor"))
    ini = _numero(d["de"])[0] if d.get("de") not in (None, "") else 0.0
    pre, suf = str(d.get("prefixo") or ""), str(d.get("sufixo") or "")
    if pre and pre[-1].isalpha():
        pre += " "
    if suf and suf[0].isalnum() and not suf.startswith(("º", "ª", "%")):
        suf = " " + suf
    ano = dec == 0 and 1000 <= abs(alvo) <= 2200 and not pre.strip()
    amostra = (f"{pre}{int(alvo)}{suf}" if ano else f"{pre}{alvo:,.{dec}f}{suf}".replace(",", "X").replace(".", ",").replace("X", "."))
    fs = g.fit(amostra, W - 300 * u, 260 * u, k=0.6, minimo=100 * u)
    e = c.uid("ct")
    y = H / 2 - fs * 0.7
    c.front.append(f'<div id="{e}" style="position:absolute;left:{150*u:.0f}px;top:{y:.0f}px;width:{W - 300*u:.0f}px;text-align:center;font-family:\'{g.FT}\';'
                   f'font-weight:900;font-size:{fs:.0f}px;line-height:1.1;color:{dest};font-variant-numeric:tabular-nums">'
                   f'{g.esc(pre)}{"&nbsp;" if pre.endswith(" ") else ""}<span id="{e}n">{g.esc(amostra[len(pre):len(amostra) - len(suf) if suf else None])}</span>{"&nbsp;" if suf.startswith(" ") else ""}{g.esc(suf)}</div>')
    dur = min(1.3, max(0.6, c.d * 0.55))
    c.js.append(f'(() => {{ const o = {{ v: {ini} }}; const el = document.querySelector("#{e}n"); '
                f'const f = (x) => x.toLocaleString("pt-BR", {{ minimumFractionDigits: {dec}, maximumFractionDigits: {dec}, useGrouping: {"false" if ano else "true"} }}); '
                f'tl.fromTo(o, {{ v: {ini} }}, {{ v: {alvo}, duration: {dur:.2f}, ease: "power2.out", onUpdate: () => {{ el.textContent = f(o.v); }} }}, 0.05); }})();')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 0.7 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, 0.02);')
    c.js.append(f'tl.to("#{e}", {{ scale: 1.06, duration: 0.12, yoyo: true, repeat: 1, ease: "power1.inOut" }}, {0.05 + dur:.2f});')
    if d.get("rotulo"):
        es = c.uid("cr")
        fs2 = g.fit(d["rotulo"], W - 400 * u, 64 * u, k=0.58, minimo=34 * u)
        c.front.append(f'<div id="{es}" style="position:absolute;left:{200*u:.0f}px;top:{y + fs * 1.25:.0f}px;width:{W - 400*u:.0f}px;text-align:center;font-family:\'{g.FT}\';'
                       f'font-weight:800;font-size:{fs2:.0f}px;color:{tx};letter-spacing:0.02em">{g.esc(d["rotulo"], True)}</div>')
        c.anim(es, 0.3, "{ opacity: 0, y: 24 }")


def t_barra(c, d):
    """barra carregando (prazo, porcentagem, progresso) com o numero subindo junto."""
    esc_, tx, dest = _cores(c, d)
    _fundo(c, esc_)
    u, W, H = c.u, c.W, c.H
    ate = max(0.0, min(100.0, float(_numero(d.get("ate", 100))[0])))
    de = max(0.0, min(ate, float(_numero(d.get("de", 0))[0])))
    suf = str(d.get("unidade") if d.get("unidade") is not None else "%")
    bw, bh = W - 520 * u, 120 * u
    x0, y0 = (W - bw) / 2, H / 2 - bh / 2 + 30 * u
    e = c.uid("br")
    fill = g.CORES.get(d.get("cor") or "", g.CORES["roxo"])
    rot = d.get("rotulo") or ""
    fs = g.fit(rot, bw, 84 * u, k=0.58, minimo=40 * u)
    c.front.append(f'<div id="{e}r" style="position:absolute;left:{x0:.0f}px;top:{y0 - 150*u:.0f}px;width:{bw:.0f}px;font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;color:{tx}">{g.esc(rot)}</div>')
    c.front.append(f'<div id="{e}" style="position:absolute;left:{x0:.0f}px;top:{y0:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px;border:{9*u:.0f}px solid {tx};border-radius:{24*u:.0f}px;overflow:hidden;background:{"#2a2a2a" if esc_ else g.PAPEL}">'
                   f'<div id="{e}f" style="position:absolute;left:0;top:0;height:100%;width:100%;background:{fill};transform-origin:left center;'
                   f'background-image:repeating-linear-gradient(-45deg, rgba(255,255,255,0.18) 0 {18*u:.0f}px, transparent {18*u:.0f}px {36*u:.0f}px)"></div></div>')
    c.front.append(f'<div id="{e}p" style="position:absolute;left:{x0:.0f}px;top:{y0 + bh + 26*u:.0f}px;width:{bw:.0f}px;text-align:right;font-family:\'{g.FT}\';font-weight:900;font-size:{110*u:.0f}px;color:{dest};font-variant-numeric:tabular-nums"><span id="{e}n">{int(de)}</span>{g.esc(suf)}</div>')
    dur = min(1.6, max(0.8, c.d * 0.6))
    c.anim(f"{e}r", 0.0, "{ opacity: 0, x: -40 }")
    c.js.append(f'tl.fromTo("#{e}f", {{ scaleX: {de / 100:.3f} }}, {{ scaleX: {ate / 100:.3f}, duration: {dur:.2f}, ease: "power1.inOut" }}, 0.2);')
    c.js.append(f'(() => {{ const o = {{ v: {de} }}; const el = document.querySelector("#{e}n"); tl.fromTo(o, {{ v: {de} }}, {{ v: {ate}, duration: {dur:.2f}, ease: "power1.inOut", '
                f'onUpdate: () => {{ el.textContent = Math.round(o.v); }} }}, 0.2); }})();')


def t_icone(c, d):
    """1 icone grande numa bolha que pula na tela + rotulo; com "nomes" (2 ou 3), aparecem em sequencia."""
    esc_, tx, dest = _cores(c, d)
    _fundo(c, esc_)
    u, W, H = c.u, c.W, c.H
    nomes = _l(d.get("nomes") or d.get("nome") or "pergunta", 3)
    rots = _l(d.get("rotulos") or d.get("rotulo") or "", 3)
    n = len(nomes)
    r = (240 if n == 1 else 170 if n == 2 else 140) * u
    cores = [g.CORES["rosa"], g.CORES["azul"], g.CORES["laranja"], g.CORES["verde"], g.CORES["vinho"]]
    k0 = g._semente(c.p) % len(cores)
    e = c.uid("ic")
    corpo = []
    for i, nm in enumerate(nomes):
        x = W / 2 + (i - (n - 1) / 2) * (r * 2.6)
        y = H / 2 - 40 * u
        cf = cores[(k0 + i) % len(cores)]
        ei = f"{e}_{i}"
        rot = rots[i] if i < len(rots) else ""
        corpo.append(f'<g id="{ei}"><circle cx="{x + 10*u:.1f}" cy="{y + 12*u:.1f}" r="{r:.1f}" fill="{"#000" if esc_ else g.TINTA}" opacity="0.2"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{cf}" stroke="{tx if esc_ else g.TINTA}" stroke-width="{8*u:.1f}"/>'
                     f'{g.icone_svg(nm, x, y, r * 1.2, g.TINTA, 2.0)}'
                     + (f'<text x="{x:.1f}" y="{y + r + 80*u:.1f}" text-anchor="middle" font-family="{g.FT}" font-weight="900" font-size="{g.fit(rot, r * 2.6, 64*u, k=0.6):.1f}" fill="{tx}">{g.esc(rot, True)}</text>' if rot else "")
                     + "</g>")
        t = 0.05 + i * min(0.35, c.d / (n + 1.5))
        c.js.append(f'tl.fromTo("#{ei}", {{ opacity: 0, scale: 0.2, rotation: -20, svgOrigin: "{x:.0f} {y:.0f}" }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.42, ease: "back.out(2.2)" }}, {t:.2f});')
        c.js.append(f'tl.to("#{ei}", {{ rotation: 4, duration: 0.5, yoyo: true, repeat: {max(1, int(c.d / 0.5))}, ease: "sine.inOut", svgOrigin: "{x:.0f} {y:.0f}" }}, {t + 0.42:.2f});')
    c.back.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}">{"".join(corpo)}</svg>')


def t_seta(c, d):
    """A -> B: duas caixas e uma seta desenhada entre elas (causa e efeito, antes e depois)."""
    esc_, tx, dest = _cores(c, d)
    _fundo(c, esc_)
    u, W, H = c.u, c.W, c.H
    a, b = str(d.get("de") or "?"), str(d.get("para") or "?")
    bw, bh = 600 * u, 260 * u
    ya = H / 2 - bh / 2
    xa, xb = 150 * u, W - 150 * u - bw
    e = c.uid("st")
    for k, (txt, x, cf) in enumerate([(a, xa, g.PAPEL if not esc_ else "#2a2a2a"), (b, xb, g.CORES["rosa"])]):
        fs = g.fit(txt, bw - 60 * u, 80 * u, k=0.58, minimo=38 * u)
        ct = g.TINTA if (k == 1 or not esc_) else GIZ
        c.front.append(f'<div id="{e}{k}" style="position:absolute;left:{x:.0f}px;top:{ya:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px;display:flex;align-items:center;justify-content:center;'
                       f'text-align:center;padding:{20*u:.0f}px;background:{cf};border:{9*u:.0f}px solid {tx if esc_ else g.TINTA};border-radius:{26*u:.0f}px;box-shadow:{12*u:.0f}px {14*u:.0f}px 0 rgba(0,0,0,0.2);'
                       f'font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.1;color:{ct}">{g.esc(txt)}</div>')
    c.js.append(f'tl.fromTo("#{e}0", {{ opacity: 0, x: {-120*u:.0f} }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }}, 0.03);')
    x1, x2, y = xa + bw + 30 * u, xb - 40 * u, H / 2
    es = c.uid("sa")
    c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}"><g id="{es}" fill="none" stroke="{dest}" stroke-width="{14*u:.1f}" stroke-linecap="round" stroke-linejoin="round">'
                   f'<path d="{g.rabisco_linha(x1, x2, y, g._semente(es), 6*u)}"/><path d="M{x2 - 50*u:.1f} {y - 45*u:.1f} L{x2 + 6*u:.1f} {y:.1f} L{x2 - 50*u:.1f} {y + 45*u:.1f}"/></g></svg>')
    t_s = min(0.45, c.d * 0.22)
    c.desenhar(es, t_s, 0.35)
    c.js.append(f'tl.fromTo("#{e}1", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }}, {t_s + 0.3:.2f});')


def t_lista(c, d):
    """2 a 4 itens que entram um a um, cada um com um check (ou X com "errado": true)."""
    esc_, tx, dest = _cores(c, d)
    _fundo(c, esc_)
    u, W, H = c.u, c.W, c.H
    its = _l(d.get("itens"), 4)
    if not its:
        raise ValueError("lista vazia")
    n = len(its)
    lh = 150 * u
    y0 = H / 2 - n * lh / 2
    e = c.uid("ls")
    tit = d.get("titulo")
    if tit:
        fs = g.fit(tit, W - 400 * u, 80 * u, k=0.58)
        c.front.append(f'<div id="{e}t" style="position:absolute;left:{W/2 - 480*u:.0f}px;top:{y0 - 150*u:.0f}px;font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;color:{dest}">{g.esc(tit, True)}</div>')
        c.anim(f"{e}t", 0.0, "{ opacity: 0, y: -20 }")
    errado = bool(d.get("errado"))
    for i, it in enumerate(its):
        txt = it.get("texto") if isinstance(it, dict) else str(it)
        fs = g.fit(txt, W - 760 * u, 76 * u, k=0.58, minimo=36 * u)
        y = y0 + i * lh
        mk = (f'<path d="M{18*u:.0f} {18*u:.0f} L{62*u:.0f} {62*u:.0f} M{62*u:.0f} {18*u:.0f} L{18*u:.0f} {62*u:.0f}"/>' if errado
              else f'<path d="M{14*u:.0f} {42*u:.0f} L{34*u:.0f} {62*u:.0f} L{68*u:.0f} {16*u:.0f}"/>')
        cm_ = g.CORES["vermelho"] if errado else g.CORES["verde"]
        c.front.append(f'<div id="{e}{i}" style="position:absolute;left:{W/2 - 480*u:.0f}px;top:{y:.0f}px;display:flex;align-items:center;gap:{36*u:.0f}px">'
                       f'<svg width="{80*u:.0f}" height="{80*u:.0f}" style="flex:none;border:{7*u:.0f}px solid {tx};border-radius:{14*u:.0f}px"><g fill="none" stroke="{cm_}" stroke-width="{12*u:.1f}" stroke-linecap="round" stroke-linejoin="round">{mk}</g></svg>'
                       f'<div style="font-family:\'{g.FT}\';font-weight:800;font-size:{fs:.0f}px;color:{tx}">{g.esc(txt)}</div></div>')
        t = 0.1 + i * min(0.4, (c.d - 0.6) / n)
        c.js.append(f'tl.fromTo("#{e}{i}", {{ opacity: 0, x: {80*u:.0f} }}, {{ opacity: 1, x: 0, duration: 0.28, ease: "power3.out" }}, {t:.2f});')


def t_versus_r(c, d):
    """dois cartoes que entram rapido pelos lados + VS carimbado no meio (o versus do motor e lento para 2 s)."""
    esc_, tx, dest = _cores(c, d)
    _fundo(c, esc_)
    u, W, H = c.u, c.W, c.H
    a, b = d.get("a"), d.get("b")
    if not (isinstance(a, dict) and isinstance(b, dict)):
        raise ValueError("versus")
    e = c.uid("vr")
    cw, ch = 620 * u, 560 * u
    corpo = []
    for k, (lado, cf) in enumerate([(a, g.CORES["rosa"]), (b, g.CORES["azul"])]):
        x = W / 2 + (-1 if k == 0 else 1) * (cw / 2 + 90 * u) - cw / 2
        y = H / 2 - ch / 2
        nome = str(lado.get("rotulo") or lado.get("nome") or "")
        fs = g.fit(nome, cw - 60 * u, 70 * u, k=0.58, minimo=36 * u)
        val = str(lado.get("valor") or "")
        ic = g.icone_svg(lado.get("icone") or "pergunta", cw / 2, 190 * u, 230 * u, g.TINTA, 2.0)
        corpo.append(f'<div id="{e}{k}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{cw:.0f}px;height:{ch:.0f}px;background:{cf};border:{10*u:.0f}px solid {g.TINTA};'
                     f'border-radius:{34*u:.0f}px;box-shadow:{14*u:.0f}px {16*u:.0f}px 0 rgba(0,0,0,0.22)">'
                     f'<svg style="position:absolute;left:0;top:0" width="{cw:.0f}" height="{ch:.0f}">{ic}</svg>'
                     f'<div style="position:absolute;left:0;top:{340*u:.0f}px;width:{cw:.0f}px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.05;color:{g.TINTA if k == 0 else "#fff"}">{g.esc(nome)}</div>'
                     + (f'<div style="position:absolute;left:0;top:{440*u:.0f}px;width:{cw:.0f}px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:{60*u:.0f}px;color:{g.TINTA if k == 0 else "#fff"}">{g.esc(val)}</div>' if val else "")
                     + "</div>")
        sx = -1 if k == 0 else 1
        c.js.append(f'tl.fromTo("#{e}{k}", {{ x: {sx * 900 * u:.0f}, rotation: {sx * 8} }}, {{ x: 0, rotation: {sx * -2}, duration: 0.32, ease: "power3.out" }}, {0.04 + k * 0.22:.2f});')
    corpo.append(f'<div id="{e}v" style="position:absolute;left:{W/2 - 110*u:.0f}px;top:{H/2 - 90*u:.0f}px;width:{220*u:.0f}px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:{150*u:.0f}px;color:{g.CORES["vermelho"]};-webkit-text-stroke:{8*u:.0f}px {g.OC if not esc_ else ESC};paint-order:stroke fill">VS</div>')
    c.js.append(f'tl.fromTo("#{e}v", {{ opacity: 0, scale: 2.6, rotation: -15 }}, {{ opacity: 1, scale: 1, rotation: -6, duration: 0.22, ease: "power4.in" }}, 0.5);')
    c.front.extend(corpo)


for _n, _f in {"versus_r": t_versus_r, "palavra": t_palavra, "contador": t_contador, "barra": t_barra, "icone": t_icone, "seta": t_seta, "lista": t_lista}.items():
    g.TIPOS[_n] = _f
g.TIPOS["icone1"] = t_icone
g.ALIAS.update({"versus": "versus_r", "vs": "versus_r", "icone": "icone1", "texto": "palavra", "frase_curta": "palavra", "kinetic": "palavra", "progresso": "barra", "carregando": "barra",
                "contagem": "contador", "checklist": "lista", "causa": "seta", "antes_depois": "seta"})


def legenda_baixo(html, pid, texto, vd, W, H, escuro):
    """legenda com a palavra atual destacada, faixa embaixo (so nos beats com "legenda": true)."""
    ws = [w for w in re.split(r"\s+", str(texto or "").strip()) if w]
    if not ws:
        return html
    u = min(W, H) / 1080
    pesos = [len(re.sub(r"[^\w]", "", w)) + 2 + (4 if re.search(r"[.,;:!?]$", w) else 0) for w in ws]
    tot, acc, ini = sum(pesos), 0.0, []
    for pz in pesos:
        ini.append(round(0.03 + vd * acc / tot, 2))
        acc += pz
    fs = g.fit(" ".join(ws[:6]), W - 400 * u, 62 * u, k=0.6, minimo=40 * u)
    base, hi = ("#ffffff", g.CORES["rosa"]) if escuro else (g.TINTA, g.CORES["vinho"])
    spans = "".join(f'<span id="{pid}-lw{i}" style="color:{base}">{g.esc(w, True)} </span>' for i, w in enumerate(ws))
    caixa = (f'<div id="{pid}-lb" style="position:absolute;left:{200*u:.0f}px;top:{H - 190*u:.0f}px;width:{W - 400*u:.0f}px;text-align:center;font-family:\'{g.FT}\';'
             f'font-weight:900;font-size:{fs:.0f}px;line-height:1.15;-webkit-text-stroke:{8*u:.0f}px {ESC if escuro else g.OC};paint-order:stroke fill" data-layout-allow-overlap>{spans}</div>')
    js = []
    for i in range(len(ws)):
        js.append(f'tl.set("#{pid}-lw{i}", {{ color: "{hi}" }}, {ini[i]});')
        if i + 1 < len(ws):
            js.append(f'tl.set("#{pid}-lw{i}", {{ color: "{base}" }}, {ini[i + 1]});')
    html = html.replace("\n  </div>\n  <script>", f"\n    {caixa}\n  </div>\n  <script>", 1)
    return html.replace("    window.__timelines[", "    " + "\n    ".join(js) + "\n    window.__timelines[", 1)


def transicoes(cortes, total, W, H):
    """cortes: [(t, tipo)]. clarao (flash branco/laranja), borrao (desfoque do que esta embaixo), glitch (faixas RGB tremendo),
    painel (varre a tela, o do motor). "seco" nao entra aqui."""
    u = min(W, H) / 1080
    els, js = [], []
    for k, (t, tp) in enumerate(cortes):
        e = f"rt{k}"
        if tp == "clarao":
            cor = "#ffffff" if k % 2 else g.CORES["laranja"]
            els.append(f'<div id="{e}" style="position:absolute;inset:0;background:{cor};opacity:0"></div>')
            js.append(f'tl.fromTo("#{e}", {{ opacity: 0 }}, {{ opacity: 0.95, duration: 0.06, ease: "none" }}, {t - 0.06:.2f});')
            js.append(f'tl.to("#{e}", {{ opacity: 0, duration: 0.28, ease: "power2.out" }}, {t:.2f});')
        elif tp == "borrao":
            els.append(f'<div id="{e}" style="position:absolute;inset:0;backdrop-filter:blur({38*u:.0f}px);-webkit-backdrop-filter:blur({38*u:.0f}px);opacity:0"></div>')
            js.append(f'tl.fromTo("#{e}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.14, ease: "power1.in" }}, {t - 0.14:.2f});')
            js.append(f'tl.to("#{e}", {{ opacity: 0, duration: 0.22, ease: "power1.out" }}, {t:.2f});')
        elif tp == "glitch":
            fx = []
            for j, (cor, yy, hh) in enumerate([("#ff2a55", 0.18, 0.07), ("#22d3ee", 0.42, 0.05), ("#ffffff", 0.61, 0.03), ("#ff2a55", 0.77, 0.06), ("#22d3ee", 0.08, 0.04)]):
                fx.append(f'<div id="{e}g{j}" style="position:absolute;left:0;top:{H*yy:.0f}px;width:{W}px;height:{H*hh:.0f}px;background:{cor};mix-blend-mode:difference;opacity:0"></div>')
                for q, dx in enumerate([60, -90, 40, -30]):
                    js.append(f'tl.set("#{e}g{j}", {{ opacity: {0.9 if q < 3 else 0}, x: {dx * u * (1 if j % 2 else -1):.0f} }}, {t - 0.12 + q * 0.06 + j * 0.01:.2f});')
            els.append(f'<div id="{e}" style="position:absolute;inset:0">{"".join(fx)}</div>')
        elif tp == "painel":
            hh = H + 60 * u
            els.append(f'<div id="{e}" style="position:absolute;left:0;top:0;width:{W}px;height:{hh:.0f}px;opacity:0" data-layout-allow-overflow>'
                       f'<div style="position:absolute;left:0;bottom:0;width:{W}px;height:{30*u:.0f}px;background:{g.CORES["rosa"]}"></div>'
                       f'<div style="position:absolute;left:0;top:0;width:{W}px;height:{hh - 30*u:.0f}px;background:{g.CORES["azul"]}"></div></div>')
            js.append(f'tl.fromTo("#{e}", {{ y: {-hh:.0f}, opacity: 1 }}, {{ y: 0, opacity: 1, duration: 0.2, ease: "power2.in" }}, {t - 0.2:.2f});')
            js.append(f'tl.to("#{e}", {{ y: {hh:.0f}, duration: 0.24, ease: "power2.out" }}, {t + 0.03:.2f});')
            js.append(f'tl.set("#{e}", {{ opacity: 0 }}, {t + 0.3:.2f});')
    return f"""<template>
  <style>#root {{ position: absolute; inset: 0; overflow: hidden; pointer-events: none; }}</style>
  <div id="root" data-composition-id="trans" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    {"".join(els)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + j for j in js).strip()}
    window.__timelines["trans"] = tl;
  </script>
</template>
"""


def adaptar(b):
    """traduz os campos do prompt do ritmo para os nomes que as cenas do motor usam. Devolve (spec, karaoke)."""
    b = dict(b)
    kar = b.pop("legenda", False) is True
    tp = str(b.get("tipo") or "")
    if tp == "linha_do_tempo" and b.get("eventos") and not b.get("itens"):
        b["itens"] = [{"ano": e.get("ano"), "legenda": e.get("texto") or e.get("legenda")} for e in b["eventos"] if isinstance(e, dict)]
    if tp == "grafico" and b.get("barras") and not b.get("itens"):
        b["itens"] = b["barras"]
    if tp == "versus":
        for k in ("a", "b"):
            if isinstance(b.get(k), dict):
                b[k] = dict(b[k])
                b[k].setdefault("rotulo", b[k].get("nome"))
    if tp == "icones" and b.get("nomes") and not b.get("itens"):
        b["itens"] = [{"icone": n} for n in b["nomes"]]
    return b, kar


def dividir(narr, beats, vd):
    """duracao de cada beat proporcional ao tamanho do trecho; o ultimo vai ate o fim da fala (+0,45 s de respiro)."""
    pesos = [max(6, len(str(b.get("fala") or ""))) for b in beats]
    tot = sum(pesos)
    ds = [vd * p / tot for p in pesos]
    ds[-1] += 0.45
    # nada abaixo de 1 s: junta com o vizinho
    return [round(x, 2) for x in ds]


INI_FALA = {}


def montar(pasta, falas, duracoes, W=1920, H=1080, audio_pat="assets/audio/f{i:02d}.mp3", fontes=None, so_ia=True, max_ia=40):
    """falas: [{"narration", "beats": [...]}]; duracoes: s de voz por fala. Devolve (total, tipos, n_cortes)."""
    os.makedirs(f"{pasta}/compositions", exist_ok=True)
    g.PASTA[0] = pasta
    plano = []  # (i_fala, beat, dur)
    for i, (f, vd) in enumerate(zip(falas, duracoes)):
        bs = [b for b in (f.get("beats") or []) if isinstance(b, dict)] or [f.get("cena") or {"tipo": "palavra"}]
        for b, dd in zip(bs, dividir(f.get("narration", ""), bs, vd)):
            plano.append((i, b, dd))
    caderno.USADOS.clear()
    caderno.GRANDES.clear()
    try:  # desenhos dos layouts de montagem (caderno.py): traco simples, cor chapada, objeto sozinho no branco
        import imagens
        from concurrent.futures import ThreadPoolExecutor
        os.makedirs(f"{pasta}/assets/img", exist_ok=True)
        banco = imagens.Banco([], g.LG)
        pedidos = []
        for k, (_, b, _) in enumerate(plano):
            b.setdefault("extras", False)  # 31/12: sem icones de enfeite (a referencia tem pouca coisa e grande)
            if b.get("tipo") in caderno.COM_DESENHO + lousa.COM_DESENHO and (b.get("desenho") or b.get("objeto")):
                pedidos.append((f"{k}", b))
            if b.get("tipo") == "colunas":
                for j, ld in enumerate([b.get("a"), b.get("b")]):
                    if isinstance(ld, dict) and (ld.get("desenho") or ld.get("objeto")):
                        pedidos.append((f"{k}{'ab'[j]}", ld))

        objs = json.load(open(f"{g.AQUI}/geo/objetos3d.json"))  # objetos 3D do Fluent Emoji (MIT): principal, sem cota

        def _obj3d(k, b):
            nome = str(b.get("objeto") or "").strip()
            cam = objs.get(nome) or objs.get(nome.lower())
            if not cam:
                return False
            rel = f"assets/img/o{k}.png"
            url = "https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/" + urllib.parse.quote(cam)
            r = subprocess.run(["curl", "-4", "-sL", "--max-time", "60", "-o", f"{pasta}/{rel}", url])
            if r.returncode == 0 and os.path.exists(f"{pasta}/{rel}") and os.path.getsize(f"{pasta}/{rel}") > 2000:
                b["_img"], b["_3d"] = rel, True
                return True
            return False

        def _des(kb):
            k, b = kb
            if _obj3d(k, b):
                return
            if not b.get("desenho"):
                return
            rel = f"assets/img/d{k}.png"
            prov = os.environ.get("DESENHO_PROVISORIO")  # so teste local sem cota: copia um desenho de uma pasta
            if prov and os.path.isdir(prov):
                fs_ = sorted(f for f in os.listdir(prov) if f.endswith(".png"))
                if fs_:
                    shutil.copy(f"{prov}/{fs_[g._semente(k) % len(fs_)]}", f"{pasta}/{rel}")
                    b["_img"] = rel
                    return
            if banco.desenho(b["desenho"], f"{pasta}/{rel}", caderno.ESTILO, w=1024, h=1024, max_ia=max_ia):
                b["_img"] = rel
                tmp = f"{pasta}/{rel}.a.png"  # tira o fundo branco (o multiply nao vale dentro da cena isolada)
                r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{pasta}/{rel}", "-vf", "format=rgba,colorkey=0xFFFFFF:0.10:0.06", tmp])
                if r.returncode == 0 and os.path.exists(tmp):
                    os.replace(tmp, f"{pasta}/{rel}")
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(_des, pedidos))
        print(f"imagens: {sum(1 for _, b in pedidos if b.get('_3d'))} objetos 3D + {sum(1 for _, b in pedidos if b.get('_img') and not b.get('_3d'))} desenhos IA de {len(pedidos)}", flush=True)
    except Exception as e:  # noqa: BLE001
        print("desenhos falharam:", e, flush=True)
    try:
        import imagens
        imagens.preparar([{"narration": b.get("fala", ""), "cena": b} for _, b, _ in plano], pasta, g.LG, g.ESTILO_IA, vertical=H > W, fontes=fontes, so_ia=so_ia, max_ia=max_ia)
    except Exception as e:  # noqa: BLE001
        print("imagens: preparo falhou:", e, flush=True)
    t, hosts, audios, tipos, cortes, assets = 0.0, [], [], [], [], set()
    ini_fala = INI_FALA  # inicio de cada fala em s (o longo.py usa para os capitulos)
    ini_fala.clear()
    for k, (i, b, dd) in enumerate(plano):
        if i not in ini_fala:
            ini_fala[i] = t
        pid = f"b{k}"
        fala = str(b.get("fala") or falas[i].get("narration", ""))
        vd = max(0.6, dd - 0.05)
        b, kar = adaptar(b)
        tipo = None
        if str(b.get("tipo")) in blocos.TIPOS:
            try:
                h, tipo = blocos.montar(pid, b, dd, pasta), str(b["tipo"])
                kar = False
            except Exception as e:  # noqa: BLE001
                print(f"bloco {pid} ({b.get('tipo')}) falhou: {e}; usando palavra", flush=True)
                b = {"tipo": "palavra", "texto": b.get("texto") or b.get("depois") or b.get("circulado") or g.palavras_fortes(fala, 3), "escuro": b.get("escuro")}
        if tipo is None:
            h, tipo, _ = g.montar_cena(pid, b, fala, vd, W, H, None, assets, False)
        d_real = round(dd, 2)
        if kar:
            h = legenda_baixo(h, pid, fala, vd, W, H, bool(b.get("escuro")))
        if k > 0:
            cortes.append((t, TRANS[k % len(TRANS)] if tipo not in ("mapa", "mundo") else "seco"))
        tipos.append(tipo)
        open(f"{pasta}/compositions/{pid}.html", "w").write(h)
        hosts.append(f'<div id="{pid}" data-composition-id="{pid}" data-composition-src="compositions/{pid}.html" data-start="{t:.2f}" data-duration="{d_real}" '
                     f'data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
        t = round(t + d_real, 2)
    for i in range(len(falas)):
        audios.append(f'<audio id="voz{i}" src="{audio_pat.format(i=i)}" data-start="{ini_fala[i]:.2f}" data-duration="{duracoes[i]:.2f}" data-track-index="3"></audio>')
    os.makedirs(f"{pasta}/assets/bandeiras", exist_ok=True)
    for a in assets:
        shutil.copy(f"{g.AQUI}/geo/bandeiras/{a}.svg", f"{pasta}/assets/bandeiras/{a}.svg")
    for k, (x, tp) in enumerate(cortes):  # rabisco e um bloco proprio (1,2 s, cobre a tela no meio)
        if tp == "rabisco":
            rid = f"rb{k}"
            cor = [g.CORES["rosa"], g.CORES["azul"], g.CORES["vinho"], g.CORES["verde"]][k % 4]
            open(f"{pasta}/compositions/{rid}.html", "w").write(blocos.transicao_rabisco(rid, pasta, cor))
            hosts.append(f'<div id="{rid}h" data-composition-id="{rid}" data-composition-src="compositions/{rid}.html" data-start="{max(0, x - 0.6):.2f}" data-duration="1.2" '
                         f'data-track-index="4" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:6"></div>')
    efeitos = [(x, tp) for x, tp in cortes if tp not in ("seco", "rabisco")]
    if efeitos:
        open(f"{pasta}/compositions/trans.html", "w").write(transicoes(efeitos, t, W, H))
        hosts.append(f'<div id="trans" data-composition-id="trans" data-composition-src="compositions/trans.html" data-start="0" data-duration="{t}" data-track-index="2" '
                     f'data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:5"></div>')
    raiz = g.raiz_html(t, hosts, audios, W, H)
    for arq in ("rough.js", "rabisco.js"):  # traco a mao (lousa.py)
        shutil.copy(f"{blocos.DIR}/{arq}", f"{pasta}/assets/{arq}")
    gs = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'
    raiz = raiz.replace(gs, gs + '\n    <script src="assets/rough.js"></script>\n    <script src="assets/rabisco.js"></script>', 1)
    open(f"{pasta}/index.html", "w").write(raiz)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}},
              open(f"{pasta}/hyperframes.json", "w"))
    return t, tipos, len(cortes)


import caderno  # noqa: E402  (layouts de montagem; registra objeto_texto, comparar, numero, lista, pergunta, grifo, seta_causa)
import lousa  # noqa: E402,F401  (gramatica da referencia: img_texto, colunas, gigante, carimbo)
