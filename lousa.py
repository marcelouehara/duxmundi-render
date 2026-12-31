"""Cenas "lousa" do BVAMR longo (31/12/2026, gramatica tirada da referencia que o Marcelo mandou, quadros aprovados).

O que aprendemos com a referencia: pouca coisa na tela e tudo grande. Um desenho de um lado, o texto (a propria frase falada,
encurtada) do outro, linha por linha conforme a fala. Variacoes fortes: duas colunas comparando, palavra gigante, raios +
carimbo. Aqui no caderno, com traco de caneta de verdade (Rough.js) que se desenha e fica tremendo (boil).
Sem legenda palavra por palavra (o YouTube gera a legenda).

Tipos: img_texto, colunas, gigante, carimbo. Cada um registra em g.TIPOS. O desenho do beat vem em spec["_img"].
Precisa de assets/rough.js e assets/rabisco.js no projeto (ritmo.montar copia e carrega na raiz).
"""
import json

import caderno as cd
import geo_hf as g

TINTA, PAPEL = cd.TINTA, cd.PAPEL
COR = cd.COR
CORES_LINHA = {"tinta": TINTA, "azul": COR["azul"], "vermelho": COR["vermelho"], "verde": COR["verde"], "laranja": COR["laranja"]}


def _svg(c, atras=False):
    e = c.uid("rs")
    (c.back if atras else c.front).append(f'<svg id="{e}" style="position:absolute;left:0;top:0;width:{c.W}px;height:{c.H}px;overflow:visible" viewBox="0 0 {c.W} {c.H}"></svg>')
    return e


def rabisco(c, sv, tipo, args, t, dur=0.4, boil=True, **opts):
    o = {"roughness": 1.6, "bowing": 1.2, "stroke": TINTA, "strokeWidth": 5, "seed": g._semente(c.p + str(len(c.js))) % 997 + 1}
    o.update(opts)
    c.js.append(f'rb(tl, document.getElementById("{sv}"), "{tipo}", {json.dumps(args)}, {json.dumps(o)}, {t:.2f}, {dur:.2f}, {c.d:.2f}, {str(boil).lower()});')


def linha(c, txt, x, y, w, fs, cor, t, alinhar="left", up=True):
    """uma linha de texto que entra escrevendo da esquerda para a direita (sem pingar palavra por palavra)."""
    e = c.uid("ln")
    txt = str(txt or "").strip()
    c.front.append(f'<div id="{e}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;text-align:{alinhar};font-family:\'{g.FT}\';font-weight:900;'
                   f'font-size:{fs:.0f}px;line-height:1.04;color:{cor};{"text-transform:uppercase;" if up else ""}clip-path:inset(-20% 100% -20% 0%)">{g.esc(txt)}</div>')
    c.js.append(f'tl.fromTo("#{e}", {{ clipPath: "inset(-20% 100% -20% 0%)" }}, {{ clipPath: "inset(-20% -3% -20% 0%)", duration: 0.35, ease: "power2.out", immediateRender: false }}, {t:.2f});')
    c.js.append(f'tl.fromTo("#{e}", {{ y: 18 }}, {{ y: 0, duration: 0.35, ease: "power2.out", immediateRender: false }}, {t:.2f});')
    return e


def _quando(c, txts, ini=0.15):
    """tempo de cada pedaco: quando as 2 primeiras palavras dele aparecem na fala; senao espalhado. Sempre em ordem."""
    n = len(txts)
    fim = max(ini + 0.4, c.d - 1.0)
    base = [ini + (fim - ini) * k / max(n, 1) for k in range(n)]
    out, prev = [], -1.0
    for b, tx in zip(base, txts):
        t = c.T(" ".join(str(tx or "").split()[:2]), b) if tx else b
        t = max(t, prev + 0.45)
        out.append(round(min(t, c.d - 0.6), 2))
        prev = out[-1]
    return out


def _linhas(d):
    ls = []
    for x in d.get("linhas") or []:
        if isinstance(x, str) and x.strip():
            ls.append({"texto": x, "cor": None})
        elif isinstance(x, dict) and str(x.get("texto") or "").strip():
            ls.append({"texto": x["texto"], "cor": x.get("cor")})
    return ls[:3]


def l_img_texto(c, d):
    W, H = c.W, c.H
    ls = _linhas(d)
    if not ls:
        raise ValueError("img_texto sem linhas")
    lado = d.get("lado") or cd._lado(c)
    tem = bool(d.get("_img"))
    sv = _svg(c)
    ts = _quando(c, [x["texto"] for x in ls])
    if tem:
        fx = 195 if lado == 1 else W - 195 - 640
        sv_m = _svg(c, atras=True)  # moldura atras do desenho
        rabisco(c, sv_m, "rectangle", [fx, 150, 640, 640], 0.05, 0.45, fill=PAPEL, fillStyle="solid")
        cd.objeto(c, d, fx + 50, 190, 540, 0.25, rot=cd._rnd(c).choice([-6, -3, 4, 6]))
        xt, wt = (fx + 640 + 90, W - (fx + 640 + 90) - 130) if lado == 1 else (200, fx - 200 - 90)
    else:
        xt, wt = 260, W - 520
    tams = []
    for x in ls:
        tams.append(cd.caber(str(x["texto"]).upper(), wt, 2 * 112, 104 if tem else 130, minimo=54))
    fs = min(tams[:2]) if len(tams) > 1 else tams[0]
    alturas = [cd.n_linhas(str(x["texto"]).upper(), wt, fs) * fs * 1.04 for x in ls]
    total = sum(alturas) + 34 * (len(ls) - 1)
    y = H / 2 - total / 2 - 20
    cores = ["tinta", "azul", "vermelho"]
    for k, (x, a, t) in enumerate(zip(ls, alturas, ts)):
        cor = CORES_LINHA.get(x.get("cor") or cores[k], TINTA)
        linha(c, x["texto"], xt, y, wt, fs, cor, t, alinhar="left" if tem else "center")
        if k == 0:
            larg = min(wt, len(str(x["texto"])) * fs * 0.7)
            x0 = xt if tem else xt + (wt - larg) / 2
            rabisco(c, sv, "line", [x0, y + a + 6, x0 + larg, y + a + 2], t + 0.4, 0.3, stroke=COR["amarelo"], strokeWidth=14)
        y += a + 34
    if tem:  # setinha a mao apontando para o texto, no fim
        sx = xt + wt - 40 if lado == 1 else xt + 40
        rabisco(c, sv, "curve", [[sx - 60, 210], [sx + 10, 250], [sx - 10, 330]], min(c.d - 0.5, ts[-1] + 0.5), 0.3, stroke=COR["vermelho"], strokeWidth=6)


def l_colunas(c, d):
    W, H = c.W, c.H
    a, b = d.get("a") or {}, d.get("b") or {}
    if not (a.get("destaque") and b.get("destaque")):
        raise ValueError("colunas")
    sv = _svg(c)
    tit = str(d.get("titulo") or "")
    if tit:
        linha(c, tit, 0, 64, W, cd.caber(tit.upper(), W - 400, 80, 68, minimo=44), TINTA, 0.1, alinhar="center")
    rabisco(c, sv, "line", [960, 200, 966, 900], 0.15, 0.35, strokeWidth=5)
    meio = c.d / 2
    for j, (lado, cx, cor_cx) in enumerate([(a, 580, COR["amarelo"]), (b, 1340, COR["rosa"])]):
        t0 = 0.35 if j == 0 else max(meio - 0.2, c.T(" ".join(str(lado.get("rotulo") or lado["destaque"]).split()[:2]), meio))
        imgs = lado.get("_img")
        if imgs:
            sub = {"_img": imgs, "_3d": lado.get("_3d")}
            cd.objeto(c, sub, cx - 150, 190, 300, t0, rot=[-5, 5][j])
        rot = str(lado.get("rotulo") or "").upper()
        if rot:
            fr = cd.caber(rot, 600, 70, 58, minimo=36)
            bw = min(680, len(rot) * fr * 0.74 + 70)
            rabisco(c, sv, "rectangle", [cx - bw / 2, 528, bw, 86], t0 + 0.15, 0.35, strokeWidth=4, fill=cor_cx, fillStyle="hachure", hachureGap=9, fillWeight=3)
            linha(c, rot, cx - 380, 536, 760, fr, TINTA, t0 + 0.2, alinhar="center")
        dest = str(lado["destaque"]).upper()
        ok = lado.get("ok")
        cor = COR["verde"] if ok is True else COR["vermelho"] if ok is False else COR["azul"]
        fd = cd.caber(dest, 740, 2 * 96, 92, minimo=50)
        td = t0 + 0.55
        linha(c, dest, cx - 380, 632, 760, fd, cor, td, alinhar="center")
        if ok is False:
            rabisco(c, sv, "ellipse", [cx, 632 + fd * 0.55, min(760, len(dest) * fd * 0.74 + 90), fd * 1.6], td + 0.4, 0.35, stroke=COR["vermelho"], strokeWidth=6)
        det = str(lado.get("detalhe") or "")
        if det:
            linha(c, det, cx - 380, 632 + fd * cd.n_linhas(dest, 740, fd) * 1.04 + 40, 760, cd.caber(det.upper(), 740, 100, 42, minimo=30), "#555", td + 0.5, alinhar="center")


def l_gigante(c, d):
    W, H = c.W, c.H
    pal = str(d.get("palavra") or "").strip().upper()
    if not pal:
        raise ValueError("gigante")
    sv = _svg(c)
    fs = cd.caber(pal, W - 500, 380, 330, k=0.74, minimo=140)
    larg = len(pal) * fs * 0.74
    y = 250 if d.get("legenda") else H / 2 - fs * 0.55
    rabisco(c, sv, "rectangle", [W / 2 - larg / 2 - 10, y + fs * 0.25, larg + 20, fs * 0.72], 0.05, 0.35, boil=True,
            stroke="none", fill=COR[cd._rnd(c).choice(["amarelo", "rosa", "verde"])], fillStyle="zigzag", hachureGap=14, fillWeight=10)
    e = c.uid("gg")
    c.front.append(f'<div id="{e}" style="position:absolute;left:0;top:{y:.0f}px;width:{W}px;text-align:center;font-family:\'{g.FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1;color:{TINTA}">{g.esc(pal)}</div>')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 2.2, rotation: -6 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.3, ease: "power4.in" }}, 0.3);')
    rabisco(c, sv, "ellipse", [W / 2, y + fs * 0.6, larg + 220, fs * 1.35], 0.75, 0.4, stroke=COR["vermelho"], strokeWidth=8)
    leg = str(d.get("legenda") or "")
    if leg:
        fl = cd.caber(leg.upper(), W - 360, 2 * 66, 60, minimo=40)
        linha(c, leg, 180, y + fs * 1.55 + 30, W - 360, fl, TINTA, max(1.0, c.T(" ".join(leg.split()[:2]), 1.2)), alinhar="center")


def l_carimbo(c, d):
    W, H = c.W, c.H
    tit = str(d.get("titulo") or "").strip()
    car = str(d.get("carimbo") or "").strip()
    if not (tit and car):
        raise ValueError("carimbo")
    sv = _svg(c)
    tem = bool(d.get("_img"))
    if tem:
        cd.sol(c, 500, 520, cd._rnd(c).choice(["azul", "amarelo", "verde"]), 0.05)
        cd.objeto(c, d, 200, 220, 600, 0.1)
        xt, wt = 900, W - 900 - 130
    else:
        cd.sol(c, W / 2, 520, "amarelo", 0.05)
        xt, wt = 300, W - 600
    l2 = str(d.get("linha2") or "")
    ts = _quando(c, [tit, l2 or None, car])
    ft = cd.caber(tit.upper(), wt, 2 * 116, 112, minimo=60)
    nl = cd.n_linhas(tit.upper(), wt, ft)
    y = 200
    linha(c, tit, xt, y, wt, ft, TINTA, ts[0], alinhar="left" if tem else "center")
    y += nl * ft * 1.04 + 24
    if l2:
        f2 = cd.caber(l2.upper(), wt, 80, 70, minimo=40)
        linha(c, l2, xt, y, wt, f2, COR["vermelho"], ts[1], alinhar="left" if tem else "center")
        larg = min(wt, len(l2) * f2 * 0.72)
        x0 = xt if tem else xt + (wt - larg) / 2
        rabisco(c, sv, "line", [x0, y + f2 * 1.15, x0 + larg, y + f2 * 1.1], ts[1] + 0.35, 0.3, stroke=COR["vermelho"], strokeWidth=9)
        y += f2 + 70
    fc = cd.caber(car.upper(), wt - 130, 100, 80, k=0.76, minimo=30)
    cw = min(wt + 40, len(car) * fc * 0.76 + 120)
    cx = xt + (cw / 2 if tem else wt / 2)
    cy = max(y + 90, 700)
    e = c.uid("cb")
    tc = max(ts[-1], c.d - 1.6)
    c.front.append(f'<div id="{e}" style="position:absolute;left:{cx - cw/2:.0f}px;top:{cy - 75:.0f}px;width:{cw:.0f}px;height:150px;transform:rotate(-5deg)">'
                   f'<svg id="{e}s" style="position:absolute;left:0;top:0;width:{cw:.0f}px;height:150px;overflow:visible" viewBox="0 0 {cw:.0f} 150"></svg>'
                   f'<div style="position:absolute;left:0;top:0;width:100%;height:150px;display:flex;align-items:center;justify-content:center;font-family:\'{g.FT}\';font-weight:900;'
                   f'font-size:{fc:.0f}px;color:{COR["verde"]};text-transform:uppercase;white-space:nowrap">{g.esc(car)}</div></div>')
    o = {"roughness": 1.5, "bowing": 1.0, "stroke": COR["verde"], "strokeWidth": 9, "seed": 11, "fill": "rgba(42,157,92,.12)", "fillStyle": "solid"}
    o2 = {"roughness": 1.5, "bowing": 1.0, "stroke": COR["verde"], "strokeWidth": 4, "seed": 23}
    c.js.append(f'rb(tl, document.getElementById("{e}s"), "rectangle", [6, 6, {cw - 12:.0f}, 138], {json.dumps(o)}, {tc:.2f}, 0.01, {c.d:.2f}, true);')
    c.js.append(f'rb(tl, document.getElementById("{e}s"), "rectangle", [20, 18, {cw - 40:.0f}, 114], {json.dumps(o2)}, {tc:.2f}, 0.01, {c.d:.2f}, true);')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.in" }}, {tc:.2f});')
    c.js.append(f'tl.fromTo("#{e}", {{ x: 0 }}, {{ x: 6, duration: 0.05, yoyo: true, repeat: 3 }}, {tc + 0.22:.2f});')


LAYOUTS = {"img_texto": l_img_texto, "colunas": l_colunas, "gigante": l_gigante, "carimbo": l_carimbo}
for _n, _f in LAYOUTS.items():
    g.TIPOS[_n] = _f
COM_DESENHO = ("img_texto", "carimbo")
