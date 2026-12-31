"""Cenas de MONTAGEM no caderno (31/12/2026, BVAMR longo, aprovado em quadro parado pelo Marcelo).

Referencia: a tela vai se montando (algo novo a cada ~1 s) em vez de so trocar; objeto grande de um lado e texto grande do outro,
etiqueta inclinada, cartoes, raios girando atras. Desenho SIMPLES (traco preto grosso, cor chapada, sem rosto), fundo de caderno.
Cada layout registra um tipo no motor (g.TIPOS). Os tempos de cada pedaco seguem "gatilho" (palavra da fala) ou caem
espalhados pela cena. O desenho do beat vem em spec["_img"] (ritmo.py gera antes, no Cloudflare).

Layouts: objeto_texto, comparar, numero, lista, pergunta, grifo, seta.
"""
import collections
import random

import geo_hf as g

TINTA, PAPEL = "#1b1b1b", "#fffdf7"
ESC = "#1b1b1b"
COR = {"amarelo": "#ffb703", "azul": "#2b6cd4", "vermelho": "#e63946", "verde": "#2a9d5c", "laranja": "#f4842d", "rosa": "#ff8fab"}
USADOS = collections.Counter()  # icones ja usados nos cantos (ritmo.montar zera); evita repetir
GRANDES = set()  # icones ja usados grandes no video
TAGS = [("amarelo", TINTA), ("azul", "#fff"), ("vermelho", "#fff"), ("verde", "#fff"), ("laranja", TINTA)]


def _rnd(c):
    return random.Random(g._semente(c.p))


def _tempos(c, n, d, ini=0.15, gats=None):
    """n momentos de entrada: gatilho (palavra da fala) quando houver, senao espalhados (~1 s de distancia)."""
    fim = max(ini + 0.3, c.d - 0.9)
    base = [round(ini + (fim - ini) * k / max(n - 1, 1), 2) if n > 1 else ini for k in range(n)]
    gats = gats or [None] * n
    out, prev = [], -1
    for k, (b, gt) in enumerate(zip(base, gats)):
        t = c.T(gt, b) if gt else b
        t = max(t, prev + 0.35)
        out.append(round(min(t, c.d - 0.5), 2))
        prev = out[-1]
    return out


def _escuro(c, d):
    if d.get("escuro"):
        u = c.u
        c.back.insert(0, f'<div style="position:absolute;left:{-150*u:.0f}px;top:{-150*u:.0f}px;width:{c.W + 300*u:.0f}px;height:{c.H + 300*u:.0f}px;background:{ESC};'
                         f'background-image:radial-gradient(rgba(255,255,255,0.06) 1.5px, transparent 2px);background-size:16px 16px"></div>')
        return PAPEL
    return TINTA


def sol(c, x, y, cor="amarelo", t=0.0):
    e = c.uid("sol")
    rgba = {"amarelo": "255,183,3,0.30", "azul": "43,108,212,0.17", "vermelho": "230,57,70,0.16", "verde": "42,157,92,0.17", "laranja": "244,132,45,0.22"}[cor]
    c.back.append(f'<div id="{e}" style="position:absolute;left:{x - 750:.0f}px;top:{y - 750:.0f}px;width:1500px;height:1500px;border-radius:50%;'
                  f'background:repeating-conic-gradient(rgba({rgba}) 0 7deg, transparent 7deg 15deg);'
                  f'-webkit-mask:radial-gradient(circle,#000 28%,transparent 66%);mask:radial-gradient(circle,#000 28%,transparent 66%)"></div>')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "power2.out" }}, {t:.2f});')
    c.js.append(f'tl.fromTo("#{e}", {{ rotation: 0 }}, {{ rotation: {18 + c.d * 6:.0f}, duration: {c.d:.2f}, ease: "none" }}, 0);')



def caber(txt, w, h, fsmax, k=0.76, lh=1.08, minimo=40):
    """maior fonte em que o texto, quebrado por palavras, cabe em w x h (Nunito 900 maiusculo ~0,76 em por letra)."""
    pal = str(txt or "").split()
    fs = fsmax
    while fs > minimo:
        linhas, cur = 1, 0.0
        ok = True
        for p in pal:
            lp = len(p) * fs * k
            if lp > w:
                ok = False
                break
            add = lp if cur == 0 else cur + fs * k * 0.5 + lp
            if add > w:
                linhas, cur = linhas + 1, lp
            else:
                cur = add
        if ok and linhas * fs * lh <= h:
            return fs
        fs -= 4
    return minimo


def n_linhas(txt, w, fs, k=0.76):
    linhas, cur = 1, 0.0
    for p in str(txt or "").split():
        lp = len(p) * fs * k
        add = lp if cur == 0 else cur + fs * k * 0.5 + lp
        if add > w and cur:
            linhas, cur = linhas + 1, lp
        else:
            cur = add
    return linhas

def _na_fala(narr, db):
    """icones cujo nome aparece como PALAVRA inteira na fala."""
    pal = set(g.norm(narr).replace(",", " ").replace(".", " ").replace("?", " ").split())
    return [k for k in db if len(k) > 3 and all(p in pal for p in k.split("_"))]


def _icone_grande(d, narr):
    """icone para desenhar grande quando falta o desenho de IA (sem repetir no video), ou None."""
    if not d.get("desenho"):
        return None
    db = g.icones_db()
    ics = [g.norm(str(i)).replace(" ", "_") for i in (d.get("icones") or []) if isinstance(i, str)]
    livres = [i for i in ics if i in db and i not in GRANDES] or [k for k in _na_fala(narr, db) if k not in GRANDES]
    return livres[0] if livres else None


def _tem(d, narr=""):
    """a cena tem objeto grande: desenho de IA ou um icone livre para desenhar grande."""
    return bool(d.get("_img")) or bool(_icone_grande(d, narr))


def objeto(c, spec, x, y, w, t, rot=None):
    """desenho do beat (fundo branco some no caderno com multiply), com sombra; entra pulando e fica flutuando."""
    img = spec.get("_img")
    if not img:  # sem desenho de IA (cota): icone vetorial grande no lugar, a tela nunca fica vazia
        grande = _icone_grande(spec, c.narr)
        if not grande:
            return False
        ics = [g.norm(str(i)).replace(" ", "_") for i in (spec.get("icones") or []) if isinstance(i, str)]
        GRANDES.add(grande)
        USADOS[grande] += 2  # e nao aparece mais no canto
        spec["_icone_grande"] = grande
        spec["icones"] = [i for i in ics if i != grande]
        adesivo(c, ics[0], x + w / 2, y + w / 2, t, s=w * 0.78, escuro=bool(spec.get("escuro")), sw=1.7)
        spec.setdefault("_ocupa", []).extend(k for k, (cx_, cy_) in CANTOS.items()
                                             if abs(cx_ - (x + w / 2)) < w * 0.39 + 85 and abs(cy_ - (y + w / 2)) < w * 0.39 + 85)
        return True
    e = c.uid("ob")
    oc = spec.setdefault("_ocupa", [])  # cantos que o desenho cobre (os elementos de apoio fogem deles)
    for k, (cx_, cy_) in CANTOS.items():
        if cx_ + 85 > x + w * 0.08 and cx_ - 85 < x + w * 0.92 and cy_ + 85 > y + w * 0.04 and cy_ - 85 < y + w * 1.0:
            oc.append(k)
    rot = rot if rot is not None else _rnd(c).choice([-7, -4, 4, 6])
    c.back.append(f'<div id="{e}s" style="position:absolute;left:{x + w*0.18:.0f}px;top:{y + w*0.95:.0f}px;width:{w*0.64:.0f}px;height:{w*0.09:.0f}px;border-radius:50%;background:rgba(27,27,27,0.15);filter:blur(6px)"></div>')
    if spec.get("escuro"):  # traco preto some no fundo escuro: o desenho ganha um disco de papel atras
        c.back.append(f'<div id="{e}d" style="position:absolute;left:{x + w*0.06:.0f}px;top:{y + w*0.06:.0f}px;width:{w*0.88:.0f}px;height:{w*0.88:.0f}px;border-radius:50%;background:{PAPEL};border:8px solid {TINTA}"></div>')
        c.js.append(f'tl.fromTo("#{e}d", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.7)" }}, {t:.2f});')
    if spec.get("_3d"):  # objeto 3D (256 px): menor e centralizado no lugar, sem multiply (ja vem recortado)
        x, y, w = x + w * 0.12, y + w * 0.12, w * 0.76
    c.back.append(f'<img id="{e}" src="{img}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{w:.0f}px;object-fit:contain;{"" if spec.get("_3d") else "mix-blend-mode:multiply;"}transform:rotate({rot}deg)">')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 0.2, rotation: {rot - 25} }}, {{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.45, ease: "back.out(1.9)" }}, {t:.2f});')
    c.js.append(f'tl.fromTo("#{e}s", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t + 0.15:.2f});')
    c.js.append(f'tl.to("#{e}", {{ y: -14, duration: 0.9, yoyo: true, repeat: {max(1, int(c.d / 0.9))}, ease: "sine.inOut" }}, {t + 0.45:.2f});')
    return True


def digitar(c, txt, x, y, w, fs, cor, t, dur=None, alinhar="left", up=True, id_=None):
    """texto grande aparecendo letra a letra (palavras nao quebram no meio)."""
    e = id_ or c.uid("dg")
    txt = str(txt or "").strip()
    if up:
        txt = txt.upper()
    k, partes = 0, []
    for w_ in txt.split(" "):
        letras = []
        for ch in w_:
            letras.append(f'<span id="{e}c{k}" style="opacity:0">{g.esc(ch)}</span>')
            k += 1
        partes.append(f'<span style="white-space:nowrap">{"".join(letras)}</span>')
    c.front.append(f'<div id="{e}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;text-align:{alinhar};font-family:\'{g.FT}\';font-weight:900;'
                   f'font-size:{fs:.0f}px;line-height:1.0;letter-spacing:-0.01em;color:{cor}">{" ".join(partes)}</div>')
    dur = dur or min(0.9, max(0.35, 0.035 * k))
    for i in range(k):
        c.js.append(f'tl.set("#{e}c{i}", {{ opacity: 1 }}, {t + dur * i / max(k, 1):.2f});')
    return e


def tag(c, txt, x, y, t, k=0, fs=50, rot=None, centro=False):
    if not txt:
        return
    e = c.uid("tg")
    bg, fg = TAGS[(g._semente(c.p) + k) % len(TAGS)]
    rot = rot if rot is not None else (-4 if (g._semente(c.p) + k) % 2 else 3)
    pos = f"left:{x:.0f}px;" if not centro else f"left:0;width:{c.W}px;text-align:center;"
    c.front.append(f'<div style="position:absolute;{pos}top:{y:.0f}px"><span id="{e}" style="display:inline-block;font-family:\'{g.FT}\';font-weight:900;font-size:{fs}px;text-transform:uppercase;'
                   f'padding:12px 28px;background:{COR[bg]};color:{fg};border:6px solid {TINTA};border-radius:10px;box-shadow:9px 11px 0 rgba(27,27,27,0.9);transform:rotate({rot}deg)">{g.esc(txt)}</span></div>')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 1.8, rotation: {rot * 4} }}, {{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.25, ease: "power4.in" }}, {t:.2f});')
    c.js.append(f'tl.fromTo("#{e}", {{ y: 0 }}, {{ y: 6, duration: 0.05, yoyo: true, repeat: 3 }}, {t + 0.25:.2f});')


def traco(c, d_path, cor, sw, t, dur=0.35):
    e = c.uid("tr")
    c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{c.W}px;height:{c.H}px;overflow:visible" viewBox="0 0 {c.W} {c.H}">'
                   f'<path id="{e}" d="{d_path}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" fill="none" stroke="{cor}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    c.js.append(f'tl.to("#{e}", {{ strokeDashoffset: 0, duration: {dur:.2f}, ease: "power1.inOut" }}, {t:.2f});')


def certo(x, y, s):
    return f"M{x - s*0.45:.0f} {y:.0f} L{x - s*0.12:.0f} {y + s*0.33:.0f} L{x + s*0.5:.0f} {y - s*0.38:.0f}"


def errado(x, y, s):
    return f"M{x - s*0.4:.0f} {y - s*0.4:.0f} L{x + s*0.4:.0f} {y + s*0.4:.0f} M{x + s*0.4:.0f} {y - s*0.4:.0f} L{x - s*0.4:.0f} {y + s*0.4:.0f}"


def _lado(c):
    return 1 if g._semente(c.p) % 2 else -1  # 1 = objeto a esquerda


# ---------------- layouts ----------------
def l_objeto_texto(c, d):
    tx = _escuro(c, d)
    W, H = c.W, c.H
    lado = d.get("lado") or _lado(c)
    tem = _tem(d, c.narr)
    ox = 170 if lado == 1 else W - 170 - 640
    xt = (900 if lado == 1 else 200) if tem else 220
    wt = (W - xt - 140) if (tem and lado == 1) else ((W - 200 - 760) if tem else W - 440)
    tit = str(d.get("titulo") or g.palavras_fortes(c.narr, 3))
    l2 = str(d.get("linha2") or "")
    n = 2 + bool(l2) + bool(d.get("tag"))
    ts = _tempos(c, n, d, gats=[None, d.get("gatilho_titulo"), d.get("gatilho_linha2"), d.get("gatilho_tag")][:n])
    if tem:
        sol(c, ox + 320, H / 2, d.get("cor_sol") or ["amarelo", "azul", "laranja", "verde"][g._semente(c.p) % 4], ts[0])
        objeto(c, d, ox, 190, 640, ts[0])
    T_ = tit.upper()
    fs = caber(T_, wt, 3 * 170, 170, minimo=64)
    linhas = n_linhas(T_, wt, fs)
    yt = H / 2 - (linhas * fs + (fs * 0.55 + 30 if l2 else 0) + (110 if d.get("tag") else 0)) / 2
    digitar(c, tit, xt, yt, wt, fs, tx, ts[1])
    y = yt + linhas * fs + 30
    k = 2
    if l2:
        fs2 = caber(l2.upper(), wt, fs * 0.6, fs * 0.55, minimo=40)
        cor2 = COR["vermelho"] if d.get("linha2_estilo") != "normal" else COR["azul"]
        digitar(c, l2, xt, y, wt, fs2, cor2, ts[k], dur=0.3)
        larg = min(wt, len(l2) * fs2 * 0.72)
        if d.get("linha2_estilo") in ("risco", "sublinhado", None):
            yy = y + fs2 * (0.55 if d.get("linha2_estilo") == "risco" else 1.08)
            traco(c, g.rabisco_linha(xt, xt + larg, yy, g._semente(c.p), 6), COR["vermelho"] if d.get("linha2_estilo") != "risco" else tx, 12, ts[k] + 0.35)
        y += fs2 + 40
        k += 1
    if d.get("tag"):
        tag(c, d["tag"], xt + 30, y + 10, ts[k])


def l_comparar(c, d):
    tx = _escuro(c, d)
    W, H = c.W, c.H
    a, b = d.get("a") or {}, d.get("b") or {}
    if not (a.get("texto") and b.get("texto")):
        raise ValueError("comparar")
    tit = d.get("titulo")
    ts = _tempos(c, 3 + bool(tit) + bool(d.get("tag")), d, gats=[None, a.get("gatilho"), b.get("gatilho"), None, None])
    k = 0
    if tit:
        digitar(c, tit, 0, 80, W, g.fit(tit.upper(), W - 300, 92, k=0.76), tx, ts[0], alinhar="center")
        k = 1
    for j, (lado, x, rot) in enumerate([(a, 250, -3), (b, 1030, 2.5)]):
        e = c.uid("cd")
        ok = lado.get("ok")
        bg = PAPEL if ok is not False else "#ffe1e3"
        if ok is None:
            bg = ["#fff3c4", "#dbe8ff"][j]
        txt = str(lado["texto"]).upper()
        fs = caber(txt, 560, 220, 110, minimo=44)
        rot_ = str(lado.get("rotulo") or "").upper()
        corr = COR["verde"] if ok else COR["vermelho"] if ok is False else COR["azul"]
        c.front.append(f'<div id="{e}" style="position:absolute;left:{x}px;top:300px;width:640px;height:560px;background:{bg};border:9px solid {TINTA};border-radius:28px;'
                       f'box-shadow:16px 18px 0 {"#000" if d.get("escuro") else TINTA};transform:rotate({rot}deg)">'
                       f'<div style="position:absolute;left:30px;width:580px;top:50px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.0;color:{TINTA}">{g.esc(txt)}</div>'
                       f'<div id="{e}r" style="position:absolute;left:0;width:100%;top:440px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:64px;color:{corr}">{g.esc(rot_)}</div></div>')
        t = ts[k + j]
        sx = -1 if j == 0 else 1
        c.js.append(f'tl.fromTo("#{e}", {{ x: {sx * 1100}, rotation: {rot + sx * 10} }}, {{ x: 0, rotation: {rot}, duration: 0.35, ease: "power3.out" }}, {t:.2f});')
        cx, cy = x + 320, 300 + 330
        if ok is not None:
            traco(c, certo(cx, cy, 120) if ok else errado(cx, cy, 105), COR["verde"] if ok else COR["vermelho"], 30, t + 0.4, 0.3)
        if rot_:
            c.js.append(f'tl.fromTo("#{e}r", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.in" }}, {t + 0.7:.2f});')
    if d.get("tag"):
        tag(c, d["tag"], 0, 920, ts[-1], k=1, fs=46, centro=True)


def l_numero(c, d):
    tx = _escuro(c, d)
    W, H = c.W, c.H
    num = str(d.get("numero") or "").strip()
    if not num:
        raise ValueError("numero")
    lado = _lado(c)
    tem = _tem(d, c.narr)
    cx = 230 if (lado == 1 or not tem) else W - 230 - 700
    if not tem:
        cx = W / 2 - 350
    ox = W - 170 - 620 if lado == 1 else 170
    ts = _tempos(c, 3 + bool(d.get("tag")) + tem, d, gats=[None, d.get("gatilho"), d.get("gatilho_depois"), None, None])
    k = 0
    if tem:
        sol(c, ox + 310, H / 2, "azul", ts[0])
        objeto(c, d, ox, 200, 620, ts[0])
        k = 1
    cor_c = COR[["azul", "vermelho", "verde", "laranja"][g._semente(c.p) % 4]]
    e = c.uid("nc")
    antes = str(d.get("antes") or "").upper()
    fsn = g.fit(num, 560, 230, k=0.66, minimo=100)
    c.front.append(f'<div id="{e}" style="position:absolute;left:{cx:.0f}px;top:150px;width:700px;height:420px;background:{cor_c};border:9px solid {TINTA};border-radius:30px;'
                   f'box-shadow:16px 18px 0 {"#000" if d.get("escuro") else TINTA};transform:rotate(-4deg)">'
                   + (f'<div style="position:absolute;left:0;width:100%;top:36px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:88px;color:#fff">{g.esc(antes)}</div>' if antes else "")
                   + f'<div id="{e}n" style="position:absolute;left:0;width:100%;top:{150 if antes else 90}px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:{fsn:.0f}px;line-height:1;color:#ffb703;'
                   f'-webkit-text-stroke:8px {TINTA};paint-order:stroke fill">{g.esc(num)}</div></div>')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 0.4, rotation: -20 }}, {{ opacity: 1, scale: 1, rotation: -4, duration: 0.4, ease: "back.out(2)" }}, {ts[k]:.2f});')
    c.js.append(f'tl.fromTo("#{e}n", {{ scale: 2.2, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "power4.in" }}, {ts[k] + 0.3:.2f});')
    dep = str(d.get("depois") or "")
    if dep:
        fs2 = caber(dep.upper(), 820, 220, 96, minimo=44)
        digitar(c, dep, cx + 10, 640, 840, fs2, tx, ts[k + 1])
    if d.get("tag"):
        tag(c, d["tag"], cx + 40, 900, ts[-1], k=2, fs=46)


def l_lista(c, d):
    tx = _escuro(c, d)
    W, H = c.W, c.H
    its = [x for x in (d.get("itens") or []) if isinstance(x, dict) and x.get("texto")][:4]
    if len(its) < 2:
        raise ValueError("lista")
    tem = _tem(d, c.narr)
    x0 = 260 if not tem else (260 if _lado(c) == -1 else 820)
    if tem:
        ox = W - 180 - 560 if _lado(c) == -1 else 180
        objeto(c, d, ox, 260, 560, 0.1)
    tit = str(d.get("titulo") or "")
    ts = _tempos(c, len(its) + 1, d, gats=[None] + [x.get("gatilho") for x in its])
    y0 = H / 2 - (len(its) * 150) / 2 + (50 if tit else 0)
    if tit:
        digitar(c, tit, x0, y0 - 170, W - x0 - 160, g.fit(tit.upper(), W - x0 - 200, 96, k=0.76), COR["azul"] if not d.get("escuro") else COR["amarelo"], ts[0])
    for i, it in enumerate(its):
        y = y0 + i * 150
        e = c.uid("li")
        txt = str(it["texto"])
        fs = g.fit(txt, W - x0 - 330, 80, k=0.6, minimo=44)
        c.front.append(f'<div id="{e}" style="position:absolute;left:{x0 + 130}px;top:{y:.0f}px;font-family:\'{g.FT}\';font-weight:800;font-size:{fs:.0f}px;color:{tx};white-space:nowrap">{g.esc(txt)}</div>')
        c.front.append(f'<div style="position:absolute;left:{x0}px;top:{y - 4:.0f}px;width:92px;height:92px;border:8px solid {tx};border-radius:16px"></div>')
        t = ts[i + 1]
        c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, x: 60 }}, {{ opacity: 1, x: 0, duration: 0.25, ease: "power3.out" }}, {t:.2f});')
        ok = it.get("ok", True)
        traco(c, certo(x0 + 46, y + 42, 80) if ok else errado(x0 + 46, y + 42, 64), COR["verde"] if ok else COR["vermelho"], 16, t + 0.15, 0.22)


def l_pergunta(c, d):
    tx = _escuro(c, d)
    W, H = c.W, c.H
    txt = str(d.get("texto") or "").strip()
    if not txt:
        raise ValueError("pergunta")
    tem = _tem(d, c.narr)
    bx, by, bw, bh = (760, 170, 1000, 560) if tem else (420, 200, 1080, 600)
    if tem:
        objeto(c, d, 160, 360, 560, 0.05, rot=-5)
    e = c.uid("bl")
    cxp, cyp = bx + bw / 2, by + bh / 2
    sem = g._semente(e)
    corpo = g.rabisco_circulo(cxp, cyp, bw / 2, bh / 2, sem, voltas=1.0, abre=0)
    rabo = f"M{bx + bw*0.22:.0f} {by + bh*0.86:.0f} L{bx + bw*0.08:.0f} {by + bh*1.12:.0f} L{bx + bw*0.36:.0f} {by + bh*0.95:.0f}"
    c.back.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}"><path id="{e}f" d="{corpo}" fill="{PAPEL}" opacity="0"/>'
                  f'<path id="{e}r" d="{rabo}" fill="{PAPEL}" opacity="0"/></svg>')
    traco(c, corpo, TINTA if not d.get("escuro") else PAPEL, 9, 0.1, 0.45)
    traco(c, rabo, TINTA if not d.get("escuro") else PAPEL, 9, 0.5, 0.2)
    c.js.append(f'tl.to(["#{e}f", "#{e}r"], {{ opacity: 1, duration: 0.25 }}, 0.45);')
    fs = g.fit(txt, bw * 1.5, 104, k=0.6, minimo=56)
    digitar(c, txt, bx + 90, cyp - fs * (0.5 if len(txt) * fs * 0.6 < bw - 180 else 1.0), bw - 180, fs, TINTA, 0.7, alinhar="center", up=False)
    if d.get("tag"):
        tag(c, d["tag"], bx + bw - 420, by + bh + 40, max(1.4, c.d - 1.3), k=3, fs=44)


def l_grifo(c, d):
    tx = _escuro(c, d)
    W, H = c.W, c.H
    txt = str(d.get("texto") or "").strip()
    alvo = str(d.get("destaque") or "").strip()
    if not txt:
        raise ValueError("grifo")
    fs = caber(txt.upper(), W - 300, 2 * 160, 150, minimo=70)
    e = c.uid("gf")
    ws = txt.upper().split(" ")
    i_alvo = next((i for i, w_ in enumerate(ws) if alvo and alvo.upper() in w_), len(ws) - 1)
    spans = " ".join(f'<span id="{e}w{i}" style="position:relative;display:inline-block;opacity:0">{g.esc(w_)}</span>' for i, w_ in enumerate(ws))
    c.front.append(f'<div style="position:absolute;left:150px;top:{H/2 - fs*1.1:.0f}px;width:{W - 300}px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.1;color:{tx}">{spans}</div>')
    ts = _tempos(c, 2, d, gats=[None, d.get("gatilho")])
    for i in range(len(ws)):
        c.js.append(f'tl.fromTo("#{e}w{i}", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "back.out(2)" }}, {ts[0] + i * 0.12:.2f});')
    estilo = d.get("estilo") or ["circulo", "marca", "sublinhado"][g._semente(c.p) % 3]
    cor_m = COR[["amarelo", "vermelho", "azul", "verde"][g._semente(c.p) % 4]]
    # o grifo vai no span alvo (svg dentro dele: segue o layout do texto)
    if estilo == "marca":
        c.front[-1] = c.front[-1].replace(f'id="{e}w{i_alvo}" style="position:relative;display:inline-block;opacity:0">',
                                          f'id="{e}w{i_alvo}" style="position:relative;display:inline-block;opacity:0"><span id="{e}m" style="position:absolute;left:-12px;right:-12px;top:22%;bottom:8%;background:{cor_m};opacity:0.55;z-index:-1;transform-origin:left center;transform:scaleX(0) rotate(-2deg)"></span>', 1)
        c.js.append(f'tl.to("#{e}m", {{ scaleX: 1, duration: 0.35, ease: "power2.out" }}, {ts[1]:.2f});')
    else:
        dp = (g.rabisco_circulo(100, 50, 58, 62, g._semente(e)) if estilo == "circulo" else g.rabisco_linha(-4, 104, 96, g._semente(e), 3))
        c.front[-1] = c.front[-1].replace(f'id="{e}w{i_alvo}" style="position:relative;display:inline-block;opacity:0">',
                                          f'id="{e}w{i_alvo}" style="position:relative;display:inline-block;opacity:0"><svg style="position:absolute;left:-14%;top:-18%;width:128%;height:136%;overflow:visible" viewBox="0 0 200 100" preserveAspectRatio="none">'
                                          f'<path id="{e}m" d="{dp if estilo == "circulo" else g.rabisco_linha(0, 200, 96, g._semente(e), 3)}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" fill="none" stroke="{cor_m}" stroke-width="7" vector-effect="non-scaling-stroke" stroke-linecap="round"/></svg>', 1)
        c.js.append(f'tl.to("#{e}m", {{ strokeDashoffset: 0, duration: 0.4, ease: "power1.inOut" }}, {ts[1]:.2f});')
    if d.get("tag"):
        tag(c, d["tag"], 0, H / 2 + fs * 1.4, min(c.d - 0.6, ts[1] + 0.8), k=4, fs=46, centro=True)


def l_seta(c, d):
    tx = _escuro(c, d)
    W, H = c.W, c.H
    a, b = str(d.get("de") or ""), str(d.get("para") or "")
    if not (a and b):
        raise ValueError("seta")
    ts = _tempos(c, 3, d, gats=[None, d.get("gatilho_seta"), d.get("gatilho_para")])
    tem = _tem(d, c.narr)
    if tem:
        objeto(c, d, 120, 120, 460, ts[0], rot=-6)
    for j, (txt, x, cor_b, t) in enumerate([(a, 200 if not tem else 620, PAPEL, ts[0]), (b, 1180, COR["amarelo"], ts[2])]):
        e = c.uid("sx")
        wbx = 560 if not tem else 480
        fs = caber(txt.upper(), wbx - 70, 230, 84, minimo=40)
        c.front.append(f'<div id="{e}" style="position:absolute;left:{x}px;top:{H/2 - 150:.0f}px;width:{wbx}px;height:300px;display:flex;align-items:center;justify-content:center;text-align:center;padding:24px;'
                       f'background:{cor_b};border:9px solid {TINTA};border-radius:26px;box-shadow:14px 16px 0 {"#000" if d.get("escuro") else TINTA};transform:rotate({-2 if j == 0 else 2}deg);'
                       f'font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.05;color:{TINTA};text-transform:uppercase">{g.esc(txt)}</div>')
        c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, y: 80, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {t:.2f});')
    x1 = (200 if not tem else 620) + (560 if not tem else 480) + 30
    x2 = 1180 - 40
    yy = H / 2
    traco(c, g.rabisco_linha(x1, x2, yy, g._semente(c.p), 6) + f" M{x2 - 50} {yy - 44} L{x2 + 6} {yy - 4} L{x2 - 50} {yy + 40}", COR["vermelho"] if not d.get("escuro") else COR["amarelo"], 15, ts[1], 0.4)
    if d.get("tag"):
        tag(c, d["tag"], 0, H / 2 + 230, min(c.d - 0.6, ts[2] + 0.7), k=5, fs=46, centro=True)



# ---------- elementos de apoio (31/12: "pouco elemento por tela") ----------
# todo layout ganha 2 a 3 elementos pequenos nos cantos livres: icone vetorial (Tabler, sem cota de IA) num adesivo
# colorido e/ou um rabisco (estrela, brilho, setinha, exclamacao). Cada um entra num momento diferente da cena.
CANTOS = {"te": (175, 160), "td": (1745, 160), "be": (175, 920), "bd": (1745, 920)}
EXTRA_GERAL = ["estrela", "lampada", "certo", "alerta", "relogio", "calendario", "dinheiro", "lupa"]


def _doodle(tipo, x, y, s):
    if tipo == "estrela":
        import math
        pts = []
        for k in range(10):
            r = s if k % 2 == 0 else s * 0.45
            a = -math.pi / 2 + k * math.pi / 5
            pts.append(f"{x + r*math.cos(a):.0f} {y + r*math.sin(a):.0f}")
        return "M" + " L".join(pts) + " Z"
    if tipo == "brilho":
        return (f"M{x} {y - s} L{x} {y - s*0.35} M{x} {y + s*0.35} L{x} {y + s} M{x - s} {y} L{x - s*0.35} {y} M{x + s*0.35} {y} L{x + s} {y}"
                f" M{x - s*0.6} {y - s*0.6} L{x - s*0.3} {y - s*0.3} M{x + s*0.3} {y + s*0.3} L{x + s*0.6} {y + s*0.6}")
    if tipo == "exclamacao":
        return f"M{x} {y - s} L{x + 4} {y + s*0.35} M{x + 2} {y + s*0.8} L{x + 3} {y + s*0.84}"
    # setinha curva
    return f"M{x - s} {y + s*0.5} Q{x - s*0.1} {y - s*1.0} {x + s*0.7} {y - s*0.2} M{x + s*0.25} {y - s*0.45} L{x + s*0.75} {y - s*0.15} L{x + s*0.45} {y + s*0.3}"


def adesivo(c, nome, x, y, t, s=150, cor=None, escuro=False, sw=2.6):
    """icone vetorial dentro de um circulo colorido com borda de caneta; entra girando e balanca."""
    e = c.uid("ad")
    cor = cor or COR[_rnd(c).choice(["amarelo", "azul", "verde", "laranja", "rosa"])]
    ink = TINTA
    c.front.append(f'<svg id="{e}" style="position:absolute;left:{x - s/2 - 12:.0f}px;top:{y - s/2 - 12:.0f}px;width:{s + 24:.0f}px;height:{s + 24:.0f}px;overflow:visible" viewBox="{x - s/2 - 12:.0f} {y - s/2 - 12:.0f} {s + 24:.0f} {s + 24:.0f}">'
                   f'<circle cx="{x}" cy="{y}" r="{s/2:.0f}" fill="{cor}" stroke="{PAPEL if escuro else ink}" stroke-width="{max(7, s*0.035):.0f}"/>'
                   f'{g.icone_svg(nome, x, y, s*0.62, cor_traco=ink, sw=sw)}</svg>')
    rot = _rnd(c).choice([-12, -6, 6, 12])
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 0.2, rotation: {rot - 40} }}, {{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.4, ease: "back.out(2.4)" }}, {t:.2f});')
    c.js.append(f'tl.to("#{e}", {{ rotation: {-rot}, duration: 0.8, yoyo: true, repeat: {max(1, int(c.d / 0.8))}, ease: "sine.inOut" }}, {t + 0.4:.2f});')


def extras(c, d, livres, n=3):
    """preenche ate n cantos livres com icones do beat (d["icones"]) e rabiscos; tempos espalhados pela cena."""
    db = g.icones_db()
    rnd = _rnd(c)
    ics = [g.norm(str(i)).replace(" ", "_") for i in (d.get("icones") or []) if isinstance(i, str)]
    ics = [i for i in ics if i in db and USADOS[i] < 2][:2]
    if not ics:
        achados = [k for k in _na_fala(c.narr, db) if USADOS[k] < 2]
        ics = achados[:1] or [min(EXTRA_GERAL, key=lambda k: (USADOS[k], rnd.random()))]
    for i in ics:
        USADOS[i] += 1
    cantos = [k for k in ["te", "td", "be", "bd"] if k in livres]
    rnd.shuffle(cantos)
    cantos = cantos[:n]
    fim = max(0.6, c.d - 0.7)
    escuro = bool(d.get("escuro"))
    for j, k in enumerate(cantos):
        x, y = CANTOS[k]
        t = round(0.35 + (fim - 0.35) * (j + 0.5) / max(len(cantos), 1), 2)
        if j < len(ics):
            adesivo(c, ics[j], x, y, t, s=190 + 20 * (j % 2), escuro=escuro)
        else:
            tp = rnd.choice(["estrela", "brilho", "seta", "exclamacao"])
            cor = COR[rnd.choice(["amarelo", "vermelho", "azul", "verde"])]
            traco(c, _doodle(tp, x, y, 70), cor, 13, t, 0.35)

LAYOUTS = {"objeto_texto": l_objeto_texto, "comparar": l_comparar, "numero": l_numero, "lista": l_lista,
           "pergunta": l_pergunta, "grifo": l_grifo, "seta_causa": l_seta}
LIVRES = {  # cantos que o proprio layout deixa livres (o desenho tira os dele via _ocupa)
    "objeto_texto": ("te", "td", "be", "bd"), "comparar": ("te", "td", "be", "bd"), "numero": ("te", "td", "be", "bd"),
    "lista": ("te", "td", "be", "bd"), "pergunta": ("te", "td", "be", "bd"), "grifo": ("te", "td", "be", "bd"),
    "seta_causa": ("te", "td", "be", "bd"),
}


def _com_extras(nome, f):
    def run(c, d):
        f(c, d)
        if d.get("extras", True):
            livres = [k for k in LIVRES[nome] if k not in d.get("_ocupa", [])]
            extras(c, d, livres, n=3 if c.d >= 3.2 else 2)
    return run


for _n, _f in LAYOUTS.items():
    g.TIPOS[_n] = _com_extras(_n, _f)
COM_DESENHO = ("objeto_texto", "numero", "lista", "pergunta", "seta_causa")
ESTILO = ("simple flat doodle drawing like a notebook sketch, thick black marker outline, flat solid colors, minimal details, no shading")
