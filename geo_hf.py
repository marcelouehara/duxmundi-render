"""Cenas animadas do canal de geografia em HyperFrames (HTML -> MP4), sem imagem de IA.
Estilo atlas moderno: oceano azul-escuro, terra cor de papel, paises destacados em cor. Pouco texto (o video e dublado).
Serve para o longo (1920x1080) e para o Short (1080x1920): tudo e medido por W, H e u = min(W, H) / 1080.

Mapa: Natural Earth 1:50m (dominio publico) em geo/paises.json, projecao Equal Earth (area real) no mundo/mapa,
Lambert azimutal de area igual centrada no pais em silhueta/comparar (forma e tamanho reais).
Bandeiras: flag-icons (MIT) em geo/bandeiras.
A camera de uma cena de mapa parte de onde a cena de mapa anterior terminou (voo continuo).
O tempo de cada elemento vem do "gatilho" (trecho da fala), como no Futebol Raiz.
Tipos: mapa, mundo, silhueta, comparar, bandeiras, numero, linha_do_tempo, titulo, citacao, espaco, icones, grafico, versus. Erro em qualquer cena vira "titulo".
"""
import html
import json
import math
import os
import random
import re
import shutil
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
# identidade Data Dux (guia de marca em Institucional/data-dux-brand-skill.zip): vinho #700B34/#4D0724, rosa #FFBCD7,
# amarelo #FBE369 so para destaque. Oceano = vinho quase preto; terra = rosa muito claro.
MARCA = os.environ.get("MARCA", "duxmundi")  # "dustlight" = Dustlight Films (preto e dourado, ingles)
LG = "en" if MARCA == "dustlight" else "pt"  # idioma dos nomes de pais no mapa
OC, OC2, TERRA, BORDA, PAPEL, TINTA = "#16070e", "#2a0d1a", "#f6e9ee", "#16070e", "#ffffff", "#16070e"
CORES = {"vinho": "#b0164f", "amarelo": "#fbe369", "rosa": "#ff8fbd", "roxo": "#7a3e9d", "claro": "#ffbcd7",
         "terracota": "#b0164f", "mostarda": "#fbe369", "verde": "#ff8fbd", "azul": "#7a3e9d"}
FRACO, BRILHO, VIZINHO = "#8a5a6e", "#4d0724", "#5a1430"  # rotulo de vizinho, brilho da capa, vizinho na capa
NOME_MARCA, TXT_CAP = "DUX MUNDI", "CAPÍTULO"
FT, FL = "Montserrat", "Montserrat"  # largo e geometrico como o logo; Playfair italico so em citacao
if MARCA == "dustlight":
    # Dustlight Films: o logo e preto com dourado ambar (projetor de cinema). Mapa de papel envelhecido sobre preto.
    OC, OC2, TERRA, BORDA, PAPEL, TINTA = "#0b0806", "#1d150d", "#e9dcc1", "#0b0806", "#fff6e4", "#0b0806"
    CORES = {"vinho": "#b3261e", "amarelo": "#f2b544", "rosa": "#d9822b", "roxo": "#4f7396", "claro": "#f6d68b",
             "terracota": "#b3261e", "mostarda": "#f2b544", "verde": "#d9822b", "azul": "#4f7396",
             "vermelho": "#b3261e", "dourado": "#f2b544", "laranja": "#d9822b",
             "red": "#b3261e", "gold": "#f2b544", "orange": "#d9822b", "blue": "#4f7396"}
    FRACO, BRILHO, VIZINHO = "#7a6a52", "#5a3a10", "#6b4a1c"
    NOME_MARCA, TXT_CAP = "DUSTLIGHT FILMS", "CHAPTER"
    FT, FL = "Playfair Display", "Montserrat"
if MARCA == "bvamr":
    # Bem-vindo ao Mundo Real: caderno/Paint. Fundo creme com pauta azul e margem vermelha, traco preto grosso, cores chapadas.
    # "amarelo" e a cor de destaque de numero/titulo (aqui azul, para ler no fundo claro); o amarelo de verdade e "rosa".
    OC, OC2, TERRA, BORDA, PAPEL, TINTA = "#fbf3e2", "#d6e4f0", "#fffdf7", "#1b1b1b", "#ffffff", "#1b1b1b"
    CORES = {"vinho": "#e63946", "amarelo": "#2b6cd4", "rosa": "#ffb703", "roxo": "#2a9d5c", "claro": "#f4842d",
             "terracota": "#e63946", "mostarda": "#2b6cd4", "verde": "#2a9d5c", "azul": "#2b6cd4",
             "vermelho": "#e63946", "laranja": "#f4842d", "amarelo_real": "#ffb703"}
    FRACO, BRILHO, VIZINHO = "#8a8170", "#f6e3b4", "#f4a3a8"
    NOME_MARCA, TXT_CAP = "BEM-VINDO AO MUNDO REAL", "CAPÍTULO"
    FT, FL = "Nunito", "Nunito"
if MARCA == "tec":
    # canal de tecnologia (nome a definir): planta de engenharia. Azul marinho com quadriculado, traco claro, ciano de destaque.
    OC, OC2, TERRA, BORDA, PAPEL, TINTA = "#0b1730", "#1a2d55", "#e8f1ff", "#0b1730", "#e8f1ff", "#0b1730"
    CORES = {"vinho": "#ff6b6b", "amarelo": "#4cc9f0", "rosa": "#ffd166", "roxo": "#b18cff", "claro": "#80ed99",
             "terracota": "#ff6b6b", "mostarda": "#4cc9f0", "verde": "#80ed99", "azul": "#4cc9f0",
             "vermelho": "#ff6b6b", "laranja": "#ffa45b", "ciano": "#4cc9f0", "ambar": "#ffd166", "violeta": "#b18cff"}
    FRACO, BRILHO, VIZINHO = "#6f86b8", "#1a2d55", "#24396a"
    NOME_MARCA, TXT_CAP = "DUX TECH", "CAPÍTULO"
    FT, FL = "Outfit", "JetBrains Mono"
if MARCA == "futebol":
    # Futebol Raiz Filmes (30/12/2026): revista esportiva anos 80, igual ao longo (cenas_hf.py do futebolraiz-render).
    # Fundo creme com reticula, tinta quase preta. "amarelo" = destaque de numero (vermelho, para ler no creme).
    OC, OC2, TERRA, BORDA, PAPEL, TINTA = "#efe6d2", "#e3d8bf", "#f7f3ea", "#1e1a16", "#f7f3ea", "#1e1a16"
    CORES = {"vinho": "#3d5a8a", "amarelo": "#b5452f", "rosa": "#e8b931", "roxo": "#2f5d3a", "claro": "#e07b2e",
             "terracota": "#b5452f", "mostarda": "#e8b931", "verde": "#2f5d3a", "azul": "#3d5a8a",
             "vermelho": "#b5452f", "laranja": "#e07b2e"}
    FRACO, BRILHO, VIZINHO = "#8c8577", "#e8dcc0", "#d9ccb0"
    NOME_MARCA, TXT_CAP = "FUTEBOL RAIZ FILMES", "CAPÍTULO"
    FT, FL = "Oswald", "Oswald"
CLARO = MARCA in ("bvamr", "futebol")  # fundo claro: texto escuro, sem vinheta escura
TEXTO = TINTA if CLARO else PAPEL  # texto direto sobre o fundo
KB = TINTA if CLARO else "#ffffff"  # legenda palavra por palavra dos Shorts
QB, QT = (TINTA, PAPEL) if MARCA == "futebol" else (PAPEL, TINTA)  # caixa da citacao (futebol: escura, igual ao longo)
# caderno (BVAMR) e planta (tec): tudo e desenhado a caneta na hora (Vivus em modo manual, guiado pela timeline: deterministico)
CADERNO = MARCA == "bvamr" and os.environ.get("CADERNO", "1") == "1"
TEC = MARCA == "tec"  # Dux Tech: painel tecnico (decodifica, placar, isometrico, pixels); nada feito a mao
TRACO = PAPEL if MARCA == "tec" else TINTA  # cor da caneta: clara no fundo escuro
FLUBBER = "https://cdn.jsdelivr.net/npm/flubber@0.4.2/build/flubber.min.js"
VIVUS = "https://cdn.jsdelivr.net/npm/vivus@0.4.6/dist/vivus.min.js"


def _semente(txt):
    return sum((i + 1) * ord(ch) for i, ch in enumerate(str(txt)))


def rabisco_circulo(x, y, rx, ry, semente, voltas=1.06, n=72, abre=0.025):
    """circulo feito a mao: raio oscila de leve e a ponta passa um pouco do inicio, como caneta."""
    rnd = random.Random(semente)
    a0, f1, f2 = rnd.uniform(0, 6.283), rnd.uniform(0, 6.283), rnd.uniform(0, 6.283)
    pts = []
    for k in range(n + 1):
        a = a0 + 6.283 * voltas * k / n
        q = 1 + 0.03 * math.sin(3 * a + f1) + 0.015 * math.sin(7 * a + f2) + abre * k / n
        pts.append(f"{x + math.cos(a) * rx * q:.1f} {y + math.sin(a) * ry * q:.1f}")
    return "M" + " L".join(pts)


def rabisco_linha(x0, x1, y, semente, amp=7.0, n=28):
    """sublinhado feito a mao: leve ondulacao e subida no fim."""
    rnd = random.Random(semente)
    f = rnd.uniform(0, 6.283)
    pts = []
    for k in range(n + 1):
        fr = k / n
        pts.append(f"{x0 + (x1 - x0) * fr:.1f} {y + amp * math.sin(fr * 9 + f) * 0.6 + amp * 0.5 * math.sin(fr * 23 + f) * 0.4 - amp * 1.2 * fr:.1f}")
    return "M" + " L".join(pts)
ORDEM = ["vinho", "amarelo", "rosa", "roxo", "claro"]
CARD = 3.0


def fundo_css(u):
    """fundo de cena: grade escura (Dux Mundi/Dustlight) ou folha de caderno (BVAMR)."""
    if MARCA == "tec":
        return (f"background:{OC};background-image:linear-gradient({OC2} 2px, transparent 2px),linear-gradient(90deg, {OC2} 2px, transparent 2px),"
                f"linear-gradient(rgba(120,160,230,0.10) 1px, transparent 1px),linear-gradient(90deg, rgba(120,160,230,0.10) 1px, transparent 1px);"
                f"background-size:{200*u:.0f}px {200*u:.0f}px, {200*u:.0f}px {200*u:.0f}px, {40*u:.0f}px {40*u:.0f}px, {40*u:.0f}px {40*u:.0f}px;background-position:center center")
    if MARCA == "bvamr":
        return (f"background:{OC};background-image:linear-gradient(90deg, transparent {150*u:.0f}px, #f2a7a7 {150*u:.0f}px, #f2a7a7 {154*u:.0f}px, transparent {154*u:.0f}px),"
                f"linear-gradient({OC2} 2px, transparent 2px);background-size:100% 100%, 100% {64*u:.0f}px")
    if MARCA == "futebol":  # reticula de revista impressa
        return (f"background:{OC};background-image:radial-gradient(rgba(30,26,22,0.10) {1.4*u:.1f}px, transparent {1.9*u:.1f}px);"
                f"background-size:{8*u:.0f}px {8*u:.0f}px")
    return (f"background:{OC};background-image:linear-gradient({OC2} 2px, transparent 2px),linear-gradient(90deg, {OC2} 2px, transparent 2px);"
            f"background-size:{120*u:.0f}px {120*u:.0f}px;background-position:center center")

_P = None


def paises():
    global _P
    if _P is None:
        _P = json.load(open(f"{AQUI}/geo/paises.json"))
    return _P


_E = None


def estados():
    """estados/provincias (Natural Earth 1:50m, dominio publico): BRA, USA, CAN, RUS, CHN, IND, AUS, IDN, ZAF. Codigo ISO 3166-2 (ex.: BR-AC)."""
    global _E
    if _E is None:
        _E = json.load(open(f"{AQUI}/geo/estados.json"))
    return _E


def geo(code):
    return paises().get(code) or estados()[code]


def esc(s, up=False):
    s = str(s or "").strip()
    return html.escape(s.upper() if up else s)


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn" and (c.isalnum() or c.isspace()))).strip()


def fit(txt, maxw, size, k=0.55, minimo=24):
    n = max(len(str(txt)), 1)
    if MARCA == "futebol":  # Oswald e condensada: cabe mais letra na mesma largura
        k *= 0.74
    return int(max(minimo, min(size, maxw / (k * n))))


def cor(nome, i=0):
    return CORES.get(norm(nome), CORES[ORDEM[i % len(ORDEM)]])


def iso(c):
    c = str(c or "").strip().upper()
    return c if c in paises() or c in estados() else None


# ---------------- projecoes ----------------
A1, A2, A3, A4, M = 1.340264, -0.081106, 0.000893, 0.003796, math.sqrt(3) / 2
S = 1000.0


def ee(lon, lat):
    lam, phi = math.radians(lon), math.radians(lat)
    th = math.asin(M * math.sin(phi))
    t2 = th * th
    t6 = t2 * t2 * t2
    x = 2 * math.sqrt(3) * lam * math.cos(th) / (3 * (9 * A4 * t6 * t2 + 7 * A3 * t6 + 3 * A2 * t2 + A1))
    y = th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))
    return x * S, -y * S


def laea(lon0, lat0):
    l0, p0 = math.radians(lon0), math.radians(lat0)

    def f(lon, lat):
        lam, phi = math.radians(lon), math.radians(lat)
        c = 1 + math.sin(p0) * math.sin(phi) + math.cos(p0) * math.cos(phi) * math.cos(lam - l0)
        k = math.sqrt(2 / max(c, 1e-9))
        x = k * math.cos(phi) * math.sin(lam - l0)
        y = k * (math.cos(p0) * math.sin(phi) - math.sin(p0) * math.cos(phi) * math.cos(lam - l0))
        return x * 6371, -y * 6371  # km
    return f


def area(r):
    return abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def uniao(bs):
    bs = [b for b in bs if b]
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)] if bs else None


_EE = {}


def proj_ee(code):
    """aneis projetados em Equal Earth + bbox do 'corpo' do pais (sem ilhas pequenas e distantes)."""
    if code not in _EE:
        rr = geo(code)["r"]
        rr = json.loads(rr) if isinstance(rr, str) else rr
        rings = [[ee(lon, lat) for lon, lat in r] for r in rr]
        ar = [area(r) for r in rings]
        big = max(ar) if ar else 0
        corpo = [r for r, a in zip(rings, ar) if a >= 0.25 * big]
        _EE[code] = (rings, uniao([bbox(r) for r in corpo]), uniao([bbox(r) for r in rings]))
    return _EE[code]


def d_path(rings, q=1, mind=0.6):
    out = []
    for r in rings:
        pts, last = [], None
        for x, y in r:
            if last is None or abs(x - last[0]) + abs(y - last[1]) >= mind:
                pts.append(f"{x:.{q}f} {y:.{q}f}")
                last = (x, y)
        if len(pts) > 2:
            out.append("M" + "L".join(pts) + "Z")
    return "".join(out)


MUNDO = [-2750, -1380, 5500, 2760]


def ajusta_vb(b, W, H, pad=0.07, minw=260):
    """bbox -> viewBox [x, y, w, h] com folga e na proporcao da tela."""
    x0, y0, x1, y1 = b
    w, h = max(x1 - x0, minw * 0.6), max(y1 - y0, minw * 0.6 * H / W)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = w * (1 + 2 * pad), h * (1 + 2 * pad)
    if w / h < W / H:
        w = h * W / H
    else:
        h = w * H / W
    if w < minw:
        w, h = minw, minw * H / W
    if w > MUNDO[2]:
        w, h = MUNDO[2], MUNDO[2] * H / W
    return [cx - w / 2, cy - h / 2, w, h]


def vbs(v):
    return " ".join(f"{a:.1f}" for a in v)


def intersecta(b, v):
    return b and not (b[2] < v[0] or b[0] > v[0] + v[2] or b[3] < v[1] or b[1] > v[1] + v[3])


# ---------------- cena ----------------
class Cena:
    def __init__(s, pid, d, narr, vd, W, H, cam=None, assets=None):
        s.p, s.d, s.vd, s.W, s.H = pid, d, vd, W, H
        s.u = min(W, H) / 1080
        s.vert = H > W
        s.narr = norm(narr)
        s.back, s.front, s.js, s.n = [], [], [], 0
        s.topo = []  # legenda dos Shorts: fora da camera, sempre parada no lugar
        s.cam_in, s.cam_out = cam, cam  # viewBox de entrada/saida (para o voo continuo)
        s.assets = assets if assets is not None else set()
        s.pasta = PASTA[0]

    def T(s, gat, default):
        t = default
        g = norm(gat)
        if g and s.narr:
            k = s.narr.find(g)
            if k < 0 and len(g.split()) > 1:
                k = s.narr.find(" ".join(g.split()[:2]))
            if k >= 0:
                t = s.vd * k / max(len(s.narr), 1)
        return round(max(0.0, min(float(t), s.d - 1.0)), 2)

    def seq(s, n, ini=0.5, fim=None):
        fim = fim if fim is not None else max(ini + 0.5, s.d - 2.0)
        return [round(ini + (fim - ini) * k / max(n, 1), 2) for k in range(n)]

    def uid(s, base):
        s.n += 1
        return f"{s.p}-{base}{s.n}"

    def anim(s, el, t, de="{ opacity: 0, y: 30 }", para="{ opacity: 1, y: 0, duration: 0.45, ease: \"power3.out\" }"):
        s.js.append(f'tl.fromTo("#{el}", {de}, {para}, {t});')

    def desenhar(s, el, t, dur, tipo="oneByOne"):
        """traco aparecendo como caneta (Vivus manual): a timeline diz o quanto do desenho ja foi feito."""
        s.js.append(f'(() => {{ const v = new Vivus("{el}", {{ type: "{tipo}", start: "manual", duration: 100, pathTimingFunction: Vivus.EASE_OUT }}); '
                    f'v.setFrameProgress(0); const o = {{ p: 0 }}; tl.fromTo(o, {{ p: 0 }}, {{ p: 1, duration: {dur:.2f}, ease: "none", immediateRender: false, '
                    f'onUpdate: () => v.setFrameProgress(o.p) }}, {t:.2f}); }})();')

    def escrever(s, el, t, dur):
        """texto sendo escrito da esquerda para a direita (o elemento ja nasce com clip-path fechado)."""
        s.js.append(f'tl.fromTo("#{el}", {{ clipPath: "inset(-20% 100% -20% 0%)" }}, {{ clipPath: "inset(-20% -2% -20% 0%)", duration: {dur:.2f}, ease: "none", immediateRender: false }}, {t:.2f});')

    def bandeira(s, code):
        p = paises().get(code or "", {})
        i2 = p.get("iso2")
        if i2 and os.path.exists(f"{AQUI}/geo/bandeiras/{i2}.svg"):
            s.assets.add(i2)
            return f"assets/bandeiras/{i2}.svg"
        return None

    # ---------- texto ----------
    def legenda(s, txt, t):
        if not txt:
            return
        if TEC and not s.vert:
            return tec_legenda(s, txt, t)
        e = s.uid("leg")
        u = s.u
        fs = fit(txt, (s.W - 240 * u) , 46 * u, k=0.6, minimo=26 * u)
        top = s.H - (300 if s.vert else 150) * u
        s.front.append(f'<div id="{e}" style="position:absolute;left:0;top:{top:.0f}px;width:{s.W}px;text-align:center" data-layout-allow-overlap>'
                       f'<span id="{e}s" style="{"clip-path:inset(-20% 100% -20% 0%);" if CADERNO else ""}display:inline-block;padding:{10*u:.0f}px {30*u:.0f}px;background:{PAPEL};color:{TINTA};font-family:\'{FL}\';font-weight:800;font-size:{fs:.0f}px;letter-spacing:0.04em;border-left:{10*u:.0f}px solid {CORES["vinho"]}">{esc(txt, True)}</span></div>')
        if CADERNO:
            s.escrever(f"{e}s", t, min(1.2, 0.3 + 0.03 * len(txt)))
        else:
            s.anim(e, t, "{ opacity: 0, y: 40 }")

    # ---------- mapa ----------
    def plano_camera(s, ini, alvo, meio, focos):
        """movimentos da camera: voo de entrada, depois aproxima de cada foco (estado, cidade, rota) quando a fala chega
        nele, abre de novo se a cena demora, e nunca fica parada (deriva lenta entre os movimentos).
        Devolve [(t0, dur, vista_de, vista_para, ease)] e a vista final."""
        W, H = s.W, s.H
        mv = []
        if meio:
            mv += [(0.0, 0.9, ini, meio, "power2.in"), (0.9, 1.1, meio, alvo, "power2.out")]
            t = 2.0
        else:
            mv.append((0.0, 1.6, ini, alvo, "power2.inOut"))
            t = 1.6
        cur = alvo
        lado = 1 if sum(map(ord, s.p)) % 2 else -1  # direcao da deriva varia de cena para cena

        def deriva(v, dur, k=0):
            f = 1 - min(0.10, 0.011 * dur)
            dx = lado * (1 if k % 2 == 0 else -1) * v[2] * min(0.035, 0.004 * dur)
            w, h = v[2] * f, v[3] * f
            return [v[0] + (v[2] - w) / 2 + dx, v[1] + (v[3] - h) / 2, w, h]

        grupos = []
        for tf, b in sorted(focos, key=lambda x: x[0]):
            if grupos and tf - grupos[-1][0] < 1.8:
                grupos[-1][1] = uniao([grupos[-1][1], b])
            else:
                grupos.append([tf, b])
        minw = max(150, alvo[2] * 0.15)  # lugar pequeno (DF, cidade): chega bem perto
        n = 0
        pendente = False
        for tf, b in grupos:
            v = ajusta_vb(b, W, H, pad=0.45, minw=minw)
            if v[2] > alvo[2] * 0.8:
                continue  # o foco ja ocupa quase o quadro todo: aproximar nao muda nada
            t0 = max(t + 0.5, tf - 0.5)
            dm = min(1.3, s.d - 0.3 - t0)  # foco no fim da fala: movimento mais curto, mas acontece
            if dm < 0.7:
                pendente = True  # ainda vem destaque no fim: a camera fica perto, sem abrir
                break
            if cur is not alvo and t0 - t > 6.5:
                # muito tempo no mesmo foco: abre para o quadro geral no meio do caminho
                ta = t + 2.5
                vd = deriva(cur, ta - t, n)
                mv.append((t, ta - t, cur, vd, "none"))
                mv.append((ta, 1.4, vd, alvo, "power2.inOut"))
                cur, t, n = alvo, ta + 1.4, n + 1
            if abs(v[2] - cur[2]) < cur[2] * 0.15 and math.hypot(v[0] + v[2] / 2 - cur[0] - cur[2] / 2, v[1] + v[3] / 2 - cur[1] - cur[3] / 2) < cur[2] * 0.12:
                continue  # ja esta enquadrado: nao repete o movimento
            if t0 - t > 4.5:
                # espera longa: a camera ja vai chegando perto (meio caminho), sem ficar parada
                ta = t + min(2.2, (t0 - t) / 2 - 0.8)
                meio_v = [a + (b - a) * 0.5 for a, b in zip(cur, v)]
                vd = deriva(cur, ta - t, n)
                mv.append((t, ta - t, cur, vd, "none"))
                mv.append((ta, 1.6, vd, meio_v, "power2.inOut"))
                cur, t, n = meio_v, ta + 1.6, n + 1
            if t0 - t > 0.2:
                vd = deriva(cur, t0 - t, n)
                mv.append((t, t0 - t, cur, vd, "none"))
                cur, n = vd, n + 1
            mv.append((t0, dm, cur, v, "power2.inOut"))
            cur, t = v, t0 + dm
        resto = s.d - t
        if cur is alvo and resto > 5.0 and not pendente:
            ta = t + min(2.0, resto / 3)
            perto = deriva(alvo, 1, 0)
            perto = [perto[0] + perto[2] * 0.14, perto[1] + perto[3] * 0.14, perto[2] * 0.72, perto[3] * 0.72]
            vd = deriva(cur, ta - t, n)
            mv.append((t, ta - t, cur, vd, "none"))
            mv.append((ta, 1.8, vd, perto, "power2.inOut"))
            cur, t, n = perto, ta + 1.8, n + 1
            resto = s.d - t
        if not pendente and cur is not alvo and cur[2] < alvo[2] * 0.8 and resto > 5.0:
            ta = t + min(2.5, resto / 2)
            vd = deriva(cur, ta - t, n)
            mv.append((t, ta - t, cur, vd, "none"))
            mv.append((ta, 1.4, vd, alvo, "power2.inOut"))
            cur, t, n = alvo, ta + 1.4, n + 1
        if s.d - t > 0.1:
            vd = deriva(cur, s.d - t, n)
            mv.append((t, s.d - t, cur, vd, "none"))
            cur = vd
        return mv, cur

    def mapa(s, alvo_vb, codes_vis, destaques=(), pontos=(), setas=(), rotulos=(), mundo=False, focos=()):
        W, H, u = s.W, s.H, s.u
        ini = s.cam_in or [alvo_vb[0] - alvo_vb[2] * 0.6, alvo_vb[1] - alvo_vb[3] * 0.6, alvo_vb[2] * 2.2, alvo_vb[3] * 2.2]
        if mundo:
            ini = s.cam_in or MUNDO_VB(W, H)
        # voo: se os lugares estao longe, passa por uma vista que cobre os dois
        cx0, cy0 = ini[0] + ini[2] / 2, ini[1] + ini[3] / 2
        cx1, cy1 = alvo_vb[0] + alvo_vb[2] / 2, alvo_vb[1] + alvo_vb[3] / 2
        dist = math.hypot(cx1 - cx0, cy1 - cy0)
        meio = None
        if dist > 1.2 * max(ini[2], alvo_vb[2]):
            meio = ajusta_vb(uniao([[ini[0], ini[1], ini[0] + ini[2], ini[1] + ini[3]],
                                    [alvo_vb[0], alvo_vb[1], alvo_vb[0] + alvo_vb[2], alvo_vb[1] + alvo_vb[3]]]), W, H, pad=0.02)
        movs, fimv = s.plano_camera(ini, alvo_vb, meio, focos)
        s.cam_out = fimv
        vistas = [ini, alvo_vb, fimv] + ([meio] if meio else []) + [m[3] for m in movs]
        cobre = uniao([[v[0], v[1], v[0] + v[2], v[1] + v[3]] for v in vistas])
        cobre_v = [cobre[0], cobre[1], cobre[2] - cobre[0], cobre[3] - cobre[1]]
        k = alvo_vb[2] / W  # unidades do mapa por pixel na vista final
        k_min = min(v[2] for v in vistas) / W  # vista mais proxima: o contorno precisa de detalhe para ela
        mind = max(0.2, k_min * 1.2)
        escalaveis = []  # (id, x, y): rotulos e pontos que nao podem crescer junto com o zoom
        # grade de lat/lon
        grade = []
        for lon in range(-180, 181, 15):
            grade.append("M" + "L".join(f"{ee(lon, la)[0]:.0f} {ee(lon, la)[1]:.0f}" for la in range(-90, 91, 5)))
        for la in range(-75, 76, 15):
            grade.append("M" + "L".join(f"{ee(lo, la)[0]:.0f} {ee(lo, la)[1]:.0f}" for lo in range(-180, 181, 5)))
        terra = []
        for c in paises():
            rings, _, tudo = proj_ee(c)
            if intersecta(tudo, cobre_v):
                terra.append(d_path(rings, mind=mind))
        # divisas de estados dos paises em cena (quando a camera aproxima, a terra nao fica vazia)
        pv = set(codes_vis) | {geo(dq[0]).get("pais") for dq in destaques if dq[0] in estados()}
        divisas = []
        for ce, ve in estados().items():
            if ve.get("pais") in pv:
                rings, _, tudo = proj_ee(ce)
                if intersecta(tudo, cobre_v):
                    divisas.append(d_path(rings, mind=mind))
        sid = f"{s.p}-map"
        g = [f'<path d="{"".join(grade)}" fill="none" stroke="{OC2}" stroke-width="1.2" vector-effect="non-scaling-stroke"/>',
             f'<path d="{"".join(terra)}" fill="{TERRA}" stroke="{BORDA}" stroke-width="{1.4*u:.1f}" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>']
        if divisas:
            g.append(f'<path d="{"".join(divisas)}" fill="none" stroke="{FRACO}" stroke-width="{1.0*u:.1f}" stroke-opacity="0.55" stroke-dasharray="{4*u:.0f} {3*u:.0f}" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>')
        fs = lambda px: px * u * k  # noqa: E731  tamanho em px de tela -> unidades do mapa
        defs = []
        cores_usadas = {}
        for i, dq in enumerate(destaques):
            code, nome_cor, rot, t = dq[:4]
            troca = dq[4] if len(dq) > 4 else None  # (nova_cor, t): o territorio muda de dono
            rings, b, _ = proj_ee(code)
            e = s.uid("hl")
            dp = d_path(rings, mind=mind)
            if norm(nome_cor) == "disputado":
                # area disputada: listras vinho/amarelo que andam devagar
                pid = s.uid("hz")
                lw = fs(9)
                defs.append(f'<pattern id="{pid}" patternUnits="userSpaceOnUse" width="{lw*2:.2f}" height="{lw*2:.2f}" patternTransform="rotate(45) translate(0 0)">'
                            f'<rect width="{lw*2:.2f}" height="{lw*2:.2f}" fill="{CORES["vinho"]}"/><rect width="{lw:.2f}" height="{lw*2:.2f}" fill="{CORES["amarelo"]}"/></pattern>')
                c = f"url(#{pid})"
                s.js.append(f'tl.fromTo("#{pid}", {{ attr: {{ patternTransform: "rotate(45) translate(0 0)" }} }}, {{ attr: {{ patternTransform: "rotate(45) translate({lw*2*max(1, int(s.d)):.2f} 0)" }}, duration: {max(1.0, s.d - t):.2f}, ease: "none" }}, {t});')
            else:
                c = cor(nome_cor, i)
                # estado com a mesma cor do pais destacado em volta some dentro dele: troca para a proxima cor
                pai = geo(code).get("pais") if code in estados() else None
                if pai and cores_usadas.get(pai) == c:
                    c = next((CORES[o] for o in ORDEM if CORES[o] not in cores_usadas.values()), CORES["vinho"])
                cores_usadas[code] = c
            g.append(f'<path id="{e}" d="{dp}" fill="{c}" stroke="{PAPEL}" stroke-width="{2.5*u:.1f}" stroke-linejoin="round" vector-effect="non-scaling-stroke" opacity="0"/>')
            s.js.append(f'tl.fromTo("#{e}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: "power2.out" }}, {t});')
            s.js.append(f'tl.to("#{e}", {{ opacity: 0.82, duration: 0.35, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {t + 0.55});')
            if troca:
                nova, tt = troca
                tt = max(tt, t + 0.9)
                ef, eo = s.uid("hf"), s.uid("ho")
                # clarao branco, a cor muda e a fronteira se redesenha em volta
                g.append(f'<path id="{ef}" d="{dp}" fill="{PAPEL}" opacity="0"/>'
                         f'<path id="{eo}" d="{dp}" pathLength="1" fill="none" stroke="{CORES["amarelo"]}" stroke-width="{5*u:.1f}" stroke-linejoin="round" vector-effect="non-scaling-stroke" stroke-dasharray="1" stroke-dashoffset="1"/>')
                s.js.append(f'tl.fromTo("#{ef}", {{ opacity: 0 }}, {{ opacity: 0.9, duration: 0.18, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {tt});')
                s.js.append(f'tl.to("#{e}", {{ attr: {{ fill: "{cor(nova, i + 1)}" }}, duration: 0.6, ease: "power2.inOut" }}, {tt + 0.15});')
                s.js.append(f'tl.fromTo("#{eo}", {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 1.3, ease: "power2.inOut" }}, {tt + 0.1});')
                s.js.append(f'tl.to("#{eo}", {{ opacity: 0.35, duration: 0.6 }}, {tt + 1.5});')
        if defs:
            g.insert(0, "<defs>" + "".join(defs) + "</defs>")
        ocupado = []  # caixas [x0, y0, x1, y1] ja usadas por rotulos e pontos (nada se encavala)

        def bate(b):
            return sum(max(0, min(b[2], o[2]) - max(b[0], o[0])) * max(0, min(b[3], o[3]) - max(b[1], o[1])) for o in ocupado)

        for i, (txt, lat, lon, t) in enumerate(pontos):
            x, y = ee(lon, lat)
            ocupado.append([x - fs(16), y - fs(16), x + fs(16), y + fs(16)])
        nomes_pontos = {norm(str(pt[0])) for pt in pontos}
        for code, txt, t, forte in rotulos:
            if norm(str(txt)) in nomes_pontos:
                continue  # estado com o mesmo nome da cidade marcada (Rio de Janeiro): fica so o nome da cidade
            p = geo(code)
            x, y = ee(p["lx"], p["ly"])
            e = s.uid("rt")
            f = fs(36 if forte else 28)
            lw, lh = len(str(txt)) * f * 0.78, f * 1.1
            # se o centro do territorio ja tem um ponto, o nome do territorio sobe ou desce
            for dy in (0, -lh * 1.5, lh * 1.5, -lh * 2.8, lh * 2.8):
                if bate([x - lw / 2, y + dy - lh / 2, x + lw / 2, y + dy + lh / 2]) == 0:
                    break
            else:
                dy = 0
            y0 = y
            y += dy
            ocupado.append([x - lw / 2, y - lh / 2, x + lw / 2, y + lh / 2])
            g.append(f'<text id="{e}" x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="middle" font-family="{FL}" font-weight="800" font-size="{f:.2f}" letter-spacing="{f*0.06:.2f}" fill="{TINTA if forte else FRACO}" stroke="{TERRA if not forte else PAPEL}" stroke-width="{f*0.22:.2f}" paint-order="stroke" opacity="0">{esc(txt, True)}</text>')
            s.js.append(f'tl.fromTo("#{e}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {t});')
            escalaveis.append((e, x, y0))  # escala em volta do territorio: o deslocamento encolhe junto no zoom
        for i, (txt, lat, lon, t) in enumerate(pontos):
            x, y = ee(lon, lat)
            e = s.uid("pt")
            r = fs(13)
            f = fs(30)
            lw, lh = len(str(txt)) * f * 0.78, f * 1.1
            dx = r * 1.8
            limite = alvo_vb[0] + alvo_vb[2] * 0.96
            # posicao do nome: direita, esquerda, acima ou abaixo do ponto, a que nao bate em outro nome
            opcoes = [(x + dx, y, "start", [x + dx, y - lh / 2, x + dx + lw, y + lh / 2]),
                      (x - dx, y, "end", [x - dx - lw, y - lh / 2, x - dx, y + lh / 2]),
                      (x, y - r * 2.4, "middle", [x - lw / 2, y - r * 2.4 - lh / 2, x + lw / 2, y - r * 2.4 + lh / 2]),
                      (x, y + r * 2.6, "middle", [x - lw / 2, y + r * 2.6 - lh / 2, x + lw / 2, y + r * 2.6 + lh / 2])]
            opcoes = [o for o in opcoes if o[3][2] <= limite and o[3][0] >= alvo_vb[0] + alvo_vb[2] * 0.04] or opcoes
            tx, ty, anc, bx = min(opcoes, key=lambda o: (bate(o[3]), opcoes.index(o)))
            ocupado.append(bx)
            g.append(f'<g id="{e}" opacity="0"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*2.6:.2f}" fill="none" stroke="{CORES["vinho"]}" stroke-width="{r*0.35:.2f}" id="{e}r"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{CORES["vinho"]}" stroke="{PAPEL}" stroke-width="{r*0.4:.2f}"/>'
                     f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anc}" dominant-baseline="middle" font-family="{FL}" font-weight="800" font-size="{f:.2f}" fill="{TINTA}" stroke="{PAPEL}" stroke-width="{f*0.25:.2f}" paint-order="stroke">{esc(txt, True)}</text></g>')
            s.js.append(f'tl.fromTo("#{e}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t});')
            escalaveis.append((e, x, y))
            rep_n = max(0, int((s.d - t - 1.2) / 1.8))
            s.js.append(f'tl.fromTo("#{e}r", {{ attr: {{ r: {r:.2f} }}, opacity: 1 }}, {{ attr: {{ r: {r*3.2:.2f} }}, opacity: 0, duration: 1.1, ease: "power2.out", repeat: {rep_n}, repeatDelay: 0.7 }}, {t});')
        for i, (de, para, rot, t) in enumerate(setas):
            x0, y0 = ee(de[1], de[0])
            x1, y1 = ee(para[1], para[0])
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            nx, ny = -(y1 - y0), x1 - x0
            cxq, cyq = mx + nx * 0.22, my + ny * 0.22
            e = s.uid("st")
            sw = fs(7)
            ang = math.degrees(math.atan2(y1 - cyq, x1 - cxq))
            h = fs(26)
            g.append(f'<path id="{e}" d="M{x0:.1f} {y0:.1f}Q{cxq:.1f} {cyq:.1f} {x1:.1f} {y1:.1f}" pathLength="1" fill="none" stroke="{CORES["amarelo"]}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1"/>'
                     f'<path id="{e}h" d="M0 0L{-h:.2f} {-h*0.55:.2f}L{-h:.2f} {h*0.55:.2f}Z" fill="{CORES["amarelo"]}" stroke="{TINTA}" stroke-width="{sw*0.3:.2f}" transform="translate({x1:.1f} {y1:.1f}) rotate({ang:.1f})" opacity="0"/>')
            s.js.append(f'tl.fromTo("#{e}", {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 1.4, ease: "power2.inOut" }}, {t});')
            s.js.append(f'tl.fromTo("#{e}h", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {t + 1.3});')
            if rot:
                f = fs(28)
                er = s.uid("str")
                g.append(f'<text id="{er}" x="{cxq:.1f}" y="{cyq:.1f}" text-anchor="middle" font-family="{FL}" font-weight="800" font-size="{f:.2f}" fill="{CORES["amarelo"]}" stroke="{OC}" stroke-width="{f*0.3:.2f}" paint-order="stroke" opacity="0">{esc(rot, True)}</text>')
                s.js.append(f'tl.fromTo("#{er}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t + 0.8});')
        s.back.append(f'<svg id="{sid}" viewBox="{vbs(ini)}" preserveAspectRatio="xMidYMid slice" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px">{"".join(g)}</svg>')
        # rotulos e pontos crescem so um pouco quando a camera aproxima (senao viram letreiro gigante)
        esc_k = lambda v: (v[2] / alvo_vb[2]) ** 0.78  # noqa: E731
        for e, x, y in escalaveis:
            s.js.append(f'tl.set("#{e}", {{ scale: {esc_k(ini):.4f}, svgOrigin: "{x:.1f} {y:.1f}" }}, 0);')
        for t0, dur, v0, v1, ease in movs:
            s.js.append(f'tl.fromTo("#{sid}", {{ attr: {{ viewBox: "{vbs(v0)}" }} }}, {{ attr: {{ viewBox: "{vbs(v1)}" }}, duration: {dur:.2f}, ease: "{ease}", immediateRender: false }}, {t0:.2f});')
            if abs(esc_k(v0) - esc_k(v1)) > 0.01:
                for e, x, y in escalaveis:
                    s.js.append(f'tl.fromTo("#{e}", {{ scale: {esc_k(v0):.4f} }}, {{ scale: {esc_k(v1):.4f}, svgOrigin: "{x:.1f} {y:.1f}", duration: {dur:.2f}, ease: "{ease}", immediateRender: false }}, {t0:.2f});')
        return movs[1][0] if meio else 1.6

    # ---------- legenda palavra por palavra (Shorts) ----------
    def karaoke(s, texto):
        """blocos de ate 3 palavras no topo; a palavra falada fica amarela. Tempo proporcional ao tamanho das palavras."""
        ws = [w for w in re.split(r"\s+", str(texto or "").strip()) if w]
        if not ws:
            return
        u, W = s.u, s.W
        pesos = [len(re.sub(r"[^\w]", "", w)) + 2 + (4 if re.search(r"[.,;:!?]$", w) else 0) for w in ws]
        tot = sum(pesos)
        ini, acc = [], 0.0
        for pz in pesos:
            ini.append(round(0.05 + s.vd * acc / tot, 2))
            acc += pz
        blocos, cur = [], []
        for i, w in enumerate(ws):
            cur.append(i)
            if len(cur) == 3 or re.search(r"[.,;:!?]$", w) or i == len(ws) - 1:
                blocos.append(cur)
                cur = []
        for bi, b in enumerate(blocos):
            e = s.uid("kb")
            t0 = ini[b[0]]
            t1 = ini[blocos[bi + 1][0]] if bi + 1 < len(blocos) else s.d
            txt = " ".join(ws[i] for i in b)
            fs = fit(txt, W - 140 * u, 92 * u, k=0.62, minimo=54 * u)
            spans = "".join(f'<span id="{e}w{j}" style="color:{KB}">{esc(ws[i], True)} </span>' for j, i in enumerate(b))
            s.topo.append(f'<div id="{e}" style="position:absolute;left:{70*u:.0f}px;top:{250*u:.0f}px;width:{W - 140*u:.0f}px;text-align:center;'
                           f'font-family:\'{FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.1;-webkit-text-stroke:{9*u:.0f}px {OC};paint-order:stroke fill;opacity:0" data-layout-allow-overlap>{spans}</div>')
            s.js.append(f'tl.set("#{e}", {{ opacity: 1 }}, {t0});')
            s.js.append(f'tl.fromTo("#{e}", {{ scale: 0.85 }}, {{ scale: 1, duration: 0.12, ease: "back.out(2)" }}, {t0});')
            if t1 < s.d:
                s.js.append(f'tl.set("#{e}", {{ opacity: 0 }}, {t1});')
            for j, i in enumerate(b):
                s.js.append(f'tl.set("#{e}w{j}", {{ color: "{CORES["amarelo"]}" }}, {ini[i]});')
                if j + 1 < len(b):
                    s.js.append(f'tl.set("#{e}w{j}", {{ color: "{KB}" }}, {ini[b[j + 1]]});')

    # ---------- html ----------
    def html(s, fundo=True, mov=True):
        """mov: a cena inteira se aproxima devagar com uma leve deriva (camera viva); o fundo anda sempre."""
        u = s.u
        lado = 1 if sum(map(ord, s.p)) % 2 else -1
        grade = ""
        if fundo:
            m = 120 * u
            grade = f'<div id="{s.p}-grade" style="position:absolute;left:{-m:.0f}px;top:{-m:.0f}px;width:{s.W + 2*m:.0f}px;height:{s.H + 2*m:.0f}px;{fundo_css(u)}"></div>'
            if mov:
                s.js.append(f'tl.fromTo("#{s.p}-grade", {{ x: 0, y: 0 }}, {{ x: {lado * m * 0.5:.0f}, y: {-m * 0.3:.0f}, duration: {s.d:.2f}, ease: "none" }}, 0);')
        if fundo and TEC:
            sc = f"{s.p}-scan"
            grade += (f'<div id="{sc}" style="position:absolute;left:0;top:{-200*u:.0f}px;width:{s.W}px;height:{180*u:.0f}px;'
                      f'background:linear-gradient(transparent, rgba(76,201,240,0.07), transparent)"></div>')
            s.js.append(f'tl.fromTo("#{sc}", {{ y: 0 }}, {{ y: {s.H + 400*u:.0f}, duration: {max(2.0, s.d):.2f}, ease: "none" }}, 0);')
            rnd = random.Random(_semente(s.p))
            for k in range(7):
                gx = s.W / 2 + rnd.randint(-4, 4) * 200 * u
                gy = s.H / 2 + rnd.randint(-2, 2) * 200 * u
                en = f"{s.p}-no{k}"
                grade += f'<div id="{en}" style="position:absolute;left:{gx - 6*u:.0f}px;top:{gy - 6*u:.0f}px;width:{12*u:.0f}px;height:{12*u:.0f}px;background:{CORES["amarelo"]};opacity:0;box-shadow:0 0 {14*u:.0f}px {CORES["amarelo"]}"></div>'
                s.js.append(f'tl.fromTo("#{en}", {{ opacity: 0 }}, {{ opacity: 0.8, duration: 0.4, yoyo: true, repeat: {max(1, int(s.d / 1.6))}, repeatDelay: {0.6 + 0.2 * k:.1f}, ease: "sine.inOut" }}, {0.2 + 0.37 * k:.2f});')
        conteudo = s.back + s.front
        if mov and conteudo:
            conteudo = [f'<div id="{s.p}-cam" style="position:absolute;left:0;top:0;width:{s.W}px;height:{s.H}px">' + "\n".join(conteudo) + "</div>"]
            z = 1 + min(0.07, 0.006 * s.d)
            s.js.append(f'tl.fromTo("#{s.p}-cam", {{ scale: 1, x: 0, y: 0 }}, {{ scale: {z:.3f}, x: {lado * 22 * u:.0f}, y: {-10 * u:.0f}, duration: {s.d:.2f}, ease: "sine.inOut" }}, 0);')
        body = "\n    ".join(([grade] if grade else []) + conteudo + s.topo)
        return f"""<template>
  <style>#root {{ position: absolute; inset: 0; background: {OC}; overflow: hidden; }}</style>
  <div id="root" data-composition-id="{s.p}" data-width="{s.W}" data-height="{s.H}">
    {body}
    {"" if CLARO else f'<div style="position:absolute;inset:0;box-shadow:inset 0 0 {220*s.u:.0f}px rgba(5,12,20,0.55);pointer-events:none" data-layout-ignore></div>'}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + j for j in s.js).strip()}
    window.__timelines["{s.p}"] = tl;
  </script>
</template>
"""


def MUNDO_VB(W, H):
    return ajusta_vb([-2700, -1150, 2700, 1350], W, H, pad=0.0)


def lst(v, n):
    return [x for x in (v if isinstance(v, list) else []) if x][:n]


def coord(v):
    if isinstance(v, (list, tuple)) and len(v) == 2:
        lat, lon = float(v[0]), float(v[1])
        if -90 <= lat <= 90 and -180 <= lon <= 180:
            return lat, lon
    if isinstance(v, dict):
        return coord([v.get("lat"), v.get("lon")])
    raise ValueError(f"coordenada ruim {v!r}")


# ---------------- tipos ----------------
def t_mapa(c, d):
    codes = [x for x in (iso(p) for p in lst(d.get("paises"), 8)) if x]
    des = [(iso(h.get("pais")), h.get("cor"), h.get("rotulo"), h.get("gatilho"), h.get("vira") if isinstance(h.get("vira"), dict) else None)
           for h in lst(d.get("destaques"), 5) if isinstance(h, dict)]
    des = [h for h in des if h[0]]
    pts = []
    for p in lst(d.get("pontos"), 5):
        lat, lon = coord([p.get("lat"), p.get("lon")])
        pts.append((p.get("nome"), lat, lon, p.get("gatilho")))
    sts = []
    for st in lst(d.get("setas"), 3):
        sts.append((coord(st.get("de")), coord(st.get("para")), st.get("rotulo"), st.get("gatilho")))
    bs = [proj_ee(x)[1] for x in codes + [h[0] for h in des]]
    # estado sozinho fica pequeno demais: inclui o pais dele no enquadramento
    bs += [proj_ee(geo(h[0])["pais"])[1] for h in des if h[0] in estados() and geo(h[0]).get("pais") in paises() and not codes]
    bs += [[ee(lon, lat)[0], ee(lon, lat)[1]] * 2 for _, lat, lon, _ in pts]
    for de, pa, _, _ in sts:
        bs += [[*ee(de[1], de[0])] * 2, [*ee(pa[1], pa[0])] * 2]
    if not bs:
        raise ValueError("mapa sem paises")
    alvo = ajusta_vb(uniao(bs), c.W, c.H)
    tf = 1.7
    ts = c.seq(len(des) + len(pts) + len(sts), ini=tf)
    k = iter(ts)
    destaques = []
    for code, cr, rot, g, vira in des:
        t0 = max(tf, c.T(g, next(k)))
        troca = (vira.get("cor"), max(t0 + 0.9, c.T(vira.get("gatilho"), t0 + 2.5))) if vira else None
        destaques.append((code, cr, rot, t0, troca) if troca else (code, cr, rot, t0))
    pontos = [(n, la, lo, max(tf, c.T(g, next(k)))) for n, la, lo, g in pts]
    setas = [(de, pa, r, max(tf, c.T(g, next(k)))) for de, pa, r, g in sts]
    # rotulo dos paises: destacados (forte) e os do enquadramento (fraco), so se cabem na vista
    rot = []
    vistos = set()
    for code, _, r, t, *_ in destaques:
        rot.append((code, r or geo(code)[LG], t + 0.2, True))
        vistos.add(code)
    for code in codes:
        if code not in vistos:
            b = proj_ee(code)[1]
            if (b[2] - b[0]) > alvo[2] * 0.06:
                rot.append((code, geo(code)[LG], tf, False))
                vistos.add(code)
    # focos da camera: cada destaque, ponto ou seta, no momento em que a fala chega nele
    focos = [(h[3], proj_ee(h[0])[1]) for h in destaques]
    focos += [(t, [*ee(lo, la)] * 2) for _, la, lo, t in pontos]
    focos += [(t, uniao([[*ee(de[1], de[0])] * 2, [*ee(pa[1], pa[0])] * 2])) for de, pa, _, t in setas]
    c.mapa(alvo, codes, destaques, pontos, setas, rot, focos=focos)
    c.legenda(d.get("legenda"), max(tf, c.T(d.get("legenda_gatilho"), tf + 0.3)))


def t_mundo(c, d):
    des = [(iso(h.get("pais")), h.get("cor"), None, h.get("gatilho")) for h in lst(d.get("destaques"), 8) if isinstance(h, dict)]
    des = [h for h in des if h[0]]
    alvo = MUNDO_VB(c.W, c.H)
    ts = c.seq(len(des), ini=1.0)
    destaques = [(code, cr or "terracota", None, max(0.8, c.T(g, t))) for (code, cr, _, g), t in zip(des, ts)]
    # mundo: todos os destaques com a mesma cor de destaque, salvo se o roteiro pediu outra
    c.cam_in = c.cam_in or alvo
    c.mapa(alvo, [], destaques, mundo=True)
    c.legenda(d.get("legenda"), 1.0)


def contorno_local(code):
    p = geo(code)
    f = laea(p["lx"], p["ly"])
    rings = [[f(lon, lat) for lon, lat in r] for r in p["r"]]
    ar = [area(r) for r in rings]
    big = max(ar)
    rings = [r for r, a in zip(rings, ar) if a >= 0.003 * big]
    return rings, bbox([pt for r in rings for pt in r])


def desenha(c, rings, sx, ox, oy, b, cor_, t, el):
    """desenha aneis (km) escalados por sx com o canto (b[0], b[1]) em (ox, oy) px."""
    rr = [[((x - b[0]) * sx + ox, (y - b[1]) * sx + oy) for x, y in r] for r in rings]
    d = d_path(rr, mind=1.0)
    u = c.u
    c.back.append(f'<svg style="position:absolute;left:0;top:0;width:{c.W}px;height:{c.H}px" viewBox="0 0 {c.W} {c.H}">'
                  f'<path id="{el}f" d="{d}" fill="{cor_}" opacity="0"/>'
                  f'<path id="{el}" d="{d}" pathLength="1" fill="none" stroke="{PAPEL}" stroke-width="{5*u:.1f}" stroke-linejoin="round" stroke-dasharray="1" stroke-dashoffset="1"/></svg>')
    c.js.append(f'tl.fromTo("#{el}", {{ attr: {{ "stroke-dashoffset": 1 }} }}, {{ attr: {{ "stroke-dashoffset": 0 }}, duration: 1.6, ease: "power2.inOut" }}, {t});')
    c.js.append(f'tl.fromTo("#{el}f", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, {t + 1.2});')


def t_silhueta(c, d):
    code = iso(d.get("pais"))
    if not code:
        raise ValueError("pais")
    rings, b = contorno_local(code)
    u, W, H = c.u, c.W, c.H
    num, leg = d.get("numero"), d.get("legenda")
    if c.vert:
        box = (100 * u, 450 * u, W - 200 * u, H * 0.33)
    else:
        box = (120 * u, 110 * u, (W * 0.55 if num else W - 240 * u), H - 260 * u)
    bw, bh = b[2] - b[0], b[3] - b[1]
    sx = min(box[2] / bw, box[3] / bh)
    ox = box[0] + (box[2] - bw * sx) / 2
    oy = box[1] + (box[3] - bh * sx) / 2
    t = c.T(d.get("gatilho"), 0.3)
    desenha(c, rings, sx, ox, oy, b, cor(d.get("cor"), 0), min(t, 0.4), c.uid("sil"))
    nome = geo(code)[LG]
    e = c.uid("nm")
    if c.vert:
        tx, ty, tw, al = 0, box[1] + box[3] + 190 * u, W, "center"
    else:
        tx, ty, tw, al = W * 0.6, H * 0.30, W * 0.36, "left"
    band = c.bandeira(code)
    bimg = f'<img src="{band}" style="width:{150*u:.0f}px;height:{112*u:.0f}px;border:{4*u:.0f}px solid {PAPEL};display:block;margin:{"0 auto" if c.vert else "0"} {20*u:.0f}px"/>' if band else ""
    c.front.append(f'<div id="{e}" style="position:absolute;left:{tx:.0f}px;top:{ty - (150*u if c.vert else 0):.0f}px;width:{tw:.0f}px;text-align:{al}">{bimg}'
                   f'<div style="font-family:\'{FL}\';font-weight:800;font-size:{fit(nome, tw, 64*u, k=0.62):.0f}px;letter-spacing:0.12em;color:{TEXTO}">{esc(nome, True)}</div></div>')
    c.anim(e, 1.0)
    if num:
        e = c.uid("num")
        c.front.append(f'<div id="{e}" style="position:absolute;left:{tx:.0f}px;top:{ty + (110 if c.vert else (250 if band else 150))*u:.0f}px;width:{tw:.0f}px;text-align:{al};font-family:\'{FT}\';font-weight:900;font-size:{fit(num, tw, 150*u, k=0.62):.0f}px;line-height:1;color:{CORES["amarelo"]}">{esc(num, True)}</div>')
        c.anim(e, max(1.4, c.T(d.get("gatilho"), 1.4)), "{ opacity: 0, scale: 0.6 }", '{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.7)" }')
    if leg:
        c.legenda(leg, 1.8)


def t_comparar(c, d):
    a, b_ = iso(d.get("a")), iso(d.get("b"))
    if not a or not b_:
        raise ValueError("comparar")
    ra, ba = contorno_local(a)
    rb, bb = contorno_local(b_)
    u, W, H = c.u, c.W, c.H
    if c.vert:
        slots = [(90 * u, 450 * u, W - 180 * u, H * 0.25), (90 * u, 450 * u + H * 0.32, W - 180 * u, H * 0.25)]
    else:
        slots = [(110 * u, 120 * u, W / 2 - 170 * u, H - 420 * u), (W / 2 + 60 * u, 120 * u, W / 2 - 170 * u, H - 420 * u)]
    sx = min(min(s[2] / (bx[2] - bx[0]), s[3] / (bx[3] - bx[1])) for s, bx in zip(slots, (ba, bb)))
    t = c.T(d.get("gatilho"), 0.3)
    for i, (code, rings, bx, sl) in enumerate(((a, ra, ba, slots[0]), (b_, rb, bb, slots[1]))):
        w, h = (bx[2] - bx[0]) * sx, (bx[3] - bx[1]) * sx
        ox, oy = sl[0] + (sl[2] - w) / 2, sl[1] + (sl[3] - h) / 2
        desenha(c, rings, sx, ox, oy, bx, CORES[ORDEM[i]], min(t, 0.3) + 0.5 * i, c.uid("cmp"))
        nome = geo(code)[LG]
        e = c.uid("cn")
        band = c.bandeira(code)
        y = sl[1] + sl[3] + 20 * u
        bimg = f'<img src="{band}" style="width:{72*u:.0f}px;height:{54*u:.0f}px;border:{3*u:.0f}px solid {PAPEL};vertical-align:middle;margin-right:{16*u:.0f}px"/>' if band else ""
        c.front.append(f'<div id="{e}" style="position:absolute;left:{sl[0]:.0f}px;top:{y:.0f}px;width:{sl[2]:.0f}px;text-align:center;white-space:nowrap">{bimg}'
                       f'<span style="vertical-align:middle;font-family:\'{FL}\';font-weight:800;font-size:{fit(nome, sl[2] - 120*u, 50*u, k=0.66):.0f}px;letter-spacing:0.1em;color:{TEXTO}">{esc(nome, True)}</span></div>')
        c.anim(e, 1.2 + 0.5 * i)
    c.legenda(d.get("legenda"), 2.4)


def t_bandeiras(c, d):
    its = [x for x in lst(d.get("itens"), 3) if iso(x.get("pais"))]
    if not its:
        raise ValueError("bandeiras")
    u, W, H = c.u, c.W, c.H
    n = len(its)
    ts = c.seq(n, ini=0.3)
    for i, (it, tt) in enumerate(zip(its, ts)):
        code = iso(it["pais"])
        tt = c.T(it.get("gatilho"), tt) if i else min(0.5, c.T(it.get("gatilho"), tt))
        band = c.bandeira(code)
        if c.vert:
            fw = 380 * u
            x, y = (W - fw) / 2, 470 * u + (H - 470 * u - n * 480 * u) / 2 + i * 480 * u
        else:
            fw = min(480 * u, (W - 300 * u) / n - 60 * u)
            x, y = (W - n * fw - (n - 1) * 80 * u) / 2 + i * (fw + 80 * u), H * 0.26
        txt = it.get("texto") or geo(code)[LG]
        e = c.uid("bd")
        img = f'<img src="{band}" style="width:{fw:.0f}px;height:{fw*0.75:.0f}px;border:{6*u:.0f}px solid {PAPEL};display:block;box-shadow:0 {14*u:.0f}px {30*u:.0f}px rgba(0,0,0,0.45)"/>' if band else ""
        c.front.append(f'<div id="{e}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{fw:.0f}px;text-align:center">{img}'
                       f'<div style="margin-top:{22*u:.0f}px;font-family:\'{FL}\';font-weight:800;font-size:{fit(txt, fw, 44*u, k=0.62):.0f}px;letter-spacing:0.08em;color:{TEXTO}">{esc(txt, True)}</div></div>')
        c.anim(e, tt, "{ opacity: 0, y: 60, rotation: -4 }", '{ opacity: 1, y: 0, rotation: 0, duration: 0.55, ease: "back.out(1.5)" }')


def t_numero(c, d):
    if TEC and not c.vert:
        return tec_numero(c, d)
    num = d.get("numero")
    if not num:
        raise ValueError("numero")
    u, W, H = c.u, c.W, c.H
    tg = c.T(d.get("gatilho"), 0.4)
    t = min(tg, 0.6)  # numero entra logo (nada de tela vazia); a contagem termina quando a fala chega nele
    # o contador comeca a rolar assim que o numero entra (nunca fica parado em "000") e assenta quando a fala chega nele
    tr = max(t + 0.15, tg - 6.0)
    rola = max(1.1, min(6.0, tg - tr))
    code = iso(d.get("pais"))
    band = c.bandeira(code) if code else None
    if band:
        e = c.uid("nb")
        c.front.append(f'<img id="{e}" src="{band}" style="position:absolute;left:{(W - 200*u)/2:.0f}px;top:{H*0.5 - 330*u:.0f}px;width:{200*u:.0f}px;height:{150*u:.0f}px;border:{5*u:.0f}px solid {PAPEL}"/>')
        c.anim(e, max(0, t - 0.3))
    e = c.uid("n")
    fs = fit(num, W - 200*u, 260*u, k=0.62)
    txt = str(num).strip().upper()
    # contador mecanico: cada digito e uma fita 0-9 que rola ate o valor (so transform, deterministico)
    ano = re.fullmatch(r"(1[0-9]|20)\d\d", txt) is not None
    partes, nd = [], 0
    digitos = [i for i, ch in enumerate(txt) if ch.isdigit()]
    for i, ch in enumerate(txt):
        if ch.isdigit() and not (ano and i < 2):
            v = int(ch)
            pos = len(digitos) - 1 - digitos.index(i)  # 0 = unidade
            voltas = 1 + min(pos, 3)
            fita = "".join(f"<span style='display:block;height:1em'>{k % 10}</span>" for k in range(voltas * 10 + v + 1))
            ed = f"{e}d{nd}"
            nd += 1
            partes.append(f"<span style='display:inline-block;height:1em;line-height:1;overflow:hidden;clip-path:inset(0);vertical-align:top'><span id='{ed}' style='display:block'>{fita}</span></span>")
            c.js.append(f'tl.fromTo("#{ed}", {{ y: 0 }}, {{ y: "-{voltas * 10 + v}em", duration: {rola + 0.15 * min(pos, 3):.2f}, ease: "{"power3.out" if rola < 2 else "power2.inOut"}" }}, {tr:.2f});')
        else:
            partes.append(esc(ch) if ch != " " else "&nbsp;")
    c.front.append(f'<div id="{e}" style="position:absolute;left:0;top:{H*0.5 - 140*u:.0f}px;width:{W}px;text-align:center;font-family:\'{FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1;height:1em;color:{CORES["amarelo"]};font-variant-numeric:lining-nums tabular-nums">{"".join(partes)}</div>')
    c.anim(e, t, "{ opacity: 0, scale: 0.7 }", '{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)" }')
    # empurrao lento ate o fim da cena e barra que cresce embaixo do numero
    if c.d > t + 1.8:
        c.js.append(f'tl.to("#{e}", {{ scale: 1.06, duration: {c.d - t - 0.6:.2f}, ease: "none" }}, {t + 0.6});')
    leg = d.get("legenda")
    if CADERNO:
        ec = c.uid("ncirc")
        cy = H * 0.5 - 140 * u + fs * 0.5
        rx = min(W * 0.4, len(txt) * fs * 0.34 + 90 * u)
        c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}"><g id="{ec}" fill="none" stroke="{CORES["vinho"]}" stroke-width="{10 * u:.1f}" stroke-linecap="round">'
                       f'<path d="{rabisco_circulo(W / 2, cy - fs * 0.04, rx, fs * 0.6, _semente(ec), voltas=1.12, abre=0.06)}"/></g></svg>')
        c.desenhar(ec, max(t + 0.5, tr + rola - 0.4), 0.8)
        if leg:
            el2 = c.uid("nsub")
            lw = min(W - 300 * u, len(str(leg)) * 54 * u * 0.62)
            c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}"><g id="{el2}" fill="none" stroke="{CORES["rosa"]}" stroke-width="{9 * u:.1f}" stroke-linecap="round">'
                           f'<path d="{rabisco_linha(W / 2 - lw / 2, W / 2 + lw / 2, H * 0.5 + 240 * u, _semente(el2), 6 * u)}"/></g></svg>')
            c.desenhar(el2, t + 1.2, 0.5)
    else:
        eb = c.uid("nbar")
        c.front.append(f'<div id="{eb}" style="position:absolute;left:{W/2 - 220*u:.0f}px;top:{H*0.5 + 125*u:.0f}px;width:{440*u:.0f}px;height:{8*u:.0f}px;background:{CORES["vinho"]};transform-origin:left center"></div>')
        c.js.append(f'tl.fromTo("#{eb}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 1.2, ease: "power2.out" }}, {t + 0.2});')
    if leg:
        e = c.uid("nl")
        if CADERNO:
            c.front.append(f'<div id="{e}" style="position:absolute;left:{100*u:.0f}px;top:{H*0.5 + 160*u:.0f}px;width:{W - 200*u:.0f}px;text-align:center;font-family:\'{FL}\';font-weight:800;font-size:{fit(leg, W - 200*u, 54*u, k=0.62):.0f}px;letter-spacing:0.1em;color:{TEXTO}">'
                           f'<span id="{e}s" style="display:inline-block;clip-path:inset(-20% 100% -20% 0%)">{esc(leg, True)}</span></div>')
            c.escrever(f"{e}s", t + 0.4, min(1.2, 0.3 + 0.03 * len(str(leg))))
        else:
            c.front.append(f'<div id="{e}" style="position:absolute;left:{100*u:.0f}px;top:{H*0.5 + 160*u:.0f}px;width:{W - 200*u:.0f}px;text-align:center;font-family:\'{FL}\';font-weight:800;font-size:{fit(leg, W - 200*u, 54*u, k=0.62):.0f}px;letter-spacing:0.1em;color:{TEXTO}">{esc(leg, True)}</div>')
            c.anim(e, t + 0.4)


def t_linha(c, d):
    its = lst(d.get("itens"), 4)
    if len(its) < 2:
        raise ValueError("linha")
    u, W, H = c.u, c.W, c.H
    n = len(its)
    ts = c.seq(n, ini=0.4)
    if c.vert:
        x0 = 220 * u
        c.back.append(f'<div id="{c.p}-eixo" style="position:absolute;left:{x0:.0f}px;top:{H*0.27:.0f}px;width:{8*u:.0f}px;height:{H*0.55:.0f}px;background:{TEXTO};transform-origin:top center"></div>')
        c.js.append(f'tl.fromTo("#{c.p}-eixo", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.8, ease: "power2.inOut" }}, 0.1);')
    else:
        c.back.append(f'<div id="{c.p}-eixo" style="position:absolute;left:{160*u:.0f}px;top:{H*0.5:.0f}px;width:{W - 320*u:.0f}px;height:{8*u:.0f}px;background:{TEXTO};transform-origin:left center"></div>')
        c.js.append(f'tl.fromTo("#{c.p}-eixo", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.8, ease: "power2.inOut" }}, 0.1);')
    marcas = []
    for i, (it, tt) in enumerate(zip(its, ts)):
        e = c.uid("ano")
        ano, leg = str(it.get("ano") or ""), str(it.get("legenda") or "")
        dot = f'<div style="width:{40*u:.0f}px;height:{40*u:.0f}px;border-radius:50%;background:{CORES[ORDEM[i % 5]]};border:{6*u:.0f}px solid {TEXTO};{"" if c.vert else "margin:0 auto;"}"></div>'
        if c.vert:
            y = H * 0.27 + (H * 0.55) * (i + 0.5) / n - 60 * u
            c.front.append(f'<div id="{e}" style="position:absolute;left:{x0 - 16*u:.0f}px;top:{y:.0f}px;display:flex;align-items:center;gap:{30*u:.0f}px">{dot}'
                           f'<div><div style="font-family:\'{FT}\';font-weight:900;font-size:{100*u:.0f}px;line-height:1;color:{CORES["amarelo"]}">{esc(ano)}</div>'
                           f'<div style="font-family:\'{FL}\';font-weight:800;font-size:{fit(leg, W - 420*u, 44*u, k=0.62):.0f}px;color:{TEXTO};letter-spacing:0.06em">{esc(leg, True)}</div></div></div>')
        else:
            w = (W - 320 * u) / n
            x = 160 * u + i * w
            c.front.append(f'<div id="{e}" style="position:absolute;left:{x:.0f}px;top:{H*0.5 - 16*u:.0f}px;width:{w:.0f}px;text-align:center">{dot}'
                           f'<div style="margin-top:{24*u:.0f}px;font-family:\'{FT}\';font-weight:900;font-size:{fit(ano, w, 110*u, k=0.6):.0f}px;line-height:1;color:{CORES["amarelo"]}">{esc(ano)}</div>'
                           f'<div style="margin-top:{10*u:.0f}px;font-family:\'{FL}\';font-weight:800;font-size:{fit(leg, w - 30*u, 38*u, k=0.62):.0f}px;color:{TEXTO};letter-spacing:0.06em">{esc(leg, True)}</div></div>')
        ti = c.T(it.get("gatilho"), tt) if i else min(0.6, c.T(it.get("gatilho"), tt))
        c.anim(e, ti)
        if c.vert:
            marcas.append((ti, x0 + 4 * u, H * 0.27 + (H * 0.55) * (i + 0.5) / n))
        else:
            marcas.append((ti, 160 * u + (i + 0.5) * (W - 320 * u) / n, H * 0.5 + 4 * u))
    # marcador que anda pelo eixo de um ano ao outro, acompanhando a fala
    em = c.uid("cur")
    r = 18 * u
    t0, x, y = marcas[0]
    c.front.append(f'<div id="{em}" style="position:absolute;left:{x - r:.0f}px;top:{y - r:.0f}px;width:{2*r:.0f}px;height:{2*r:.0f}px;border-radius:50%;background:{CORES["amarelo"]};box-shadow:0 0 {30*u:.0f}px {CORES["amarelo"]};opacity:0"></div>')
    c.js.append(f'tl.fromTo("#{em}", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, {t0 + 0.3:.2f});')
    for (ta, xa, ya), (tb, xb, yb) in zip(marcas, marcas[1:]):
        dur = max(0.6, min(1.6, tb - ta - 0.2))
        c.js.append(f'tl.to("#{em}", {{ x: {xb - x:.0f}, y: {yb - y:.0f}, duration: {dur:.2f}, ease: "power2.inOut" }}, {max(ta + 0.5, tb - dur + 0.1):.2f});')
    c.js.append(f'tl.to("#{em}", {{ scale: 1.35, duration: 0.6, yoyo: true, repeat: {max(1, int(c.d / 1.2))}, ease: "sine.inOut" }}, {t0 + 0.8:.2f});')


def t_titulo(c, d):
    if TEC and not c.vert:
        return tec_titulo(c, d)
    ls = [x if isinstance(x, dict) else {"texto": x} for x in lst(d.get("linhas"), 2)]
    if not ls:
        raise ValueError("titulo")
    u, W, H = c.u, c.W, c.H
    n = len(ls)
    for i, l in enumerate(ls):
        txt = l.get("texto")
        fs = fit(txt, W - 240 * u, (150 if i == 0 else 110) * u, k=0.6)
        y = H / 2 - (n * 170 * u) / 2 + i * 190 * u
        e = c.uid("tt")
        col = TEXTO if i == 0 else CORES["amarelo"]
        ti = 0.2 if i == 0 else c.T(l.get("gatilho"), 0.9)
        if CADERNO:
            dur = min(1.6, 0.35 + 0.045 * len(str(txt)))
            c.front.append(f'<div id="{e}" style="position:absolute;left:{120*u:.0f}px;top:{y:.0f}px;width:{W - 240*u:.0f}px;text-align:center;font-family:\'{FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.05;color:{col}">'
                           f'<span id="{e}s" style="display:inline-block;clip-path:inset(-20% 100% -20% 0%)">{esc(txt)}</span></div>')
            c.escrever(f"{e}s", ti, dur)
            larg = min(W - 300 * u, len(str(txt)) * fs * 0.5)
            es = c.uid("sub")
            c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}"><g id="{es}" fill="none" stroke="{CORES["vinho"] if i == 0 else CORES["rosa"]}" '
                           f'stroke-width="{11 * u:.1f}" stroke-linecap="round"><path d="{rabisco_linha(W / 2 - larg / 2, W / 2 + larg / 2, y + fs * 1.08, _semente(es), 8 * u)}"/></g></svg>')
            c.desenhar(es, ti + dur + 0.05, 0.55)
            continue
        c.front.append(f'<div id="{e}" style="position:absolute;left:{120*u:.0f}px;top:{y:.0f}px;width:{W - 240*u:.0f}px;text-align:center;font-family:\'{FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.05;color:{col}">{esc(txt, MARCA == "futebol")}</div>')
        c.anim(e, ti, "{ opacity: 0, y: 50 }")


def t_citacao(c, d):
    txt = d.get("texto")
    if not txt:
        raise ValueError("citacao")
    u, W, H = c.u, c.W, c.H
    w = W - 300 * u
    e = c.uid("q")
    c.front.append(f'<div id="{e}" style="position:absolute;left:{150*u:.0f}px;top:{H*0.5 - 220*u:.0f}px;width:{w:.0f}px;padding:{50*u:.0f}px {60*u:.0f}px;background:{QB};border-left:{16*u:.0f}px solid {CORES["vinho"]}">'
                   f'<div style="font-family:\'Playfair Display\';font-style:italic;font-weight:700;font-size:{fit(txt, w * 2.2, 70*u, k=0.5):.0f}px;line-height:1.2;color:{QT}">“{esc(txt)}”</div>'
                   f'<div style="margin-top:{24*u:.0f}px;font-family:\'{FL}\';font-weight:800;font-size:{36*u:.0f}px;letter-spacing:0.1em;color:{CORES["rosa"] if MARCA == "futebol" else CORES["vinho"]}">{esc(d.get("autor"), True)}</div></div>')
    tq = c.T(d.get("gatilho"), 0.3)
    if MARCA == "futebol":
        tq = min(tq, 0.8)
    c.anim(e, tq, "{ opacity: 0, x: -60 }", '{ opacity: 1, x: 0, duration: 0.5, ease: "power3.out" }')


# corpos celestes da cena "espaco": raio relativo (estilizado, nao em escala) e gradiente (claro, escuro)
CORPOS = {"sol": (1.9, "#ffd36b", "#d9621c"), "mercurio": (0.45, "#b9aa98", "#5e5246"), "venus": (0.85, "#f1d39a", "#a4703a"),
          "terra": (1.0, "#6fa6d6", "#1f4c7a"), "lua": (0.42, "#e6e1d6", "#7d776c"), "marte": (0.62, "#e0835a", "#8a3416"),
          "jupiter": (1.6, "#e8c9a0", "#9a6a3c"), "saturno": (1.4, "#f0d9a4", "#a07a3e"), "urano": (1.1, "#a8e0e4", "#3f8a92"),
          "netuno": (1.1, "#6d8ff0", "#243c9a"), "cometa": (0.3, "#ffffff", "#9ab8d6"), "asteroide": (0.3, "#a89a88", "#4a4036"),
          "estacao": (0.28, "#f2f2f2", "#8a8a8a"), "satelite": (0.28, "#f2f2f2", "#8a8a8a")}
ALIAS_CORPO = {"sun": "sol", "mercury": "mercurio", "earth": "terra", "moon": "lua", "mars": "marte", "saturn": "saturno",
               "uranus": "urano", "neptune": "netuno", "comet": "cometa", "asteroid": "asteroide", "station": "estacao",
               "iss": "estacao", "satellite": "satelite", "spacecraft": "satelite"}
NOME_CORPO = {"pt": {}, "en": {"sol": "SUN", "mercurio": "MERCURY", "venus": "VENUS", "terra": "EARTH", "lua": "MOON", "marte": "MARS",
                               "jupiter": "JUPITER", "saturno": "SATURN", "urano": "URANUS", "netuno": "NEPTUNE", "cometa": "COMET",
                               "asteroide": "ASTEROID", "estacao": "STATION", "satelite": "SATELLITE"}}


def t_espaco(c, d):
    """espaco profundo: 1 a 3 corpos lado a lado e a rota da nave (ida, ida_volta = retorno livre em 8, orbita)."""
    u, W, H = c.u, c.W, c.H
    cs = []
    for x in lst(d.get("corpos"), 3):
        x = x if isinstance(x, dict) else {"nome": x}
        k = norm(x.get("nome"))
        k = ALIAS_CORPO.get(k, k)
        if k in CORPOS:
            cs.append((k, x.get("rotulo") or NOME_CORPO[LG].get(k) or k.upper()))
    if not cs:
        raise ValueError("espaco")
    t0 = c.T(d.get("gatilho"), 0.3)
    e = c.uid("esp")
    # estrelas deterministicas (semente fixa por cena) que piscam devagar
    sd = sum(map(ord, c.p)) * 7919
    est = []
    for i in range(140):
        sd = (sd * 1103515245 + 12345) % 2147483648
        x = sd % W
        sd = (sd * 1103515245 + 12345) % 2147483648
        y = sd % H
        r = (0.8 + (sd % 7) * 0.35) * u
        est.append(f'<circle cx="{x}" cy="{y}" r="{r:.2f}" fill="#fff6e4" opacity="{0.25 + (sd % 5) * 0.12:.2f}"{f" id={chr(34)}{e}s{i}{chr(34)}" if i % 9 == 0 else ""}/>')
    for i in range(0, 140, 9):
        c.js.append(f'tl.to("#{e}s{i}", {{ opacity: 0.1, duration: 1.1, yoyo: true, repeat: {max(1, int(c.d / 1.1))}, ease: "sine.inOut" }}, {0.2 + (i % 5) * 0.3:.2f});')
    n = len(cs)
    base = (270 if n > 1 else 320) * u
    vert = c.vert
    pos = []
    for i in range(n):
        f = (i + 0.5) / n if n > 1 else 0.5
        pos.append((W / 2, H * (0.25 + 0.5 * f)) if vert else (W * (0.12 + 0.76 * f) if n > 1 else W / 2, H * 0.5))
    defs, g = [], []
    for i, ((k, rot), (x, y)) in enumerate(zip(cs, pos)):
        rr, c1, c2 = CORPOS[k]
        r = base * rr * (0.55 if n > 2 else 0.75)
        gid = f"{e}g{i}"
        defs.append(f'<radialGradient id="{gid}" cx="35%" cy="32%" r="75%"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient>')
        brilho = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.35:.1f}" fill="{c1}" opacity="0.12"/>' if k in ("sol", "terra") else ""
        anel = (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r * 1.9:.1f}" ry="{r * 0.45:.1f}" fill="none" stroke="{c1}" stroke-width="{r * 0.16:.1f}" opacity="0.8" transform="rotate(-14 {x:.1f} {y:.1f})"/>'
                if k == "saturno" else "")
        ge = f"{e}c{i}"
        g.append(f'<g id="{ge}">{brilho}<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{gid})"/>{anel}'
                 f'<text x="{x:.1f}" y="{y + r + 56 * u:.1f}" text-anchor="middle" font-family="{FL}" font-weight="800" font-size="{34 * u:.1f}" letter-spacing="{4 * u:.1f}" fill="{PAPEL}">{esc(rot, True)}</text></g>')
        c.js.append(f'tl.fromTo("#{ge}", {{ opacity: 0, scale: 0.6, svgOrigin: "{x:.0f} {y:.0f}" }}, {{ opacity: 1, scale: 1, duration: 0.7, ease: "back.out(1.4)" }}, {t0 + 0.25 * i:.2f});')
        pos[i] = (x, y, r)
    # rota da nave
    modo = norm(d.get("rota") or ("ida" if n > 1 else "orbita")).replace(" ", "_")
    pts = []
    x0, y0, r0 = pos[0]
    if modo == "orbita" or n == 1:
        for j in range(73):
            a = 2 * math.pi * j / 72
            pts.append((x0 + r0 * 1.7 * math.cos(a), y0 + r0 * 0.75 * math.sin(a)))
    else:
        x1, y1, r1 = pos[min(1, n - 1)] if n > 1 else pos[0]
        if vert:
            x0, y0, x1, y1 = y0, x0, y1, x1  # calcula na horizontal e troca de volta
        lado = 1
        for j in range(41):
            q = j / 40
            pts.append((x0 + r0 + (x1 - r1 * 1.6 - x0 - r0) * q, y0 - math.sin(math.pi * q) * 170 * u * lado))
        if modo in ("ida_volta", "volta", "retorno"):
            for j in range(1, 31):  # contorna o corpo de destino por tras
                a = math.pi - math.pi * 2 * j / 30
                pts.append((x1 + r1 * 1.6 * math.cos(a), y1 - r1 * 1.6 * math.sin(a)))
            for j in range(1, 41):
                q = j / 40
                pts.append((x1 - r1 * 1.6 + (x0 + r0 - x1 + r1 * 1.6) * q, y1 + math.sin(math.pi * q) * 170 * u))
        if vert:
            pts = [(b, a) for a, b in pts]
    dd = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
    tr = c.T(d.get("gatilho_rota"), t0 + 0.9)
    dur = max(2.0, min(c.d - tr - 0.4, 7.0))
    sw = 5 * u
    g.append(f'<path id="{e}r" d="{dd}" pathLength="1" fill="none" stroke="{CORES["amarelo"]}" stroke-width="{sw:.1f}" stroke-dasharray="1" stroke-dashoffset="1" stroke-linecap="round" opacity="0.9"/>')
    c.js.append(f'tl.to("#{e}r", {{ strokeDashoffset: 0, duration: {dur:.2f}, ease: "none" }}, {tr:.2f});')
    nave = d.get("nave")
    px, py = pts[0]
    lbl = (f'<text x="0" y="{-26 * u:.1f}" text-anchor="middle" font-family="{FL}" font-weight="800" font-size="{28 * u:.1f}" fill="{CORES["amarelo"]}" stroke="{OC}" stroke-width="{7 * u:.1f}" paint-order="stroke">{esc(nave, True)}</text>'
           if nave else "")
    g.append(f'<g id="{e}n" opacity="0" transform="translate({px:.1f} {py:.1f})"><circle r="{16 * u:.1f}" fill="{CORES["amarelo"]}" opacity="0.25"/>'
             f'<circle r="{8 * u:.1f}" fill="#fff6e4" stroke="{CORES["amarelo"]}" stroke-width="{3 * u:.1f}"/>{lbl}</g>')
    passo = max(1, len(pts) // 40)
    amostra = pts[::passo] + ([pts[-1]] if (len(pts) - 1) % passo else [])
    kf = ", ".join(f"{{ x: {a:.1f}, y: {b:.1f}, duration: {dur / max(len(amostra) - 1, 1):.3f} }}" for a, b in amostra[1:])
    c.js.append(f'tl.fromTo("#{e}n", {{ opacity: 0, x: {px:.1f}, y: {py:.1f} }}, {{ opacity: 1, duration: 0.3 }}, {tr:.2f});')
    c.js.append(f'tl.to("#{e}n", {{ keyframes: [{kf}], ease: "none" }}, {tr:.2f});')
    c.back.append(f'<svg id="{e}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}">'
                  f'<defs>{"".join(defs)}</defs>{"".join(est)}{"".join(g)}</svg>')
    c.js.append(f'tl.fromTo("#{e}", {{ scale: 1 }}, {{ scale: 1.05, duration: {c.d:.2f}, ease: "none", transformOrigin: "50% 50%" }}, 0);')
    c.legenda(d.get("legenda"), c.T(d.get("gatilho_legenda"), min(t0 + 1.2, c.d - 1.2)))


_IC = None


def icones_db():
    global _IC
    if _IC is None:
        _IC = json.load(open(f"{AQUI}/geo/icones.json"))
    return _IC


def icone_svg(nome, x, y, tam, cor_traco=None, sw=2.0):
    """icone Tabler (MIT) centrado em (x, y), lado tam; nome desconhecido vira ponto de interrogacao."""
    db = icones_db()
    k = norm(nome).replace(" ", "_")
    inner = db.get(k) or db.get(k.rstrip("s")) or db["pergunta"]
    esc_ = tam / 24
    return (f'<g transform="translate({x - tam / 2:.1f} {y - tam / 2:.1f}) scale({esc_:.3f})" fill="none" stroke="{cor_traco or TINTA}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{inner}</g>')


def _bolha(c, e, x, y, r, cor_fundo, nome, rotulo, t, rot_fs=None, rot_dy=None):
    """circulo chapado com traco grosso + icone + rotulo; entra com pulo e fica balancando devagar."""
    u = c.u
    sw = 7 * u
    fs = rot_fs or fit(rotulo or "", r * 3.2, 46 * u, k=0.6)
    lbl = (f'<text x="{x:.1f}" y="{y + (rot_dy or r + 62 * u):.1f}" text-anchor="middle" font-family="{FT}" font-weight="900" font-size="{fs:.1f}" fill="{TEXTO}">{esc(rotulo, True)}</text>'
           if rotulo else "")
    if CADERNO:
        sem = _semente(e)
        dd = rabisco_circulo(x, y, r, r, sem)
        lbl = lbl.replace("<text ", f'<text id="{e}l" style="clip-path:inset(-20% 100% -20% 0%)" ', 1)
        g = (f'<g id="{e}"><path id="{e}s" d="{rabisco_circulo(x + 8 * u, y + 10 * u, r, r, sem)}" fill="{TINTA}" opacity="0"/>'
             f'<path id="{e}f" d="{dd}" fill="{cor_fundo}" fill-opacity="0" stroke="none"/>'
             f'<g id="{e}d"><path d="{dd}" fill="none" stroke="{TRACO}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
             f'{icone_svg(nome, x, y, r * 1.15, TINTA, 2.1)}</g>{lbl}</g>')
        c.desenhar(f"{e}d", t, 1.2)
        c.js.append(f'tl.fromTo("#{e}f", {{ fillOpacity: 0 }}, {{ fillOpacity: 1, duration: 0.35, ease: "power1.out", immediateRender: false }}, {t + 0.75:.2f});')
        c.js.append(f'tl.fromTo("#{e}s", {{ opacity: 0 }}, {{ opacity: 0.18, duration: 0.3, immediateRender: false }}, {t + 0.6:.2f});')
        if rotulo:
            c.escrever(f"{e}l", t + 0.55, min(0.9, 0.25 + 0.04 * len(rotulo)))
        rep = max(1, int((c.d - t - 1.3) / 1.6))
        c.js.append(f'tl.to("#{e}", {{ rotation: 3, duration: 0.8, yoyo: true, repeat: {rep}, ease: "sine.inOut", svgOrigin: "{x:.0f} {y:.0f}" }}, {t + 1.3:.2f});')
        return g
    g = (f'<g id="{e}"><circle cx="{x + 8 * u:.1f}" cy="{y + 10 * u:.1f}" r="{r:.1f}" fill="{TINTA}" opacity="0.18"/>'
         f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{cor_fundo}" stroke="{TINTA}" stroke-width="{sw:.1f}"/>'
         f'{icone_svg(nome, x, y, r * 1.15, TINTA, 2.1)}{lbl}</g>')
    c.js.append(f'tl.fromTo("#{e}", {{ opacity: 0, scale: 0.3, rotation: -12, svgOrigin: "{x:.0f} {y:.0f}" }}, '
                f'{{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "back.out(2)" }}, {t:.2f});')
    rep = max(1, int((c.d - t - 0.8) / 1.6))
    c.js.append(f'tl.to("#{e}", {{ rotation: 3, duration: 0.8, yoyo: true, repeat: {rep}, ease: "sine.inOut", svgOrigin: "{x:.0f} {y:.0f}" }}, {t + 0.6:.2f});')
    return g


def _svg(c, e, corpo):
    c.back.append(f'<svg id="{e}" style="position:absolute;left:0;top:0;width:{c.W}px;height:{c.H}px" viewBox="0 0 {c.W} {c.H}">{corpo}</svg>')


def t_icones(c, d):
    """1 a 4 icones em sequencia (um processo, causa e efeito, ingredientes). Com setas entre eles se for processo."""
    if TEC and not c.vert:
        return tec_icones(c, d)
    its = [x if isinstance(x, dict) else {"icone": x} for x in lst(d.get("itens"), 4)]
    if not its:
        raise ValueError("icones")
    u, W, H = c.u, c.W, c.H
    n = len(its)
    ts = c.seq(n, ini=0.3, fim=max(0.8, c.d - 3.0))
    e = c.uid("ic")
    partes = []
    cores = [CORES["rosa"], CORES["vinho"], CORES["amarelo"], CORES["roxo"], CORES["claro"]]
    if n == 1:
        it = its[0]
        x, y, r = W / 2, H * 0.44, 230 * u
        t = min(c.T(it.get("gatilho"), 0.3), 0.5)
        raios = "".join(f'<line x1="{x + math.cos(a) * r * 1.25:.1f}" y1="{y + math.sin(a) * r * 1.25:.1f}" x2="{x + math.cos(a) * r * 1.55:.1f}" y2="{y + math.sin(a) * r * 1.55:.1f}" '
                        f'stroke="{TINTA}" stroke-width="{9 * u:.1f}" stroke-linecap="round"/>' for a in [k * math.pi / 6 for k in range(12)])
        partes.append(f'<g id="{e}r">{raios}</g>')
        if CADERNO:
            c.desenhar(f"{e}r", t + 0.9, 0.8, "sync")
        else:
            c.js.append(f'tl.fromTo("#{e}r", {{ opacity: 0, scale: 0.6, svgOrigin: "{x:.0f} {y:.0f}" }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)" }}, {t + 0.3:.2f});')
        c.js.append(f'tl.to("#{e}r", {{ rotation: 30, duration: {max(1, c.d - t - 0.8):.2f}, ease: "none", svgOrigin: "{x:.0f} {y:.0f}" }}, {t + 0.8:.2f});')
        partes.append(_bolha(c, f"{e}0", x, y, r, cor(it.get("cor"), 2) if it.get("cor") else CORES["rosa"], it.get("icone"), it.get("rotulo"), t, 64 * u, r * 1.55 + 80 * u))
    else:
        larg = W * 0.8 / n
        r = min(170 * u, larg * 0.34)
        pos = [(W * 0.1 + larg * (i + 0.5), H * 0.44) for i in range(n)]
        tempos = [max(0.2, c.T(it.get("gatilho"), tt)) for it, tt in zip(its, ts)]
        tempos[0] = min(tempos[0], 0.6)  # cena nunca comeca vazia
        for i in range(1, n):
            tempos[i] = max(tempos[i], tempos[i - 1] + 0.5)
        setas = d.get("setas", True) is not False
        for i, (it, (x, y), t) in enumerate(zip(its, pos, tempos)):
            if setas and i > 0:
                x0, x1 = pos[i - 1][0] + r + 22 * u, x - r - 30 * u
                if x1 > x0 + 20 * u:
                    ea = f"{e}a{i}"
                    my = y - 40 * u
                    h = 26 * u
                    if CADERNO:
                        partes.append(f'<g id="{ea}" fill="none" stroke="{TRACO}" stroke-width="{8 * u:.1f}" stroke-linecap="round" stroke-linejoin="round">'
                                      f'<path d="M{x0:.1f} {y + 4 * u:.1f} Q{(x0 + x1) / 2:.1f} {my - 6 * u:.1f} {x1:.1f} {y:.1f}"/>'
                                      f'<path d="M{x1 - h:.1f} {y - h * 0.8:.1f} L{x1 + 4 * u:.1f} {y:.1f} L{x1 - h * 0.9:.1f} {y + h * 0.85:.1f}"/></g>')
                        c.desenhar(ea, max(0, t - 0.6), 0.6)
                    else:
                        partes.append(f'<path id="{ea}" d="M{x0:.1f} {y:.1f} Q{(x0 + x1) / 2:.1f} {my:.1f} {x1:.1f} {y:.1f}" pathLength="1" fill="none" stroke="{TINTA}" stroke-width="{8 * u:.1f}" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1"/>'
                                      f'<path id="{ea}h" d="M{x1 - h:.1f} {y - h * 0.8:.1f} L{x1 + 4 * u:.1f} {y:.1f} L{x1 - h:.1f} {y + h * 0.8:.1f}" fill="none" stroke="{TINTA}" stroke-width="{8 * u:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>')
                        c.js.append(f'tl.to("#{ea}", {{ strokeDashoffset: 0, duration: 0.45, ease: "power2.inOut" }}, {max(0, t - 0.45):.2f});')
                        c.js.append(f'tl.to("#{ea}h", {{ opacity: 1, duration: 0.1 }}, {t:.2f});')
            cf = cor(it.get("cor"), i) if it.get("cor") else cores[i % len(cores)]
            partes.append(_bolha(c, f"{e}{i}", x, y, r, cf, it.get("icone"), it.get("rotulo"), t))
    _svg(c, e, "".join(partes))
    c.legenda(d.get("legenda"), max(0.6, c.T(d.get("gatilho_legenda"), min(c.d - 1.5, 1.6))))


def _num(v):
    try:
        return float(str(v).replace(".", "").replace(",", ".")) if isinstance(v, str) else float(v)
    except (TypeError, ValueError):
        return None


def t_grafico(c, d):
    """barras que crescem (comparar quantidades) ou linha que sobe (crescimento ao longo do tempo)."""
    its = [x for x in lst(d.get("itens"), 6) if isinstance(x, dict) and _num(x.get("valor")) is not None]
    if len(its) < 2:
        raise ValueError("grafico")
    u, W, H = c.u, c.W, c.H
    vals = [_num(x["valor"]) for x in its]
    vmax = max(vals) or 1
    n = len(its)
    t0 = min(c.T(d.get("gatilho"), 0.4), 1.0)
    e = c.uid("gr")
    x0, x1, yb, hmax = W * 0.16, W * 0.84, H * 0.74, H * 0.48
    sw = 7 * u
    partes = [f'<line id="{e}b" x1="{x0 - 30 * u:.1f}" y1="{yb:.1f}" x2="{x1 + 30 * u:.1f}" y2="{yb:.1f}" stroke="{TINTA}" stroke-width="{sw:.1f}" stroke-linecap="round"/>']
    c.js.append(f'tl.fromTo("#{e}b", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {max(0, t0 - 0.2):.2f});')
    passo = (x1 - x0) / n
    modo = norm(d.get("modo") or "barras")
    fs = fit(max((str(x.get("rotulo") or "") for x in its), key=len), passo * 0.95, 40 * u, k=0.6)
    pts = []
    for i, (it, v) in enumerate(zip(its, vals)):
        cx = x0 + passo * (i + 0.5)
        h = max(8 * u, hmax * v / vmax)
        t = t0 + 0.35 * i
        txt = it.get("texto") or str(it.get("valor"))
        partes.append(f'<text x="{cx:.1f}" y="{yb + 56 * u:.1f}" text-anchor="middle" font-family="{FT}" font-weight="900" font-size="{fs:.1f}" fill="{TEXTO}">{esc(it.get("rotulo"), True)}</text>')
        if modo == "linha":
            pts.append((cx, yb - h, txt, t))
            continue
        eb = f"{e}r{i}"
        bw = passo * 0.55
        cf = cor(it.get("cor"), i) if it.get("cor") else [CORES["amarelo"], CORES["vinho"], CORES["rosa"], CORES["roxo"], CORES["claro"]][i % 5]
        partes.append(f'<rect id="{eb}" x="{cx - bw / 2:.1f}" y="{yb - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{cf}" stroke="{TINTA}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
                      f'<text id="{eb}t" x="{cx:.1f}" y="{yb - h - 26 * u:.1f}" text-anchor="middle" font-family="{FT}" font-weight="900" font-size="{52 * u:.1f}" fill="{CORES["amarelo"]}" opacity="0">{esc(txt, True)}</text>')
        c.js.append(f'tl.fromTo("#{eb}", {{ scaleY: 0, transformOrigin: "50% 100%" }}, {{ scaleY: 1, duration: 0.8, ease: "back.out(1.3)" }}, {t:.2f});')
        c.js.append(f'tl.fromTo("#{eb}t", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, {t + 0.6:.2f});')
    if modo == "linha":
        dd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _, _ in pts)
        partes.append(f'<path id="{e}l" d="{dd}" pathLength="1" fill="none" stroke="{CORES["vinho"]}" stroke-width="{12 * u:.1f}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1" stroke-dashoffset="1"/>')
        c.js.append(f'tl.to("#{e}l", {{ strokeDashoffset: 0, duration: {0.35 * n + 0.4:.2f}, ease: "none" }}, {t0:.2f});')
        for i, (x, y, txt, t) in enumerate(pts):
            partes.append(f'<g id="{e}p{i}" opacity="0"><circle cx="{x:.1f}" cy="{y:.1f}" r="{16 * u:.1f}" fill="{CORES["rosa"]}" stroke="{TINTA}" stroke-width="{6 * u:.1f}"/>'
                          f'<text x="{x:.1f}" y="{y - 36 * u:.1f}" text-anchor="middle" font-family="{FT}" font-weight="900" font-size="{46 * u:.1f}" fill="{CORES["amarelo"]}">{esc(txt, True)}</text></g>')
            c.js.append(f'tl.fromTo("#{e}p{i}", {{ opacity: 0, scale: 0.4, svgOrigin: "{x:.0f} {y:.0f}" }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }}, {t + 0.3:.2f});')
    _svg(c, e, "".join(partes))
    tit = d.get("titulo") or d.get("legenda")
    if tit:
        et = c.uid("grt")
        c.front.append(f'<div id="{et}" style="position:absolute;left:0;top:{H * 0.1:.0f}px;width:{W}px;text-align:center;font-family:\'{FT}\';font-weight:900;'
                       f'font-size:{fit(tit, W - 300 * u, 70 * u, k=0.58):.0f}px;color:{TEXTO}">{esc(tit, True)}</div>')
        c.anim(et, max(0, t0 - 0.3))


def t_versus(c, d):
    """duas coisas lado a lado (o que muda de uma para a outra): icone, rotulo e valor de cada lado, VS no meio."""
    if TEC and not c.vert:
        return tec_versus(c, d)
    a, b = d.get("a"), d.get("b")
    if not (isinstance(a, dict) and isinstance(b, dict)):
        raise ValueError("versus")
    u, W, H = c.u, c.W, c.H
    t0 = c.T(d.get("gatilho"), 0.3)
    tb = max(t0 + 0.8, c.T(d.get("gatilho_b") or b.get("gatilho"), t0 + 1.6))
    t0 = min(t0, 0.8)
    tb = max(t0 + 0.8, tb)
    e = c.uid("vs")
    r = 190 * u
    partes = []
    for k, (lado, x, t, cf) in enumerate([(a, W * 0.28, t0, CORES["rosa"]), (b, W * 0.72, tb, CORES["amarelo"])]):
        partes.append(_bolha(c, f"{e}{k}", x, H * 0.42, r, cor(lado.get("cor"), k) if lado.get("cor") else cf, lado.get("icone"), lado.get("rotulo"), t))
        if lado.get("valor"):
            ev = f"{e}v{k}"
            partes.append(f'<text id="{ev}" x="{x:.1f}" y="{H * 0.42 + r + 175 * u:.1f}" text-anchor="middle" font-family="{FT}" font-weight="900" font-size="{fit(lado["valor"], W * 0.36, 90 * u, k=0.6):.1f}" '
                          f'fill="{CORES["vinho"]}" opacity="0">{esc(lado["valor"], True)}</text>')
            c.js.append(f'tl.fromTo("#{ev}", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(2)" }}, {t + 0.5:.2f});')
    partes.append(f'<text id="{e}x" x="{W / 2:.1f}" y="{H * 0.42 + 40 * u:.1f}" text-anchor="middle" font-family="{FT}" font-weight="900" font-size="{120 * u:.1f}" fill="{CORES["vinho"]}" '
                  f'stroke="{TINTA}" stroke-width="{5 * u:.1f}" paint-order="stroke" opacity="0">VS</text>')
    c.js.append(f'tl.fromTo("#{e}x", {{ opacity: 0, scale: 2.2, svgOrigin: "{W / 2:.0f} {H * 0.42:.0f}" }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, {(t0 + tb) / 2:.2f});')
    _svg(c, e, "".join(partes))
    c.legenda(d.get("legenda"), max(tb + 0.6, c.T(d.get("gatilho_legenda"), tb + 1.0)))



# ---------- cenas do canal de tecnologia (tokens, fluxo, rede, morph) ----------
_ROUGH = {}


def rough(specs):
    """caminhos 'feitos a mao' do Rough.js (gerados no build pelo node, semente fixa: sempre iguais)."""
    import subprocess
    chave = json.dumps(specs, sort_keys=True)
    if chave not in _ROUGH:
        r = subprocess.run(["node", f"{AQUI}/rough_paths.mjs"], input=chave, capture_output=True, text=True, check=True, cwd=AQUI)
        _ROUGH[chave] = json.loads(r.stdout)
    return _ROUGH[chave]


def rough_svg(forma, args, semente, cor_, sw, rugosidade=1.2, fill="none"):
    """um <g> com os tracos do Rough.js (cada passada da caneta e um path, o Vivus desenha em sequencia)."""
    ps = rough([{"forma": forma, "args": args, "opts": {"seed": int(semente) % 2147483647 or 1, "roughness": rugosidade, "bowing": 1.2,
                                                       "strokeWidth": sw, "disableMultiStroke": False}}])[0]
    return "".join(f'<path d="{p["d"]}" fill="none" stroke="{cor_}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round"/>' for p in ps)


PALETA_TEC = ["amarelo", "rosa", "roxo", "claro", "vinho"]


def t_tokens(c, d):
    """frase que se quebra em pedacos (tokens), cada um ganha cor e o numero que o modelo enxerga."""
    frase = str(d.get("frase") or "").strip()
    toks = [str(t) for t in (d.get("tokens") or []) if str(t)]
    if not toks:
        toks = re.findall(r"\s*\S+", frase)
    if not toks:
        raise ValueError("tokens")
    u, W, H = c.u, c.W, c.H
    n, nch = len(toks), sum(len(t) for t in toks)
    gap_k = 0.75  # espaco entre tokens separados, em em
    fs = min(118 * u, (W * 0.78) / (0.6 * nch + gap_k * (n - 1)))
    cw, gap = 0.6 * fs, gap_k * fs
    y = H * (0.40 if not c.vert else 0.50)
    xj = (W - nch * cw) / 2
    xs = (W - (nch * cw + (n - 1) * gap)) / 2
    t0 = min(0.5, c.T(d.get("gatilho_frase"), 0.3))
    ts = max(t0 + 1.3, c.T(d.get("gatilho"), min(c.d * 0.35, t0 + 2.4)))
    e = c.uid("tk")
    els, acc = [], 0
    for i, tk in enumerate(toks):
        lead = len(tk) - len(tk.lstrip(" "))
        txt = tk.strip(" ")
        cor_ = CORES[PALETA_TEC[i % len(PALETA_TEC)]]
        tid = 100 + (_semente(tk) * 7919) % 49000
        xa = xj + acc * cw
        dx = (xs + acc * cw + i * gap) - xa
        ei = f"{e}t{i}"
        pad = 0.16 * fs
        els.append(f'<div id="{ei}" style="position:absolute;left:{xa + lead * cw:.1f}px;top:{y:.0f}px;height:{fs * 1.2:.0f}px;font-family:\'{FL}\';font-weight:700;font-size:{fs:.1f}px;line-height:1.2;white-space:pre;color:{TEXTO}">'
                   f'<div id="{ei}b" style="position:absolute;left:{-pad:.1f}px;top:{-pad * 0.6:.1f}px;width:{len(txt) * cw + 2 * pad:.1f}px;height:{fs * 1.2 + pad * 1.2:.1f}px;'
                   f'border-radius:{0.22 * fs:.1f}px;background:{cor_};opacity:0;border:{3 * u:.1f}px solid {TRACO}"></div>'
                   f'<span id="{ei}s" style="position:relative">{esc(txt)}</span>'
                   f'<div id="{ei}n" style="position:absolute;left:0;top:{fs * 1.55:.1f}px;width:{len(txt) * cw:.1f}px;text-align:center;font-family:\'{FL}\';font-weight:700;'
                   f'font-size:{max(26 * u, fs * 0.36):.1f}px;color:{cor_};opacity:0">{tid}</div></div>')
        k = i * 0.07
        c.js.append(f'tl.fromTo("#{ei}", {{ x: 0, y: 0 }}, {{ x: {dx:.1f}, y: {(-1) ** i * 6 * u:.1f}, duration: 0.6, ease: "back.out(1.5)" }}, {ts + k:.2f});')
        c.js.append(f'tl.fromTo("#{ei}b", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }}, {ts + 0.25 + k:.2f});')
        c.js.append(f'tl.fromTo("#{ei}s", {{ color: "{TEXTO}" }}, {{ color: "{TINTA}", duration: 0.2, immediateRender: false }}, {ts + 0.3 + k:.2f});')
        c.js.append(f'tl.fromTo("#{ei}n", {{ opacity: 0, y: -16 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out", immediateRender: false }}, {ts + 0.85 + 0.09 * i:.2f});')
        rep = max(1, int((c.d - ts - 1.6) / 1.4))
        c.js.append(f'tl.to("#{ei}", {{ y: {(-1) ** (i + 1) * 8 * u:.1f}, duration: 0.7, yoyo: true, repeat: {rep}, ease: "sine.inOut" }}, {ts + 1.4 + 0.05 * i:.2f});')
        acc += len(tk)
    # a frase inteira aparece sendo digitada (um wrapper com clip-path) e depois os pedacos se separam
    c.front.append(f'<div id="{e}w" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;clip-path:inset(0% 100% 0% 0%)">{"".join(els)}</div>')
    dur = min(1.3, 0.25 + 0.045 * nch)
    c.js.append(f'tl.fromTo("#{e}w", {{ clipPath: "inset(0% {100 - 100 * xj / W:.1f}% 0% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 0%)", duration: {dur:.2f}, ease: "steps({max(4, nch)})", immediateRender: false }}, {t0:.2f});')
    # cursor piscando enquanto digita
    ec = c.uid("cur")
    c.front.append(f'<div id="{ec}" style="position:absolute;left:{xj:.1f}px;top:{y:.0f}px;width:{0.1 * fs:.1f}px;height:{fs * 1.15:.1f}px;background:{CORES["amarelo"]};opacity:0"></div>')
    c.js.append(f'tl.fromTo("#{ec}", {{ x: 0, opacity: 1 }}, {{ x: {nch * cw:.1f}, opacity: 1, duration: {dur:.2f}, ease: "steps({max(4, nch)})", immediateRender: false }}, {t0:.2f});')
    c.js.append(f'tl.to("#{ec}", {{ opacity: 0, duration: 0.01 }}, {ts:.2f});')
    cont = d.get("contagem", f"{n} tokens")
    if cont:
        et = c.uid("tkc")
        c.front.append(f'<div id="{et}" style="position:absolute;left:0;top:{y + fs * 2.6:.0f}px;width:{W}px;text-align:center;font-family:\'{FL}\';font-weight:800;'
                       f'font-size:{48 * u:.0f}px;letter-spacing:0.12em;color:{CORES["rosa"]}"><span id="{et}s" style="display:inline-block;clip-path:inset(-20% 100% -20% 0%)">{esc(cont, True)}</span></div>')
        c.escrever(f"{et}s", ts + 1.2 + 0.09 * n, 0.6)
    c.legenda(d.get("legenda"), max(ts + 1.5, c.T(d.get("gatilho_legenda"), ts + 2.0)))


def t_fluxo(c, d):
    """caixas desenhadas a mao ligadas por setas; um pacote viaja de uma a outra acompanhando a fala."""
    nos = [x if isinstance(x, dict) else {"rotulo": x} for x in lst(d.get("nos") or d.get("itens"), 5)]
    if len(nos) < 2:
        raise ValueError("fluxo")
    u, W, H = c.u, c.W, c.H
    n = len(nos)
    e = c.uid("fx")
    ts = c.seq(n, ini=0.3, fim=max(1.0, c.d - 3.2))
    tempos = [max(0.2, c.T(x.get("gatilho"), tt)) for x, tt in zip(nos, ts)]
    tempos[0] = min(tempos[0], 0.5)
    for i in range(1, n):
        tempos[i] = max(tempos[i], tempos[i - 1] + 0.9)
    partes, centros = [], []
    if not c.vert:
        passo = W * 0.86 / n
        bw, bh = min(300 * u, passo * 0.66), min(230 * u, passo * 0.5)
        for i in range(n):
            centros.append((W * 0.07 + passo * (i + 0.5), H * 0.44))
    else:
        bw, bh = W * 0.6, min(150 * u, H * 0.5 / n * 0.62)
        y0, y1 = H * 0.36, H * 0.86
        for i in range(n):
            centros.append((W * 0.44, y0 + (y1 - y0) * (i + 0.5) / n))
    for i, (no, (x, y), t) in enumerate(zip(nos, centros, tempos)):
        en = f"{e}n{i}"
        cor_ = CORES[PALETA_TEC[i % len(PALETA_TEC)]]
        caixa = (f'<rect x="{x - bw / 2:.1f}" y="{y - bh / 2:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{16 * u:.1f}" fill="none" stroke="{TRACO}" stroke-width="{3.5 * u:.1f}"/>'
                 if TEC else rough_svg("rectangle", [x - bw / 2, y - bh / 2, bw, bh], _semente(en), TRACO, 4 * u))
        if not c.vert:
            ic = icone_svg(no.get("icone") or "pergunta", x, y - bh * 0.08, bh * 0.52, cor_, 2.0)
            lbl = (f'<text id="{en}l" x="{x:.1f}" y="{y + bh / 2 + 62 * u:.1f}" text-anchor="middle" font-family="{FL}" font-weight="800" '
                   f'font-size="{fit(no.get("rotulo") or "", bw * 1.25, 40 * u, k=0.62):.1f}" fill="{TEXTO}" style="clip-path:inset(-20% 100% -20% 0%)">{esc(no.get("rotulo"), True)}</text>')
        else:
            ic = icone_svg(no.get("icone") or "pergunta", x - bw / 2 + bh * 0.55, y, bh * 0.6, cor_, 2.0)
            lbl = (f'<text id="{en}l" x="{x - bw / 2 + bh * 1.05:.1f}" y="{y + 16 * u:.1f}" text-anchor="start" font-family="{FL}" font-weight="800" '
                   f'font-size="{fit(no.get("rotulo") or "", bw - bh * 1.2, 46 * u, k=0.62):.1f}" fill="{TEXTO}" style="clip-path:inset(-20% 100% -20% 0%)">{esc(no.get("rotulo"), True)}</text>')
        partes.append(f'<g id="{en}"><g id="{en}d">{caixa}{ic}</g>{lbl}</g>')
        c.desenhar(f"{en}d", t, 0.9)
        c.escrever(f"{en}l", t + 0.45, 0.5)
        if i > 0:
            (xa, ya) = centros[i - 1]
            ea = f"{e}a{i}"
            if not c.vert:
                x0, x1, yy = xa + bw / 2 + 14 * u, x - bw / 2 - 18 * u, y
                if x1 - x0 > 30 * u:
                    corpo = rough_svg("line", [x0, yy, x1, yy], _semente(ea), TRACO, 4 * u, 1.0)
                    cab = rough_svg("linearPath", [[[x1 - 22 * u, yy - 16 * u], [x1, yy], [x1 - 22 * u, yy + 16 * u]]], _semente(ea) + 1, TRACO, 4 * u, 0.8)
                    partes.append(f'<g id="{ea}">{corpo}{cab}</g>')
                    c.desenhar(ea, max(0, t - 0.5), 0.45)
            else:
                y0a, y1a, xx = ya + bh / 2 + 10 * u, y - bh / 2 - 12 * u, x
                if y1a - y0a > 20 * u:
                    corpo = rough_svg("line", [xx, y0a, xx, y1a], _semente(ea), TRACO, 4 * u, 1.0)
                    cab = rough_svg("linearPath", [[[xx - 16 * u, y1a - 20 * u], [xx, y1a], [xx + 16 * u, y1a - 20 * u]]], _semente(ea) + 1, TRACO, 4 * u, 0.8)
                    partes.append(f'<g id="{ea}">{corpo}{cab}</g>')
                    c.desenhar(ea, max(0, t - 0.5), 0.45)
    _svg(c, e, "".join(partes))
    pac = d.get("pacote")
    if pac:
        ep = c.uid("pac")
        fsp = 38 * u
        wp = len(str(pac)) * fsp * 0.62 + 44 * u
        if not c.vert:
            pos = [(x - wp / 2, y - bh / 2 - 86 * u) for x, y in centros]
        else:
            pos = [(x + bw / 2 + 26 * u, y - 30 * u) for x, y in centros]
        x0p, y0p = pos[0]
        c.front.append(f'<div id="{ep}" style="position:absolute;left:{x0p:.0f}px;top:{y0p:.0f}px;padding:{8 * u:.0f}px {22 * u:.0f}px;border-radius:{40 * u:.0f}px;background:{CORES["amarelo"]};'
                       f'color:{TINTA};font-family:\'{FL}\';font-weight:800;font-size:{fsp:.0f}px;white-space:nowrap;box-shadow:0 0 {36 * u:.0f}px {CORES["amarelo"]};opacity:0">{esc(pac)}</div>')
        c.js.append(f'tl.fromTo("#{ep}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, {tempos[0] + 0.7:.2f});')
        for i in range(1, n):
            xp, yp = pos[i]
            chega = tempos[i] + 0.65
            c.js.append(f'tl.to("#{ep}", {{ x: {xp - x0p:.0f}, y: {yp - y0p:.0f}, duration: 0.55, ease: "power2.inOut" }}, {chega - 0.55:.2f});')
            c.js.append(f'tl.fromTo("#{e}n{i}", {{ scale: 1 }}, {{ scale: 1.07, duration: 0.18, yoyo: true, repeat: 1, ease: "power1.inOut", svgOrigin: "{centros[i][0]:.0f} {centros[i][1]:.0f}", immediateRender: false }}, {chega:.2f});')
        c.js.append(f'tl.to("#{ep}", {{ scale: 1.12, duration: 0.5, yoyo: true, repeat: {max(1, int((c.d - tempos[-1] - 1.2) / 1.0))}, ease: "sine.inOut" }}, {tempos[-1] + 0.9:.2f});')
    c.legenda(d.get("legenda"), max(tempos[-1] + 0.8, c.T(d.get("gatilho_legenda"), tempos[-1] + 1.0)))


def t_rede(c, d):
    """rede neural desenhada: sinais atravessam as camadas e saem as palavras mais provaveis com a chance de cada uma."""
    u, W, H = c.u, c.W, c.H
    camadas = [3, 5, 5, 3]
    e = c.uid("rd")
    vert = c.vert
    xa_, xb_ = (W * 0.2, W * 0.54) if not vert else (W * 0.14, W * 0.86)
    ya_, yb_ = (H * 0.18, H * 0.80) if not vert else (H * 0.33, H * 0.62)
    pos = []
    for li, nl in enumerate(camadas):
        x = xa_ + (xb_ - xa_) * li / (len(camadas) - 1)
        pos.append([(x, ya_ + (yb_ - ya_) * (k + 0.5) / nl) for k in range(nl)])
    r = 26 * u
    lig = []
    for li in range(len(camadas) - 1):
        for a in pos[li]:
            for b in pos[li + 1]:
                lig.append(f'<path d="M{a[0] + r:.1f} {a[1]:.1f} L{b[0] - r:.1f} {b[1]:.1f}" fill="none" stroke="#6f86b8" stroke-width="{2.2 * u:.1f}" opacity="0.7"/>')
    nos = "".join(rough_svg("circle", [x, y, 2 * r], _semente(f"{e}{x:.0f}{y:.0f}"), TRACO, 3.5 * u, 0.9) for cam in pos for x, y in cam)
    t0 = 0.2
    partes = [f'<g id="{e}l">{"".join(lig)}</g>', f'<g id="{e}n">{nos}</g>']
    c.desenhar(f"{e}n", t0, 0.9, "sync")
    c.desenhar(f"{e}l", t0 + 0.5, 0.9, "sync")
    # entrada
    ent = str(d.get("entrada") or "")
    te = max(0.8, min(c.T(d.get("gatilho"), 1.0), c.d * 0.3))
    if ent:
        ee_ = c.uid("ent")
        fs = 54 * u
        x0 = (pos[0][1][0] - r - 40 * u - len(ent) * fs * 0.6 - 30 * u) if not vert else (W / 2 - len(ent) * fs * 0.3 - 22 * u)
        y0 = (pos[0][1][1] - fs * 0.75) if not vert else (ya_ - 150 * u)
        c.front.append(f'<div id="{ee_}" style="position:absolute;left:{x0:.0f}px;top:{y0:.0f}px;padding:{6 * u:.0f}px {18 * u:.0f}px;border-radius:{14 * u:.0f}px;background:{CORES["amarelo"]};color:{TINTA};'
                       f'font-family:\'{FL}\';font-weight:800;font-size:{fs:.0f}px;opacity:0">{esc(ent)}</div>')
        c.js.append(f'tl.fromTo("#{ee_}", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, {te:.2f});')
    # sinais: pontos que correm pelas ligacoes, camada por camada, em ondas ate o fim da cena
    rnd = random.Random(_semente(e))
    onda, k = te + 0.4, 0
    while onda < c.d - 0.8 and k < 8:
        for li in range(len(camadas) - 1):
            for _ in range(3):
                a, b = rnd.choice(pos[li]), rnd.choice(pos[li + 1])
                ep = f"{e}p{k}_{li}_{_}"
                partes.append(f'<circle id="{ep}" cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{9 * u:.1f}" fill="{CORES["amarelo"]}" opacity="0"/>')
                ti = onda + li * 0.32 + rnd.uniform(0, 0.12)
                c.js.append(f'tl.fromTo("#{ep}", {{ x: 0, y: 0, opacity: 1 }}, {{ x: {b[0] - a[0]:.1f}, y: {b[1] - a[1]:.1f}, opacity: 1, duration: 0.32, ease: "none", immediateRender: false }}, {ti:.2f});')
                c.js.append(f'tl.set("#{ep}", {{ opacity: 0 }}, {ti + 0.33:.2f});')
        onda += 1.6
        k += 1
    _svg(c, e, "".join(partes))
    # saidas com barras de probabilidade
    sai = [x for x in lst(d.get("saidas"), 4) if isinstance(x, dict)]
    if sai:
        tsai = max(te + 1.6, c.T(d.get("gatilho_saida"), te + 2.2))
        fs = 46 * u
        nlet = max(len(str(x.get("palavra") or "")) for x in sai) + 1
        xs0 = (pos[-1][0][0] + r + 70 * u) if not vert else W * 0.14
        ys0 = (H * 0.5 - len(sai) * 90 * u / 2) if not vert else yb_ + 90 * u
        barw = max(300 * u, W * 0.95 - xs0 - nlet * fs * 0.6 - 150 * u) if not vert else W * 0.42
        for i, s_ in enumerate(sai):
            es = c.uid("sai")
            p = float(s_.get("p") or 0)
            y = ys0 + i * 90 * u
            cor_ = CORES["rosa"] if i == 0 else "#6f86b8"
            c.front.append(f'<div id="{es}" style="position:absolute;left:{xs0:.0f}px;top:{y:.0f}px;display:flex;align-items:center;gap:{18 * u:.0f}px;opacity:0;font-family:\'{FL}\';font-weight:800;font-size:{fs:.0f}px;color:{TEXTO}">'
                           f'<span style="display:inline-block;width:{nlet * fs * 0.6:.0f}px">{esc(s_.get("palavra"))}</span>'
                           f'<span id="{es}b" style="display:inline-block;height:{fs * 0.62:.0f}px;width:{barw * p / 100:.0f}px;background:{cor_};border-radius:{8 * u:.0f}px;transform-origin:left center"></span>'
                           f'<span style="color:{cor_}">{p:.0f}%</span></div>')
            c.js.append(f'tl.fromTo("#{es}", {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power2.out", immediateRender: false }}, {tsai + 0.15 * i:.2f});')
            c.js.append(f'tl.fromTo("#{es}b", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.8, ease: "power2.out", immediateRender: false }}, {tsai + 0.15 * i + 0.1:.2f});')
        # contorno a mao na mais provavel
        eh = c.uid("esc")
        hw = nlet * fs * 0.6 + 30 * u
        c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}"><g id="{eh}">'
                       f'{rough_svg("rectangle", [xs0 - 24 * u, ys0 - 14 * u, hw, fs * 1.2 + 28 * u], _semente(eh), CORES["rosa"], 5 * u, 1.4)}</g></svg>')
        c.desenhar(eh, tsai + 1.0, 0.6)
    c.legenda(d.get("legenda"), max(te + 1.0, c.T(d.get("gatilho_legenda"), c.d - 2.5)))


FORMAS = {  # caixa 0-100, uma forma fechada cada (o Flubber transforma uma na outra)
    "nota": "M8 24 H92 C96 24 98 26 98 30 V70 C98 74 96 76 92 76 H8 C4 76 2 74 2 70 V30 C2 26 4 24 8 24 Z",
    "raio": "M60 2 L18 56 H46 L36 98 L84 40 H55 L68 2 Z",
    "certo": "M6 52 L22 37 L40 55 L80 14 L95 29 L40 85 Z",
    "moeda": "M50 4 C75 4 96 25 96 50 C96 75 75 96 50 96 C25 96 4 75 4 50 C4 25 25 4 50 4 Z",
    "balao": "M12 10 H88 C93 10 96 13 96 18 V60 C96 65 93 68 88 68 H46 L26 90 L30 68 H12 C7 68 4 65 4 60 V18 C4 13 7 10 12 10 Z",
    "chip": "M24 16 H76 C81 16 84 19 84 24 V76 C84 81 81 84 76 84 H24 C19 84 16 81 16 76 V24 C16 19 19 16 24 16 Z",
    "cadeado": "M22 44 H78 C81 44 84 47 84 50 V90 C84 93 81 96 78 96 H22 C19 96 16 93 16 90 V50 C16 47 19 44 22 44 Z",
    "escudo": "M50 4 L90 18 V48 C90 72 72 88 50 96 C28 88 10 72 10 48 V18 Z",
    "globo": "M50 4 C75 4 96 25 96 50 C96 75 75 96 50 96 C25 96 4 75 4 50 C4 25 25 4 50 4 Z",
}


def t_morph(c, d):
    """uma forma vira outra (Flubber): nota -> raio -> certo. Cada etapa tem um texto no meio e um rotulo embaixo."""
    ets = [x if isinstance(x, dict) else {"forma": x} for x in lst(d.get("etapas"), 4)]
    ets = [x for x in ets if x.get("forma") in FORMAS]
    if len(ets) < 2:
        raise ValueError("morph")
    u, W, H = c.u, c.W, c.H
    e = c.uid("mf")
    lado = min(W, H) * (0.46 if not c.vert else 0.62)
    cx, cy = W / 2, H * (0.44 if not c.vert else 0.55)
    k = lado / 100
    tf = f"translate({cx - lado / 2:.1f} {cy - lado / 2:.1f}) scale({k:.4f})"
    tempos = [min(0.5, c.T(ets[0].get("gatilho"), 0.3))]
    ts = c.seq(len(ets), ini=0.3, fim=max(1.5, c.d - 2.0))
    for i in range(1, len(ets)):
        tempos.append(max(tempos[-1] + 1.4, c.T(ets[i].get("gatilho"), ts[i])))
    cores = [CORES[PALETA_TEC[(i + 1) % len(PALETA_TEC)]] for i in range(len(ets))]
    for i, x in enumerate(ets):
        if x.get("cor"):
            cores[i] = cor(x["cor"], i)
    sw = 7 * u / k
    d0 = FORMAS[ets[0]["forma"]]
    corpo = (f'<g transform="{tf}"><g id="{e}d"><path d="{d0}" fill="none" stroke="{TRACO}" stroke-width="{sw:.2f}" stroke-linejoin="round"/></g>'
             f'<path id="{e}m" d="{d0}" fill="{cores[0]}" stroke="{TRACO}" stroke-width="{sw:.2f}" stroke-linejoin="round" opacity="0"/></g>')
    _svg(c, e, corpo)
    c.desenhar(f"{e}d", tempos[0], 0.8)
    c.js.append(f'tl.fromTo("#{e}m", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, immediateRender: false }}, {tempos[0] + 0.7:.2f});')
    c.js.append(f'tl.to("#{e}d", {{ opacity: 0, duration: 0.2 }}, {tempos[0] + 1.05:.2f});')
    for i in range(1, len(ets)):
        a, b = FORMAS[ets[i - 1]["forma"]], FORMAS[ets[i]["forma"]]
        c.js.append(f'(() => {{ const f = flubber.interpolate("{a}", "{b}", {{ maxSegmentLength: 2 }}); const el = document.getElementById("{e}m"); const o = {{ p: 0 }}; '
                    f'tl.fromTo(o, {{ p: 0 }}, {{ p: 1, duration: 0.7, ease: "power2.inOut", immediateRender: false, onUpdate: () => el.setAttribute("d", f(o.p)) }}, {tempos[i]:.2f}); }})();')
        c.js.append(f'tl.to("#{e}m", {{ attr: {{ fill: "{cores[i]}" }}, duration: 0.7, ease: "power2.inOut" }}, {tempos[i]:.2f});')
    # texto no meio e rotulo embaixo de cada etapa
    for i, x in enumerate(ets):
        t_in = tempos[i] + (0.9 if i == 0 else 0.55)
        t_out = tempos[i + 1] - 0.05 if i + 1 < len(ets) else None
        if x.get("texto"):
            em = c.uid("mft")
            fs = fit(x["texto"], lado * 0.62, lado * 0.2, k=0.62)
            c.front.append(f'<div id="{em}" style="position:absolute;left:0;top:{cy - fs * 0.6:.0f}px;width:{W}px;text-align:center;font-family:\'{FL}\';font-weight:800;font-size:{fs:.0f}px;color:{TINTA};opacity:0">{esc(x["texto"])}</div>')
            c.js.append(f'tl.fromTo("#{em}", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, {t_in:.2f});')
            if t_out:
                c.js.append(f'tl.to("#{em}", {{ opacity: 0, scale: 0.6, duration: 0.2 }}, {t_out - 0.2:.2f});')
        if x.get("rotulo"):
            el_ = c.uid("mfr")
            c.front.append(f'<div id="{el_}" style="position:absolute;left:0;top:{cy + lado / 2 + 40 * u:.0f}px;width:{W}px;text-align:center;font-family:\'{FL}\';font-weight:800;'
                           f'font-size:{fit(x["rotulo"], W - 200 * u, 56 * u, k=0.62):.0f}px;letter-spacing:0.08em;color:{TEXTO}"><span id="{el_}s" style="display:inline-block;clip-path:inset(-20% 100% -20% 0%)">{esc(x["rotulo"], True)}</span></div>')
            c.escrever(f"{el_}s", t_in, 0.5)
            if t_out:
                c.js.append(f'tl.to("#{el_}", {{ opacity: 0, duration: 0.2 }}, {t_out - 0.2:.2f});')
    c.js.append(f'tl.to("#{e}", {{ rotation: 2, duration: 0.9, yoyo: true, repeat: {max(1, int((c.d - tempos[0] - 1.2) / 1.8))}, ease: "sine.inOut", transformOrigin: "50% 50%" }}, {tempos[0] + 1.2:.2f});')



# ---------- Dux Tech: painel tecnico ----------
DECO_JS = ('const __G = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*<>/+=";'
           'function __h(a, b, c) { let x = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b + 0x632be5ab, 0xc2b2ae35) ^ Math.imul(c + 1, 0x27d4eb2f); x ^= x >>> 15; return x >>> 0; }'
           'function __deco(id, txt, seed, t0, dur) { const el = document.getElementById(id); const ch = Array.from(txt); const o = { p: 0 };'
           ' const draw = () => { const p = o.p, n = ch.length, k = Math.floor(p * 40); let out = "";'
           ' for (let i = 0; i < n; i++) { const c = ch[i]; const show = i / n * 0.45; const lock = 0.35 + 0.65 * i / Math.max(1, n - 1);'
           ' if (p <= show) out += "\\u00a0"; else if (c === " ") out += " "; else if (p >= lock) out += c; else out += __G[__h(seed, i, k) % __G.length]; }'
           ' el.textContent = out; };'
           ' draw(); tl.fromTo(o, { p: 0 }, { p: 1, duration: dur, ease: "none", immediateRender: false, onUpdate: draw }, t0); }')


def _deco(c, el, txt, t0, dur):
    """texto que 'decodifica': caracteres aleatorios (deterministicos) travando da esquerda para a direita."""
    if not getattr(c, "_deco", False):
        c.js.insert(0, DECO_JS)
        c._deco = True
    c.js.append(f'__deco("{el}", {json.dumps(str(txt), ensure_ascii=False)}, {_semente(el) % 100000}, {t0:.2f}, {dur:.2f});')


def _mix(hx, k):
    """clareia (k>0) ou escurece (k<0) uma cor hex."""
    hx = hx.lstrip("#")
    r, g, b = (int(hx[i:i + 2], 16) for i in (0, 2, 4))
    f = (lambda v: v + (255 - v) * k) if k > 0 else (lambda v: v * (1 + k))
    return "#" + "".join(f"{max(0, min(255, int(f(v)))):02x}" for v in (r, g, b))


def _cantos(c, x0, y0, x1, y1, t, cor_=None, L=None):
    """cantoneiras de mira (HUD) que se fecham em volta de um bloco."""
    u = c.u
    L = L or 46 * u
    cor_ = cor_ or CORES["amarelo"]
    e = c.uid("hud")
    sw = 5 * u
    cs = [(x0, y0, f"M{x0:.1f} {y0 + L:.1f} V{y0:.1f} H{x0 + L:.1f}", -1, -1), (x1, y0, f"M{x1 - L:.1f} {y0:.1f} H{x1:.1f} V{y0 + L:.1f}", 1, -1),
          (x0, y1, f"M{x0:.1f} {y1 - L:.1f} V{y1:.1f} H{x0 + L:.1f}", -1, 1), (x1, y1, f"M{x1 - L:.1f} {y1:.1f} H{x1:.1f} V{y1 - L:.1f}", 1, 1)]
    ps = "".join(f'<path id="{e}{k}" d="{dd}" fill="none" stroke="{cor_}" stroke-width="{sw:.1f}" stroke-linecap="square" opacity="0"/>' for k, (_, _, dd, _, _) in enumerate(cs))
    c.front.append(f'<svg style="position:absolute;left:0;top:0;width:{c.W}px;height:{c.H}px" viewBox="0 0 {c.W} {c.H}">{ps}</svg>')
    for k, (_, _, _, sx, sy) in enumerate(cs):
        c.js.append(f'tl.fromTo("#{e}{k}", {{ x: {-sx * 60 * u:.0f}, y: {-sy * 60 * u:.0f}, opacity: 0 }}, {{ x: 0, y: 0, opacity: 1, duration: 0.45, ease: "power3.out", immediateRender: false }}, {t:.2f});')


def tec_titulo(c, d):
    ls = [x if isinstance(x, dict) else {"texto": x} for x in lst(d.get("linhas"), 2)]
    if not ls:
        raise ValueError("titulo")
    u, W, H = c.u, c.W, c.H
    n = len(ls)
    larg = 0
    ys = []
    for i, l in enumerate(ls):
        txt = str(l.get("texto") or "")
        fs = fit(txt, W - 360 * u, (128 if i == 0 else 88) * u, k=0.58)
        y = H / 2 - (n * 150 * u) / 2 + i * 165 * u
        ys.append((y, fs))
        larg = max(larg, len(txt) * fs * 0.56)
        e = c.uid("tt")
        col = TEXTO if i == 0 else CORES["amarelo"]
        fam = FT if i == 0 else FL
        c.front.append(f'<div id="{e}" style="position:absolute;left:{120*u:.0f}px;top:{y:.0f}px;width:{W - 240*u:.0f}px;text-align:center;font-family:\'{fam}\';font-weight:800;'
                       f'font-size:{fs:.0f}px;line-height:1.1;color:{col};white-space:pre"></div>')
        ti = 0.3 if i == 0 else c.T(l.get("gatilho"), 1.0)
        _deco(c, e, txt, ti, min(1.5, 0.5 + 0.035 * len(txt)))
    x0 = max(60 * u, W / 2 - larg / 2 - 70 * u)
    y0 = ys[0][0] - 50 * u
    y1 = ys[-1][0] + ys[-1][1] * 1.1 + 50 * u
    _cantos(c, x0, y0, W - x0, y1, 0.1)
    ek = c.uid("kick")
    c.front.append(f'<div id="{ek}" style="position:absolute;left:{x0:.0f}px;top:{y0 - 56 * u:.0f}px;font-family:\'{FL}\';font-weight:700;font-size:{26 * u:.0f}px;letter-spacing:0.2em;color:{FRACO}"></div>')
    _deco(c, ek, d.get("kicker") or "// DUX TECH", 0.2, 0.6)


def tec_legenda(c, txt, t):
    u = c.u
    e = c.uid("leg")
    fs = fit(txt, c.W - 260 * u, 40 * u, k=0.62, minimo=24 * u)
    top = c.H - (300 if c.vert else 150) * u
    c.front.append(f'<div id="{e}w" style="position:absolute;left:0;top:{top:.0f}px;width:{c.W}px;text-align:center;opacity:0" data-layout-allow-overlap>'
                   f'<span style="display:inline-block;padding:{10*u:.0f}px {26*u:.0f}px;background:{OC2};border-left:{8*u:.0f}px solid {CORES["amarelo"]};'
                   f'font-family:\'{FL}\';font-weight:800;font-size:{fs:.0f}px;letter-spacing:0.06em;color:{TEXTO}"><span id="{e}" style="white-space:pre"></span></span></div>')
    c.js.append(f'tl.fromTo("#{e}w", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power2.out", immediateRender: false }}, {t:.2f});')
    _deco(c, e, str(txt).upper(), t, min(1.1, 0.4 + 0.025 * len(str(txt))))


def tec_numero(c, d):
    """placar de aeroporto: cada digito numa placa que vira ate o valor; termina quando a fala chega no numero."""
    num = d.get("numero")
    if not num:
        raise ValueError("numero")
    u, W, H = c.u, c.W, c.H
    tg = c.T(d.get("gatilho"), 0.4)
    t = min(tg, 0.6)
    tr = max(t + 0.3, tg - 6.0)
    rola = max(1.2, min(6.0, tg - tr))
    txt = str(num).strip().upper()
    ano = re.fullmatch(r"(1[0-9]|20)\d\d", txt) is not None
    digitos = [i for i, ch in enumerate(txt) if ch.isdigit()]
    fs = min(190 * u, (W - 260 * u) / max(1, sum(0.78 if ch.isalnum() or ch == "%" else 0.4 for ch in txt)) / 1.05)
    tw, th, gap = fs * 0.74, fs * 1.28, 12 * u
    larg = sum((tw if (ch.isalnum() or ch == "%") else fs * 0.36) + gap for ch in txt) - gap
    x = W / 2 - larg / 2
    y = H * (0.36 if not c.vert else 0.42)
    e = c.uid("flap")
    els = []
    for i, ch in enumerate(txt):
        ei = f"{e}{i}"
        if ch.isalnum() or ch == "%":
            els.append(f'<div id="{ei}" style="position:absolute;left:{x:.1f}px;top:{y:.0f}px;width:{tw:.1f}px;height:{th:.1f}px;background:{OC2};border:{3*u:.1f}px solid #2c4478;border-radius:{12*u:.0f}px;overflow:hidden;opacity:0">'
                       f'<div id="{ei}t" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:\'{FL}\';font-weight:800;font-size:{fs:.0f}px;color:{CORES["amarelo"]}">'
                       f'{"0" if ch.isdigit() and not (ano and i < 2) else esc(ch)}</div>'
                       f'<div style="position:absolute;left:0;top:{th / 2 - 2 * u:.1f}px;width:100%;height:{4*u:.1f}px;background:{OC}"></div></div>')
            c.js.append(f'tl.fromTo("#{ei}", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false }}, {t + 0.05 * i:.2f});')
            if ch.isdigit() and not (ano and i < 2):
                v = int(ch)
                pos = len(digitos) - 1 - digitos.index(i)
                passos = (1 + min(pos, 3)) * 10 + v
                dur = rola + 0.15 * min(pos, 3)
                c.js.append(f'(() => {{ const el = document.getElementById("{ei}t"); const o = {{ p: 0 }}; tl.fromTo(o, {{ p: 0 }}, {{ p: 1, duration: {dur:.2f}, ease: "{"power3.out" if rola < 2 else "power2.inOut"}", immediateRender: false, '
                            f'onUpdate: () => {{ const x = o.p * {passos}; const k = Math.floor(x + 1e-6); el.textContent = String(k % 10); el.style.transform = "scaleY(" + (0.15 + 0.85 * Math.abs(Math.cos(Math.PI * (x - k)))).toFixed(3) + ")"; }} }}, {tr:.2f}); }})();')
            x += tw + gap
        else:
            els.append(f'<div id="{ei}" style="position:absolute;left:{x:.1f}px;top:{y + th * 0.1:.0f}px;width:{fs * 0.36:.1f}px;text-align:center;font-family:\'{FL}\';font-weight:800;font-size:{fs:.0f}px;color:{CORES["amarelo"]};opacity:0">{esc(ch)}</div>')
            c.js.append(f'tl.fromTo("#{ei}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, {t + 0.05 * i:.2f});')
            x += fs * 0.36 + gap
    c.front.append(f'<div id="{e}w" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px">{"".join(els)}</div>')
    # barra de progresso embaixo das placas, enchendo enquanto rola
    eb = c.uid("fbar")
    bx = W / 2 - larg / 2
    c.front.append(f'<div style="position:absolute;left:{bx:.0f}px;top:{y + th + 26 * u:.0f}px;width:{larg:.0f}px;height:{6*u:.0f}px;background:#2c4478"></div>'
                   f'<div id="{eb}" style="position:absolute;left:{bx:.0f}px;top:{y + th + 26 * u:.0f}px;width:{larg:.0f}px;height:{6*u:.0f}px;background:{CORES["amarelo"]};box-shadow:0 0 {18*u:.0f}px {CORES["amarelo"]};transform-origin:left center;transform:scaleX(0)"></div>')
    c.js.append(f'tl.fromTo("#{eb}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {rola:.2f}, ease: "none", immediateRender: false }}, {tr:.2f});')
    _cantos(c, bx - 50 * u, y - 46 * u, bx + larg + 50 * u, y + th + 60 * u, t + 0.1)
    if c.d > t + 1.8:
        c.js.append(f'tl.to("#{e}w", {{ scale: 1.04, duration: {c.d - t - 0.6:.2f}, ease: "none", transformOrigin: "50% 45%" }}, {t + 0.6:.2f});')
    leg = d.get("legenda")
    if leg:
        el_ = c.uid("nl")
        c.front.append(f'<div style="position:absolute;left:{100*u:.0f}px;top:{y + th + 90 * u:.0f}px;width:{W - 200*u:.0f}px;text-align:center;font-family:\'{FL}\';font-weight:800;'
                       f'font-size:{fit(leg, W - 200*u, 46*u, k=0.62):.0f}px;letter-spacing:0.1em;color:{TEXTO}"><span id="{el_}" style="white-space:pre"></span></div>')
        _deco(c, el_, str(leg).upper(), t + 0.6, min(1.2, 0.4 + 0.025 * len(str(leg))))


def iso_cubo(cx, by, s, h, cor_, sw):
    """cubo isometrico com o vertice de baixo da frente em (cx, by); s = meia largura, h = altura."""
    dx, dy = s, s * 0.5774 * 0.866 * 1.155 / 1.0 * 0.5  # 30 graus
    dy = s * math.tan(math.radians(30))
    fb, rb, lb = (cx, by), (cx + dx, by - dy), (cx - dx, by - dy)
    ft, rt, lt, bt = (cx, by - h), (cx + dx, by - dy - h), (cx - dx, by - dy - h), (cx, by - 2 * dy - h)
    P = lambda *ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
    st = f'stroke="{TRACO}" stroke-width="{sw:.1f}" stroke-linejoin="round"'
    return (f'<polygon points="{P(lb, fb, ft, lt)}" fill="{cor_}" {st}/>'
            f'<polygon points="{P(fb, rb, rt, ft)}" fill="{_mix(cor_, -0.35)}" {st}/>'
            f'<polygon points="{P(ft, rt, bt, lt)}" fill="{_mix(cor_, 0.35)}" {st}/>')


def _blocos(c, its, xs, by, s, tempos, alturas=None, valores=None):
    """blocos isometricos que sobem do chao, com icone flutuando em cima e rotulo decodificando embaixo."""
    u, W, H = c.u, c.W, c.H
    e = c.uid("iso")
    partes = []
    cores = [CORES[k] for k in PALETA_TEC]
    for i, (it, x, t) in enumerate(zip(its, xs, tempos)):
        cf = cor(it.get("cor"), i) if it.get("cor") else cores[i % len(cores)]
        h = s * (alturas[i] if alturas else 0.9)
        dy = s * math.tan(math.radians(30))
        eg = f"{e}b{i}"
        sombra = f'<polygon points="{x:.1f},{by + 18*u:.1f} {x + s * 1.15:.1f},{by - dy:.1f} {x:.1f},{by - 2 * dy - 18*u:.1f} {x - s * 1.15:.1f},{by - dy:.1f}" fill="{CORES["amarelo"]}" opacity="0.10"/>'
        partes.append(f'<g id="{eg}s" opacity="0">{sombra}</g><g id="{eg}">{iso_cubo(x, by, s, h, cf, 3 * u)}</g>')
        c.js.append(f'tl.fromTo("#{eg}s", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, {t:.2f});')
        c.js.append(f'tl.fromTo("#{eg}", {{ opacity: 0, scaleY: 0.05, svgOrigin: "{x:.0f} {by:.0f}" }}, {{ opacity: 1, scaleY: 1, duration: 0.65, ease: "back.out(1.6)", immediateRender: false }}, {t:.2f});')
        ei = f"{e}i{i}"
        yi = by - h - 2 * dy - s * 0.75
        partes.append(f'<g id="{ei}" opacity="0">{icone_svg(it.get("icone"), x, yi, s * 0.95, cf, 2.0)}</g>')
        c.js.append(f'tl.fromTo("#{ei}", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, {t + 0.35:.2f});')
        rep_ = max(1, int((c.d - t - 1.0) / 1.2))
        c.js.append(f'tl.to("#{ei}", {{ y: -14, duration: 0.6, yoyo: true, repeat: {rep_}, ease: "sine.inOut" }}, {t + 0.8:.2f});')
        rot = it.get("rotulo")
        if rot:
            el_ = c.uid("isol")
            fs = fit(rot, max(s * 2.6, 200 * u), 40 * u, k=0.62)
            c.front.append(f'<div style="position:absolute;left:{x - 300 * u:.0f}px;top:{by + 40 * u:.0f}px;width:{600 * u:.0f}px;text-align:center;font-family:\'{FL}\';font-weight:800;'
                           f'font-size:{fs:.0f}px;letter-spacing:0.08em;color:{TEXTO}"><span id="{el_}" style="white-space:pre"></span></div>')
            _deco(c, el_, str(rot).upper(), t + 0.3, min(0.9, 0.3 + 0.03 * len(str(rot))))
        if valores and valores[i]:
            ev = c.uid("isov")
            c.front.append(f'<div style="position:absolute;left:{x - 300 * u:.0f}px;top:{by + 100 * u:.0f}px;width:{600 * u:.0f}px;text-align:center;font-family:\'{FT}\';font-weight:800;'
                           f'font-size:{fit(valores[i], 520 * u, 64 * u, k=0.58):.0f}px;color:{cf}"><span id="{ev}" style="white-space:pre"></span></div>')
            _deco(c, ev, str(valores[i]).upper(), t + 0.7, 0.8)
        # feixe de luz no chao ligando ao bloco anterior
        if i > 0:
            xa = xs[i - 1] + s + 26 * u
            xb = x - s - 26 * u
            if xb > xa + 30 * u:
                yy = by - dy
                el2 = f"{e}f{i}"
                L = xb - xa
                partes.append(f'<line x1="{xa:.1f}" y1="{yy:.1f}" x2="{xb:.1f}" y2="{yy:.1f}" stroke="#2c4478" stroke-width="{4*u:.1f}" stroke-dasharray="{8*u:.1f} {10*u:.1f}"/>'
                              f'<line id="{el2}" x1="{xa:.1f}" y1="{yy:.1f}" x2="{xb:.1f}" y2="{yy:.1f}" stroke="{CORES["amarelo"]}" stroke-width="{6*u:.1f}" stroke-linecap="round" '
                              f'stroke-dasharray="{50*u:.1f} {L + 100*u:.1f}" stroke-dashoffset="{50*u:.1f}" opacity="0"/>')
                rep2 = max(0, int((c.d - t) / 1.1) - 1)
                c.js.append(f'tl.set("#{el2}", {{ opacity: 1 }}, {max(0, t - 0.4):.2f});')
                c.js.append(f'tl.fromTo("#{el2}", {{ strokeDashoffset: {50*u:.1f} }}, {{ strokeDashoffset: {-L:.1f}, duration: 0.9, ease: "power1.in", repeat: {rep2}, repeatDelay: 0.2, immediateRender: false }}, {max(0, t - 0.4):.2f});')
    _svg(c, e, "".join(partes))


def tec_icones(c, d):
    its = [x if isinstance(x, dict) else {"icone": x} for x in lst(d.get("itens"), 4)]
    if not its:
        raise ValueError("icones")
    u, W, H = c.u, c.W, c.H
    n = len(its)
    larg = W * 0.82 / n
    s = min(140 * u, larg * 0.3)
    xs = [W * 0.09 + larg * (i + 0.5) for i in range(n)]
    by = H * (0.66 if not c.vert else 0.62)
    ts = c.seq(n, ini=0.3, fim=max(0.8, c.d - 3.0))
    tempos = [max(0.2, c.T(it.get("gatilho"), tt)) for it, tt in zip(its, ts)]
    tempos[0] = min(tempos[0], 0.6)
    for i in range(1, n):
        tempos[i] = max(tempos[i], tempos[i - 1] + 0.5)
    _blocos(c, its, xs, by, s, tempos, alturas=[0.7 + 0.25 * ((i * 7) % 3) for i in range(n)])
    c.legenda(d.get("legenda"), max(0.6, c.T(d.get("gatilho_legenda"), min(c.d - 1.5, 1.6))))


def tec_versus(c, d):
    a, b = d.get("a"), d.get("b")
    if not (isinstance(a, dict) and isinstance(b, dict)):
        raise ValueError("versus")
    u, W, H = c.u, c.W, c.H
    t0 = min(0.8, c.T(d.get("gatilho"), 0.3))
    tb = max(t0 + 0.8, c.T(d.get("gatilho_b") or b.get("gatilho"), t0 + 1.6))
    s = 150 * u
    by = H * (0.68 if not c.vert else 0.62)
    xs = [W * 0.3, W * 0.7]
    _blocos(c, [a, b], xs, by, s, [t0, tb], alturas=[float(a.get("altura") or 1.0), float(b.get("altura") or 1.0)],
            valores=[a.get("valor"), b.get("valor")])
    ex = c.uid("vsx")
    c.front.append(f'<div style="position:absolute;left:0;top:{by - 260 * u:.0f}px;width:{W}px;text-align:center;font-family:\'{FL}\';font-weight:800;font-size:{70 * u:.0f}px;color:{CORES["vinho"]}"><span id="{ex}" style="white-space:pre"></span></div>')
    _deco(c, ex, "VS", (t0 + tb) / 2, 0.5)
    c.legenda(d.get("legenda"), max(tb + 0.6, c.T(d.get("gatilho_legenda"), tb + 1.0)))


def t_chat(c, d):
    """conversa com uma IA: a pergunta e digitada e a resposta chega token por token, cada um piscando com a sua cor."""
    perg = str(d.get("pergunta") or "")
    toks = [str(t) for t in (d.get("tokens") or []) if str(t)] or re.findall(r"\s*\S+", str(d.get("resposta") or ""))
    if not perg or not toks:
        raise ValueError("chat")
    u, W, H = c.u, c.W, c.H
    if not c.vert:
        px, pw, py, ph = W * 0.2, W * 0.6, H * 0.08, H * 0.7
    else:
        px, pw, py, ph = W * 0.06, W * 0.88, H * 0.3, H * 0.56
    e = c.uid("chat")
    fs = 40 * u
    c.back.append(f'<div id="{e}p" style="position:absolute;left:{px:.0f}px;top:{py:.0f}px;width:{pw:.0f}px;height:{ph:.0f}px;background:#0f1f40;border:{3*u:.1f}px solid #2c4478;border-radius:{26*u:.0f}px;opacity:0">'
                  f'<div style="height:{70*u:.0f}px;border-bottom:{2*u:.1f}px solid #2c4478;display:flex;align-items:center;gap:{12*u:.0f}px;padding:0 {28*u:.0f}px">'
                  + "".join(f'<span style="width:{16*u:.0f}px;height:{16*u:.0f}px;border-radius:50%;background:{k}"></span>' for k in (CORES["vinho"], CORES["rosa"], CORES["claro"]))
                  + f'<span style="margin-left:{16*u:.0f}px;font-family:\'{FL}\';font-weight:700;font-size:{26*u:.0f}px;letter-spacing:0.18em;color:{FRACO}">ASSISTENTE DE IA</span></div></div>')
    c.js.append(f'tl.fromTo("#{e}p", {{ opacity: 0, y: 40, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "power3.out", immediateRender: false }}, 0.1);')
    tq = 0.5
    dq = min(1.6, 0.25 + 0.045 * len(perg))
    qw = min(pw * 0.72, len(perg) * fs * 0.56 + 60 * u)
    c.front.append(f'<div id="{e}q" style="position:absolute;left:{px + pw - qw - 34*u:.0f}px;top:{py + 110*u:.0f}px;width:{qw:.0f}px;padding:{18*u:.0f}px {26*u:.0f}px;border-radius:{24*u:.0f}px {24*u:.0f}px {6*u:.0f}px {24*u:.0f}px;'
                   f'background:{CORES["amarelo"]};color:{TINTA};font-family:\'{FT}\';font-weight:700;font-size:{fs:.0f}px;line-height:1.3;opacity:0"><span id="{e}qs" style="display:inline-block;clip-path:inset(-20% 100% -20% 0%)">{esc(perg)}</span></div>')
    c.js.append(f'tl.fromTo("#{e}q", {{ opacity: 0, scale: 0.8, transformOrigin: "100% 100%" }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, {tq:.2f});')
    c.js.append(f'tl.fromTo("#{e}qs", {{ clipPath: "inset(-20% 100% -20% 0%)" }}, {{ clipPath: "inset(-20% -2% -20% 0%)", duration: {dq:.2f}, ease: "steps({max(4, len(perg))})", immediateRender: false }}, {tq + 0.15:.2f});')
    # digitando...
    td = tq + dq + 0.35
    ta = max(td + 0.9, c.T(d.get("gatilho"), td + 0.9))
    for k in range(3):
        c.front.append(f'<div id="{e}d{k}" style="position:absolute;left:{px + 60*u + k * 34*u:.0f}px;top:{py + 300*u:.0f}px;width:{18*u:.0f}px;height:{18*u:.0f}px;border-radius:50%;background:{FRACO};opacity:0"></div>')
        c.js.append(f'tl.fromTo("#{e}d{k}", {{ opacity: 0.2 }}, {{ opacity: 1, duration: 0.25, yoyo: true, repeat: {max(1, int((ta - td) / 0.25) - 1)}, ease: "sine.inOut", immediateRender: false }}, {td + 0.1 * k:.2f});')
        c.js.append(f'tl.set("#{e}d{k}", {{ opacity: 0 }}, {ta:.2f});')
    # resposta token por token
    iv = max(0.12, min(0.32, (c.d - ta - 1.6) / max(1, len(toks))))
    spans = []
    for j, tk in enumerate(toks):
        cor_ = CORES[PALETA_TEC[j % len(PALETA_TEC)]]
        spans.append(f'<span id="{e}t{j}" style="opacity:0;border-radius:{8*u:.0f}px;white-space:pre-wrap">{html.escape(tk)}</span>')
        tj = ta + j * iv
        c.js.append(f'tl.fromTo("#{e}t{j}", {{ opacity: 0, backgroundColor: "{cor_}", color: "{TINTA}" }}, {{ opacity: 1, duration: 0.05, immediateRender: false }}, {tj:.2f});')
        c.js.append(f'tl.to("#{e}t{j}", {{ backgroundColor: "rgba(0,0,0,0)", color: "{TEXTO}", duration: 0.5, ease: "power1.out" }}, {tj + 0.25:.2f});')
    aw = pw - 120 * u
    c.front.append(f'<div style="position:absolute;left:{px + 34*u:.0f}px;top:{py + 270*u:.0f}px;width:{aw:.0f}px;padding:{18*u:.0f}px {26*u:.0f}px;border-radius:{24*u:.0f}px {24*u:.0f}px {24*u:.0f}px {6*u:.0f}px;'
                   f'background:{OC2};font-family:\'{FT}\';font-weight:600;font-size:{fs:.0f}px;line-height:1.45;color:{TEXTO}">{"".join(spans)}</div>')
    # contador de tokens
    ec = c.uid("tkn")
    c.front.append(f'<div id="{ec}" style="position:absolute;left:{px + pw - 380*u:.0f}px;top:{py + ph - 70*u:.0f}px;width:{340*u:.0f}px;text-align:right;font-family:\'{FL}\';font-weight:800;font-size:{32*u:.0f}px;color:{CORES["rosa"]}">0 tokens</div>')
    c.js.append(f'(() => {{ const el = document.getElementById("{ec}"); const o = {{ v: 0 }}; tl.fromTo(o, {{ v: 0 }}, {{ v: {len(toks)}, duration: {len(toks) * iv:.2f}, ease: "none", immediateRender: false, '
                f'onUpdate: () => {{ el.textContent = Math.min({len(toks)}, Math.floor(o.v + 1)) + " tokens"; }} }}, {ta:.2f}); }})();')
    c.legenda(d.get("legenda"), max(ta + 1.0, c.T(d.get("gatilho_legenda"), c.d - 2.2)))


def transicoes_tec(cortes, W, H):
    """troca de cena em pixels: a tela vira uma grade de quadrados que acende na diagonal e apaga."""
    u = min(W, H) / 1080
    nx = 12 if W > H else 7
    lado = W / nx
    ny = int(math.ceil(H / lado))
    els, js = [], []
    for iy in range(ny):
        for ix in range(nx):
            e = f"px{ix}_{iy}"
            cor_ = CORES["amarelo"] if (ix * 7 + iy * 3) % 11 == 0 else OC2
            els.append(f'<div id="{e}" style="position:absolute;left:{ix * lado:.1f}px;top:{iy * lado:.1f}px;width:{lado + 1:.1f}px;height:{lado + 1:.1f}px;background:{cor_}"></div>')
            js.append(f'tl.set("#{e}", {{ scale: 0 }}, 0);')
            for k, t in enumerate(cortes):
                dg = (ix + iy) / (nx + ny) if k % 2 == 0 else (nx - ix + iy) / (nx + ny)
                js.append(f'tl.fromTo("#{e}", {{ scale: 0 }}, {{ scale: 1, duration: 0.14, ease: "power2.out", immediateRender: false }}, {t - 0.3 + dg * 0.18:.3f});')
                js.append(f'tl.to("#{e}", {{ scale: 0, duration: 0.16, ease: "power2.in" }}, {t + 0.02 + dg * 0.2:.3f});')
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


# ---------------- cenas com imagem (30/12/2026): foto real, documento real, jornal com desenho ----------------
ESTILO_IA = {"dustlight": "vintage storybook illustration in sepia, black ink and warm gold tones on aged paper",
             "duxmundi": "flat illustration in wine red, soft pink and cream colors",
             "tec": "flat tech illustration in navy blue, cyan and white",
             "bvamr": "childlike notebook doodle with bright crayon colors on white paper",
             "futebol": "retro 1970s sports magazine illustration, flat muted colors (mustard, faded red, navy, grass green) on cream paper"}.get(MARCA, "flat illustration")
JORNAL = {"dustlight": ("THE DUSTLIGHT GAZETTE", "Illustration"), "duxmundi": ("GAZETA DUX MUNDI", "Ilustração"),
          "tec": ("DUX TECH NEWS", "Ilustração"), "bvamr": ("JORNAL DO MUNDO REAL", "Ilustração"), "futebol": ("GAZETA DO FUTEBOL RAIZ", "Ilustração")}.get(MARCA, ("GAZETA", "Ilustração"))


def tam_img(path):
    """(w, h) de um JPEG/PNG sem PIL."""
    try:
        b = open(path, "rb").read(200000)
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
        k = 2
        while k < len(b) - 9:
            if b[k] != 0xFF:
                k += 1
                continue
            m = b[k + 1]
            if m in (0xC0, 0xC1, 0xC2):
                return int.from_bytes(b[k + 7:k + 9], "big"), int.from_bytes(b[k + 5:k + 7], "big")
            k += 2 + int.from_bytes(b[k + 2:k + 4], "big")
    except OSError:
        pass
    return 1600, 1000


def _img_spec(c, d):
    rel = d.get("_img")
    if not rel or not os.path.exists(os.path.join(c.pasta or "", rel)):
        raise ValueError("sem imagem")
    w, h = tam_img(os.path.join(c.pasta, rel))
    return rel, w / max(h, 1)


FILTRO_FOTO = {"dustlight": "filter:sepia(0.35) contrast(1.05);",
               "futebol": "filter:sepia(0.22) saturate(0.85) contrast(1.06);"}.get(MARCA, "")  # futebol: cara de foto de revista antiga


def _chave(c, txt, t, x, y, maxw):
    if not txt:
        return
    u = c.u
    e = c.uid("ch")
    fs = fit(txt, maxw, 76 * u, k=0.62, minimo=40 * u)
    c.front.append(f'<div id="{e}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;max-width:{maxw:.0f}px;padding:{6*u:.0f}px {24*u:.0f}px;'
                   f'background:{OC}e6;font-family:\'{FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.05;letter-spacing:0.02em;'
                   f'color:{TEXTO};border-left:{10*u:.0f}px solid {CORES["amarelo"]}">{esc(txt, True)}</div>')
    c.anim(e, t, "{ opacity: 0, x: -80 }", '{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }')


def _credito(c, txt):
    if not txt:
        return
    u = c.u
    y = c.H * 0.875 if c.vert else c.H - 58 * u
    c.front.append(f'<div style="position:absolute;left:0;top:{y:.0f}px;width:{c.W}px;text-align:center;font-family:\'{FL}\';'
                   f'font-size:{19*u:.0f}px;color:{FRACO};letter-spacing:0.04em" data-layout-allow-overlap>{esc(txt)}</div>')


def t_foto(c, d):
    rel, ar = _img_spec(c, d)
    u, W, H = c.u, c.W, c.H
    lado = 1 if sum(map(ord, c.p)) % 2 else -1
    if c.vert:
        bw = W - 140 * u
        bh = min(bw / max(ar, 0.6), H * 0.42)
        x, y = (W - bw) / 2, H * 0.30
    elif ar < 0.95:  # retrato: moldura alta de um lado, frase do outro
        bh = H - 260 * u
        bw = bh * max(ar, 0.62)
        x, y = (W / 2 + 80 * u) if lado > 0 else (W / 2 - 80 * u - bw), 110 * u
    else:
        bw = min(1240 * u, (H - 300 * u) * ar)
        bh = bw / ar
        x, y = (W - bw) / 2 + lado * 60 * u, (H - bh) / 2 - 30 * u
    e, im = c.uid("fo"), c.uid("im")
    pad = 16 * u
    papel = {"tec": "#e8f1ff", "futebol": "#ffffff"}.get(MARCA, "#fbf3e2")
    c.back.append(f'<div id="{e}" style="position:absolute;left:{x - pad:.0f}px;top:{y - pad:.0f}px;width:{bw + 2*pad:.0f}px;height:{bh + 2*pad:.0f}px;'
                  f'background:{papel};padding:{pad:.0f}px;box-shadow:0 {30*u:.0f}px {80*u:.0f}px rgba(0,0,0,0.65)">'
                  f'<div style="width:100%;height:100%;overflow:hidden"><img id="{im}" src="{rel}" style="width:100%;height:100%;object-fit:cover;'
                  f'{FILTRO_FOTO}"></div></div>')
    rot = lado * (2.5 + (sum(map(ord, c.p)) % 3))
    c.js.append(f'tl.fromTo("#{e}", {{ y: {H*0.9:.0f}, rotation: {-rot*3:.1f}, opacity: 1 }}, {{ y: 0, rotation: {rot*0.4:.1f}, duration: 0.85, ease: "power3.out" }}, 0.05);')
    c.js.append(f'tl.to("#{e}", {{ rotation: {-rot*0.3:.1f}, duration: {max(1.0, c.d - 0.9):.2f}, ease: "none" }}, 0.9);')
    c.js.append(f'tl.fromTo("#{im}", {{ scale: 1.04, xPercent: 0 }}, {{ scale: 1.2, xPercent: {-lado * 3}, yPercent: -2, duration: {c.d:.2f}, ease: "none" }}, 0);')
    if c.vert:
        _chave(c, d.get("chave"), c.T(d.get("gatilho"), 1.0), 70 * u, y + bh + 70 * u, W - 140 * u)
    elif ar < 0.95:
        cx = 150 * u if lado > 0 else W / 2 + 80 * u
        _chave(c, d.get("chave"), c.T(d.get("gatilho"), 1.0), cx, H / 2 - 60 * u, W / 2 - 260 * u)
    else:
        _chave(c, d.get("chave"), c.T(d.get("gatilho"), 1.0), 110 * u, H - 230 * u, W - 400 * u)
    _credito(c, d.get("_credito"))


def t_documento(c, d):
    """documento/recorte real: entra como papel na mesa e a camera desce lendo de cima a baixo."""
    rel, ar = _img_spec(c, d)
    u, W, H = c.u, c.W, c.H
    bw = min(W - 160 * u, H * 0.48 * ar) if c.vert else min(980 * u, W * 0.55)
    bh = bw / ar
    x = (W - bw) / 2
    y0 = (H * 0.29) if c.vert else 90 * u
    vis = (H * 0.5) if c.vert else H - 180 * u  # altura visivel
    if c.vert:
        vis = bh  # no Short o documento inteiro cabe: nao sobe por cima da legenda
    desce = max(0.0, bh - vis)
    e = c.uid("doc")
    c.back.append(f'<div id="{e}" style="position:absolute;left:{x:.0f}px;top:{y0:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px;'
                  f'box-shadow:0 {30*u:.0f}px {90*u:.0f}px rgba(0,0,0,0.7)"><img src="{rel}" style="width:100%;height:100%;display:block">'
                  f'<div style="position:absolute;left:{bw*0.12:.0f}px;top:{-18*u:.0f}px;width:{150*u:.0f}px;height:{40*u:.0f}px;background:rgba(255,240,200,0.55);transform:rotate(-4deg)"></div>'
                  f'<div style="position:absolute;right:{bw*0.12:.0f}px;top:{-14*u:.0f}px;width:{150*u:.0f}px;height:{40*u:.0f}px;background:rgba(255,240,200,0.55);transform:rotate(5deg)"></div></div>')
    c.js.append(f'tl.fromTo("#{e}", {{ y: {H*0.6:.0f}, rotation: -6, scale: 0.9 }}, {{ y: 0, rotation: -1.2, scale: 1, duration: 0.8, ease: "power3.out" }}, 0.05);')
    if desce > 0:
        c.js.append(f'tl.to("#{e}", {{ y: {-desce:.0f}, rotation: 0.8, duration: {max(1.0, c.d - 1.6):.2f}, ease: "sine.inOut" }}, 1.0);')
    else:
        c.js.append(f'tl.to("#{e}", {{ scale: 1.08, rotation: 0.8, duration: {max(1.0, c.d - 1.0):.2f}, ease: "none" }}, 0.9);')
    if c.vert:
        _chave(c, d.get("chave"), c.T(d.get("gatilho"), 1.2), 70 * u, H * 0.80, W - 140 * u)
    else:
        _chave(c, d.get("chave"), c.T(d.get("gatilho"), 1.2), 90 * u, H - 230 * u, x - 130 * u if x > 500 * u else W - 400 * u)
    _credito(c, d.get("_credito"))


def t_jornal(c, d):
    """pagina de jornal: manchete em texto de verdade + desenho (IA, sem rosto) ou foto livre."""
    rel, ar = _img_spec(c, d)
    manchete = d.get("manchete") or d.get("titulo")
    if not manchete:
        raise ValueError("jornal sem manchete")
    u, W, H = c.u, c.W, c.H
    pw = (W - 100 * u) if c.vert else 1180 * u
    ph = (H * 0.56) if c.vert else H - 120 * u
    x, y = (W - pw) / 2, (H * 0.28) if c.vert else 60 * u
    pad = 44 * u
    iw = pw - 2 * pad
    fh = min(iw / ar, ph * (0.42 if c.vert else 0.46))
    nome, selo = JORNAL
    data = d.get("data") or ""
    fsm = fit(manchete, iw * 1.0, 74 * u, k=0.56, minimo=40 * u)
    e, im = c.uid("jn"), c.uid("ji")
    linhas = "".join(f'<i style="display:block;height:{9*u:.0f}px;margin:{10*u:.0f}px 0;background:#8b8170;border-radius:2px;width:{w}%"></i>'
                     for w in (100, 96, 100, 82, 100, 90))
    cols = "".join(f"<div>{linhas}</div>" for _ in range(2 if c.vert else 3))
    sub = d.get("subtitulo") or ""
    c.back.append(f'<div id="{e}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{pw:.0f}px;height:{ph:.0f}px;background:#efe6cf;color:#1d1912;'
                  f'padding:{pad*0.8:.0f}px {pad:.0f}px;box-shadow:0 {40*u:.0f}px {90*u:.0f}px rgba(0,0,0,0.75);overflow:hidden">'
                  f'<div style="font-family:\'Playfair Display\';font-weight:900;font-size:{56*u:.0f}px;text-align:center;letter-spacing:0.06em;border-bottom:{4*u:.0f}px double #1d1912;padding-bottom:{6*u:.0f}px">{esc(nome)}</div>'
                  f'<div style="display:flex;justify-content:space-between;font-family:\'EB Garamond\';font-size:{19*u:.0f}px;border-bottom:1px solid #1d1912;padding:{5*u:.0f}px 0;margin-bottom:{14*u:.0f}px">'
                  f'<span>Nº {100 + sum(map(ord, c.p)) % 800}</span><span>{esc(data, True)}</span><span>{"Edição extra" if LG == "pt" else "Extra edition"}</span></div>'
                  f'<div style="font-family:\'Playfair Display\';font-weight:900;font-size:{fsm:.0f}px;line-height:1.02;text-align:center;text-transform:uppercase;margin-bottom:{14*u:.0f}px">{esc(manchete)}</div>'
                  f'<div style="width:100%;height:{fh:.0f}px;overflow:hidden;border:1px solid #1d1912"><img id="{im}" src="{rel}" style="width:100%;height:100%;object-fit:cover"></div>'
                  f'<div style="font-family:\'EB Garamond\';font-style:italic;font-size:{21*u:.0f}px;margin:{8*u:.0f}px 0 {6*u:.0f}px">{esc(sub)}</div>'
                  f'<div style="display:grid;grid-template-columns:repeat({2 if c.vert else 3},1fr);gap:{26*u:.0f}px">{cols}</div>'
                  f'<div style="position:absolute;right:{18*u:.0f}px;bottom:{10*u:.0f}px;font-family:\'EB Garamond\';font-size:{15*u:.0f}px;color:#6b6254">'
                  f'{esc(selo if not d.get("_credito") else d["_credito"])}</div></div>')
    lado = 1 if sum(map(ord, c.p)) % 2 else -1
    c.js.append(f'tl.fromTo("#{e}", {{ scale: 2.4, rotation: {lado * 14}, opacity: 0 }}, {{ scale: 1, rotation: {-lado * 1.5}, opacity: 1, duration: 0.8, ease: "power4.out" }}, 0.05);')
    zoom = 1.05 if c.vert else 1.3
    c.js.append(f'tl.to("#{e}", {{ scale: {zoom}, y: {(ph * 0.12 if not c.vert else 0):.0f}, rotation: {lado * 0.8}, duration: {max(1.0, c.d - 1.4):.2f}, ease: "sine.inOut" }}, 1.1);')
    c.js.append(f'tl.fromTo("#{im}", {{ scale: 1 }}, {{ scale: 1.12, duration: {c.d:.2f}, ease: "none" }}, 0);')

# ---------------- placar (Futebol Raiz, 30/12/2026): vale em vertical e horizontal ----------------
COR_TIME = {"amarelo": "#e8b931", "azul": "#3d5a8a", "vermelho": "#b5452f", "verde": "#2f5d3a", "branco": "#f7f3ea",
            "preto": "#1e1a16", "celeste": "#7fb3d5", "laranja": "#e07b2e", "grena": "#7a2333", "cinza": "#8c8577", "roxo": "#5b3f7a"}


def _cor_time(nome, padrao):
    return COR_TIME.get(norm(nome), padrao)


def _claro(hexa):
    h = hexa.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b > 150


def t_placar(c, d):
    """placar de jogo: dois times com a cor da camisa, digitos rolando ate o resultado quando a fala chega nele,
    e ate 4 gols (minuto + autor) entrando um a um. Ex.: {"tipo":"placar","time_a":"Itália","cor_a":"azul","gols_a":3,
    "time_b":"Brasil","cor_b":"amarelo","gols_b":2,"gols":[{"min":"5'","autor":"Rossi","lado":"a"}],"gatilho":"três a dois"}"""
    ta, tb = str(d.get("time_a") or "").strip(), str(d.get("time_b") or "").strip()
    try:
        ga, gb = int(d.get("gols_a")), int(d.get("gols_b"))
    except (TypeError, ValueError):
        raise ValueError("placar")
    if not ta or not tb or not (0 <= ga <= 19 and 0 <= gb <= 19):
        raise ValueError("placar")
    u, W, H = c.u, c.W, c.H
    tg = c.T(d.get("gatilho"), 1.2)
    t0 = 0.15
    bw = min(W - 120 * u, 1300 * u)
    bh = (560 if c.vert else 470) * u
    x0, y0 = (W - bw) / 2, (H * 0.27 if c.vert else 120 * u)
    e = c.uid("pl")
    ca, cb = _cor_time(d.get("cor_a"), CORES["azul"]), _cor_time(d.get("cor_b"), CORES["amarelo"])
    lado = []
    for k, (nome, cor_, gols, cx) in enumerate([(ta, ca, ga, x0 + bw * 0.27), (tb, cb, gb, x0 + bw * 0.73)]):
        fs = fit(nome, bw * 0.40, (96 if c.vert else 84) * u, k=0.5, minimo=40 * u)
        en, ej = f"{e}n{k}", f"{e}j{k}"
        lado.append(f'<div id="{en}" style="position:absolute;left:{cx - bw * 0.22:.0f}px;top:{y0 + 40 * u:.0f}px;width:{bw * 0.44:.0f}px;text-align:center">'
                    f'<div style="display:inline-block;padding:{4*u:.0f}px {22*u:.0f}px;background:{cor_};color:{TINTA if _claro(cor_) else PAPEL};'
                    f'border:{5*u:.0f}px solid {PAPEL};font-family:\'{FT}\';font-weight:700;font-size:{fs:.0f}px;line-height:1.1;white-space:nowrap">{esc(nome, True)}</div></div>')
        c.js.append(f'tl.fromTo("#{en}", {{ opacity: 0, y: -30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, {t0 + 0.25 + 0.15 * k:.2f});')
        # janela do digito: fita 0..gols que rola ate o resultado (so transform)
        dh = 250 * u
        fita = "".join(f"<span style='display:block;height:{dh:.0f}px'>{n}</span>" for n in range(gols + 1))
        lado.append(f'<div style="position:absolute;left:{cx - 105 * u:.0f}px;top:{y0 + bh - dh - 70 * u:.0f}px;width:{210 * u:.0f}px;height:{dh:.0f}px;overflow:hidden;'
                    f'background:{PAPEL};border:{6*u:.0f}px solid {CORES["rosa"]};font-family:\'{FT}\';font-weight:700;font-size:{dh * 0.9:.0f}px;line-height:{dh:.0f}px;'
                    f'text-align:center;color:{TINTA}"><div id="{ej}">{fita}</div></div>')
        if gols:  # o resultado aparece cedo (no maximo no gatilho) e fica na tela o resto da cena
            dur_ = min(0.45 * gols, max(0.5, c.d * 0.35))
            ini = max(t0 + 0.7, min(tg, c.d * 0.35) - dur_)
            c.js.append(f'tl.fromTo("#{ej}", {{ y: 0 }}, {{ y: {-dh * gols:.0f}, duration: {dur_:.2f}, ease: "steps({gols})" }}, {ini:.2f});')
    c.front.append(f'<div id="{e}" style="position:absolute;left:{x0:.0f}px;top:{y0:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px;background:{TINTA};'
                   f'outline:{8*u:.0f}px solid {CORES["rosa"]};outline-offset:-{24*u:.0f}px;box-shadow:0 {24*u:.0f}px {60*u:.0f}px rgba(0,0,0,0.35)"></div>')
    c.front.append(f'<div style="position:absolute;left:{W / 2 - 30 * u:.0f}px;top:{y0 + bh - 70 * u - 170 * u:.0f}px;width:{60*u:.0f}px;text-align:center;'
                   f'font-family:\'{FT}\';font-weight:700;font-size:{110*u:.0f}px;color:{PAPEL}">X</div>')
    c.front.extend(lado)
    c.anim(e, t0, "{ opacity: 0, scale: 0.85 }", '{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.5)" }')
    # gols: lista embaixo do placar, cada um entra no seu gatilho (ou em sequencia)
    gols = [x for x in (d.get("gols") or []) if isinstance(x, dict) and x.get("autor")][:4]
    yl = y0 + bh + 40 * u
    hl = (88 if c.vert else 62) * u
    g0 = max(t0 + 0.9, min(tg, c.d * 0.35) - 0.3)
    tempos = c.seq(len(gols), ini=g0, fim=min(c.d - 0.8, g0 + 0.55 * len(gols))) if gols else []
    for k, (gl, tt) in enumerate(zip(gols, tempos)):
        tt = c.T(gl.get("gatilho"), tt) if gl.get("gatilho") else tt
        eg = c.uid("gl")
        a = str(gl.get("lado") or "a").lower().startswith("a")
        txt = (str(gl.get("min") or "").strip() + "  " + str(gl["autor"]).strip()).strip()
        fs = fit(txt, bw * 0.46, (54 if c.vert else 40) * u, k=0.5, minimo=26 * u)
        cx = x0 + (bw * 0.03 if a else bw * 0.53)
        if c.vert:
            yk = yl + k * hl
        else:
            yk = yl + (k // 2) * hl
            cx = x0 + (bw * 0.03 if k % 2 == 0 else bw * 0.53)
        c.front.append(f'<div id="{eg}" style="position:absolute;left:{cx:.0f}px;top:{yk:.0f}px;width:{bw * 0.44:.0f}px;text-align:{"left" if a else "right"};'
                       f'font-family:\'{FL}\';font-weight:700;font-size:{fs:.0f}px;line-height:1.3;color:{TEXTO};white-space:nowrap">'
                       f'<span style="display:inline-block;width:{0.7*fs:.0f}px;height:{0.7*fs:.0f}px;border-radius:50%;background:{ca if a else cb};'
                       f'border:{4*u:.0f}px solid {TINTA};margin:0 {14*u:.0f}px;vertical-align:-0.05em"></span>{esc(txt, True)}</div>')
        c.anim(eg, tt, "{ opacity: 0, x: " + ("-60" if a else "60") + " }", '{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }')
    if not gols:
        c.legenda(d.get("legenda"), max(tg + 0.6, c.T(d.get("gatilho_legenda"), tg + 1.0)))


TIPOS = {"mapa": t_mapa, "mundo": t_mundo, "silhueta": t_silhueta, "comparar": t_comparar, "bandeiras": t_bandeiras,
         "numero": t_numero, "linha_do_tempo": t_linha, "titulo": t_titulo, "citacao": t_citacao, "espaco": t_espaco,
         "icones": t_icones, "grafico": t_grafico, "versus": t_versus,
         "tokens": t_tokens, "fluxo": t_fluxo, "rede": t_rede, "morph": t_morph, "chat": t_chat,
         "foto": t_foto, "documento": t_documento, "jornal": t_jornal, "placar": t_placar}
ALIAS = {"linha": "linha_do_tempo", "bandeira": "bandeiras", "comparacao": "comparar", "mapa_mundi": "mundo", "frase": "citacao", "space": "espaco", "orbita": "espaco", "icone": "icones", "processo": "icones", "etapas": "icones", "barras": "grafico", "vs": "versus", "comparar_coisas": "versus", "photo": "foto", "imagem": "foto", "document": "documento", "newspaper": "jornal", "manchete": "jornal", "placares": "placar", "resultado": "placar", "score": "placar"}


def palavras_fortes(narr, n=5):
    ws = [w for w in re.findall(r"[\wÀ-ú]+", narr or "") if len(w) > 3]
    return " ".join(ws[:n]) or "..."


PASTA = [None]


def montar_cena(pid, d_cena, narr, vd, W, H, cam, assets, legenda=False):
    """devolve (html, tipo_usado, camera_de_saida)."""
    spec = d_cena if isinstance(d_cena, dict) else {}
    tipo = norm(str(spec.get("tipo") or "").replace("_", " ").replace("-", " ")).replace(" ", "_")
    tipo = ALIAS.get(tipo, tipo)
    d = round(vd + 0.45, 2)
    try:
        c = Cena(pid, d, narr, vd, W, H, cam if tipo in ("mapa", "mundo") else None, assets)
        TIPOS[tipo](c, spec)
        if legenda:
            c.karaoke(narr)
        mapa = tipo in ("mapa", "mundo")
        return c.html(fundo=tipo != "espaco", mov=not mapa), tipo, (c.cam_out if mapa else cam)
    except Exception as e:  # noqa: BLE001
        print(f"cena {pid}: tipo {tipo!r} falhou ({type(e).__name__}: {e}); usando titulo", flush=True)
        c = Cena(pid, d, narr, vd, W, H, None, assets)
        txt = spec.get("legenda") or spec.get("titulo") or spec.get("texto") or palavras_fortes(narr)
        t_titulo(c, {"linhas": [{"texto": txt}]})
        if legenda:
            c.karaoke(narr)
        return c.html(), "titulo*", cam


def capitulo_html(pid, n, titulo, W, H):
    u = min(W, H) / 1080
    fs = fit(titulo, W - 300 * u, 150 * u, k=0.55)
    return f"""<template>
  <style>#root {{ position: absolute; inset: 0; background: {OC}; overflow: hidden; }}</style>
  <div id="root" data-composition-id="{pid}" data-width="{W}" data-height="{H}">
    <div style="position:absolute;inset:0;{fundo_css(u)}"></div>
    <div id="{pid}-n" style="position:absolute;left:{150*u:.0f}px;top:{H/2 - 170*u:.0f}px;font-family:'{FL}';font-weight:800;font-size:{48*u:.0f}px;letter-spacing:0.3em;color:{CORES['mostarda']}">{TXT_CAP} {n}</div>
    <div id="{pid}-t" style="position:absolute;left:{144*u:.0f}px;top:{H/2 - 90*u:.0f}px;width:{W - 300*u:.0f}px;font-family:'{FT}';font-weight:900;font-size:{fs:.0f}px;line-height:1.05;color:{TEXTO}">{esc(titulo)}</div>
    <div id="{pid}-l" style="position:absolute;left:{150*u:.0f}px;top:{H/2 + 120*u:.0f}px;width:{500*u:.0f}px;height:{8*u:.0f}px;background:{CORES['terracota']};transform-origin:left center"></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{pid}-n", {{ opacity: 0, x: -50 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }}, 0.15);
    tl.fromTo("#{pid}-t", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, 0.3);
    tl.fromTo("#{pid}-l", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.7, ease: "power2.inOut" }}, 0.6);
    tl.to(["#{pid}-n", "#{pid}-t", "#{pid}-l"], {{ opacity: 0, duration: 0.3 }}, {CARD - 0.4});
    window.__timelines["{pid}"] = tl;
  </script>
</template>
"""


def transicoes_html(cortes, total, W, H):
    """painel que varre a tela na troca de cena (no lugar do corte seco). Cobre o corte por ~0,15 s; a direcao alterna."""
    u = min(W, H) / 1080
    faixa, corpo = CORES["amarelo"], (CORES["azul"] if CLARO else OC2)
    els, js = [], []
    for k, t in enumerate(cortes):
        e = f"tr{k}"
        modo = k % 3
        if modo < 2:  # horizontal: esquerda->direita ou direita->esquerda
            sx = 1 if modo == 0 else -1
            ww = W + 60 * u
            els.append(f'<div id="{e}" style="position:absolute;left:0;top:0;width:{ww:.0f}px;height:{H}px;opacity:0" data-layout-allow-overflow>'
                       f'<div style="position:absolute;{"right" if sx > 0 else "left"}:0;top:0;width:{30*u:.0f}px;height:{H}px;background:{faixa}"></div>'
                       f'<div style="position:absolute;{"left" if sx > 0 else "right"}:0;top:0;width:{ww - 30*u:.0f}px;height:{H}px;background:{corpo}"></div></div>')
            js.append(f'tl.fromTo("#{e}", {{ x: {-sx * ww:.0f}, opacity: 1 }}, {{ x: 0, opacity: 1, duration: 0.26, ease: "power2.in" }}, {t - 0.26:.2f});')
            js.append(f'tl.to("#{e}", {{ x: {sx * ww:.0f}, duration: 0.3, ease: "power2.out" }}, {t + 0.04:.2f});')
            js.append(f'tl.set("#{e}", {{ opacity: 0 }}, {t + 0.36:.2f});')
        else:  # vertical, de cima para baixo
            hh = H + 60 * u
            els.append(f'<div id="{e}" style="position:absolute;left:0;top:0;width:{W}px;height:{hh:.0f}px;opacity:0" data-layout-allow-overflow>'
                       f'<div style="position:absolute;left:0;bottom:0;width:{W}px;height:{30*u:.0f}px;background:{faixa}"></div>'
                       f'<div style="position:absolute;left:0;top:0;width:{W}px;height:{hh - 30*u:.0f}px;background:{corpo}"></div></div>')
            js.append(f'tl.fromTo("#{e}", {{ y: {-hh:.0f}, opacity: 1 }}, {{ y: 0, opacity: 1, duration: 0.26, ease: "power2.in" }}, {t - 0.26:.2f});')
            js.append(f'tl.to("#{e}", {{ y: {hh:.0f}, duration: 0.3, ease: "power2.out" }}, {t + 0.04:.2f});')
            js.append(f'tl.set("#{e}", {{ opacity: 0 }}, {t + 0.36:.2f});')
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


def raiz_html(total, hosts, audios, W, H):
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>{chr(10) + '    <script src="' + VIVUS + '"></script>' if CADERNO or TEC else ""}{chr(10) + '    <script src="' + FLUBBER + '"></script>' if MARCA == "tec" else ""}
    <style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {OC}; }}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
      {chr(10).join('      ' + h for h in hosts).strip()}
      {chr(10).join('      ' + a for a in audios).strip()}
    </div>
    <script>window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
  </body>
</html>
"""


def montar_projeto(pasta, cenas, duracoes, capitulos=None, W=1920, H=1080, audio_pat="assets/audio/f{i:02d}.mp3", legenda=False):
    """cenas: [{"narration", "cena"}]; duracoes: s de voz por cena; capitulos: {indice: (n, titulo)}.
    Devolve (total, marcas de capitulo, tipos)."""
    capitulos = capitulos or {}
    os.makedirs(f"{pasta}/compositions", exist_ok=True)
    PASTA[0] = pasta
    try:
        import imagens
        imagens.preparar(cenas, pasta, LG, ESTILO_IA, vertical=H > W, jornal_foto=MARCA == "futebol")
    except Exception as e:  # noqa: BLE001
        print("imagens: preparo falhou:", e, flush=True)
    t, hosts, audios, marcas, tipos, cam, assets = 0.0, [], [], [], [], None, set()
    cortes = []
    for i, (c, vd) in enumerate(zip(cenas, duracoes)):
        if i in capitulos:
            n, tit = capitulos[i]
            m, sec = divmod(int(t), 60)
            marcas.append(f"{m}:{sec:02d} {tit}")
            if i > 0:
                pid = f"cap{n}"
                open(f"{pasta}/compositions/{pid}.html", "w").write(capitulo_html(pid, n, tit, W, H))
                hosts.append(f'<div id="{pid}" data-composition-id="{pid}" data-composition-src="compositions/{pid}.html" data-start="{t:.2f}" data-duration="{CARD}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
                t = round(t + CARD, 2)
        pid = f"c{i}"
        h, tipo, cam = montar_cena(pid, c.get("cena"), c.get("narration", ""), vd, W, H, cam, assets, legenda)
        if i > 0 and i not in capitulos and not (tipo in ("mapa", "mundo") and tipos[-1] in ("mapa", "mundo")):
            cortes.append(t)  # entre dois mapas a camera ja voa de um para o outro: sem painel
        tipos.append(tipo)
        d = round(vd + 0.45, 2)
        open(f"{pasta}/compositions/{pid}.html", "w").write(h)
        hosts.append(f'<div id="{pid}" data-composition-id="{pid}" data-composition-src="compositions/{pid}.html" data-start="{t:.2f}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
        if audio_pat:
            audios.append(f'<audio id="voz{i}" src="{audio_pat.format(i=i)}" data-start="{t:.2f}" data-duration="{vd:.2f}" data-track-index="3"></audio>')
        t = round(t + d, 2)
    os.makedirs(f"{pasta}/assets/bandeiras", exist_ok=True)
    for a in assets:
        shutil.copy(f"{AQUI}/geo/bandeiras/{a}.svg", f"{pasta}/assets/bandeiras/{a}.svg")
    if cortes:
        open(f"{pasta}/compositions/trans.html", "w").write(transicoes_tec(cortes, W, H) if TEC else transicoes_html(cortes, t, W, H))
        hosts.append(f'<div id="trans" data-composition-id="trans" data-composition-src="compositions/trans.html" data-start="0" data-duration="{t}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:5"></div>')
    open(f"{pasta}/index.html", "w").write(raiz_html(t, hosts, audios, W, H))
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}},
              open(f"{pasta}/hyperframes.json", "w"))
    return t, marcas, tipos


def capa_bvamr(texto, icone, W=1920, H=1080):
    """capa do Bem-vindo ao Mundo Real: folha de caderno, texto preto e vermelho, icone grande numa bolha amarela."""
    pal = str(texto or "").upper().split()
    meio = max(1, (len(pal) + 1) // 2)
    l1, l2 = " ".join(pal[:meio]), " ".join(pal[meio:])
    s1 = fit(l1, 1000, 190, k=0.68, minimo=90)
    s2 = fit(l2, 1000, 190, k=0.68, minimo=90) if l2 else 0
    x, y, r = 1500, 560, 300
    ic = icone_svg(icone or "pergunta", x, y, r * 1.15, TINTA, 2.1)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {OC}; }}</style></head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="{W}" data-height="{H}" data-no-timeline style="position:absolute;inset:0;background:{OC}">
    <div style="position:absolute;inset:0;{fundo_css(1)}"></div>
    <svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}">
      <circle cx="{x + 16}" cy="{y + 20}" r="{r}" fill="{TINTA}" opacity="0.18"/>
      <circle cx="{x}" cy="{y}" r="{r}" fill="{CORES["rosa"]}" stroke="{TINTA}" stroke-width="16"/>{ic}</svg>
    <div style="position:absolute;left:200px;top:300px;font-family:'{FT}';font-weight:900;font-size:{s1}px;line-height:1;color:{TINTA};white-space:nowrap" data-layout-allow-overflow>{esc(l1)}</div>
    <div style="position:absolute;left:200px;top:{300 + int(s1 * 1.02)}px;font-family:'{FT}';font-weight:900;font-size:{s2}px;line-height:1;color:{CORES["vinho"]};white-space:nowrap" data-layout-allow-overflow>{esc(l2)}</div>
    <div style="position:absolute;left:204px;top:150px;display:flex;align-items:center;gap:18px">
      <div style="width:16px;height:64px;background:{CORES["vinho"]}"></div>
      <div style="font-family:'{FT}';font-weight:900;font-size:44px;letter-spacing:0.14em;color:{TINTA}">{NOME_MARCA}</div>
    </div>
  </div>
</body></html>
"""


def capa_html(texto, paises_capa, W=1920, H=1080, icone=None):
    """capa 1920x1080 (reduzida para 1280x720): texto grande a esquerda, silhueta do pais a direita, marca do canal."""
    if MARCA == "bvamr":
        return capa_bvamr(texto, icone, W, H)
    pal = str(texto or "").upper().split()
    meio = max(1, (len(pal) + 1) // 2)
    l1, l2 = " ".join(pal[:meio]), " ".join(pal[meio:])
    s1 = fit(l1, 900, 200, k=0.66, minimo=90)
    s2 = fit(l2, 900, 200, k=0.66, minimo=90) if l2 else 0
    svgs = []
    codes = [c for c in (iso(x) for x in (paises_capa or [])) if c][:2]
    box = (1110, 120, 740, 840)
    if codes:
        # todos na mesma projecao (centrada no pais principal) e mesma escala: o vizinho aparece no lugar real
        p0 = geo(codes[0])
        f = laea(p0["lx"], p0["ly"])
        proj = {c: [[f(lon, lat) for lon, lat in r] for r in geo(c)["r"]] for c in codes}
        r0 = proj[codes[0]]
        ar = [area(r) for r in r0]
        r0 = [r for r, a in zip(r0, ar) if a >= 0.003 * max(ar)]
        b = bbox([pt for r in r0 for pt in r])
        sx = min(box[2] / (b[2] - b[0]), box[3] / (b[3] - b[1]))
        ox = box[0] + (box[2] - (b[2] - b[0]) * sx) / 2
        oy = box[1] + (box[3] - (b[3] - b[1]) * sx) / 2
        for k, c in reversed(list(enumerate(codes))):
            rr = [[((x - b[0]) * sx + ox, (y - b[1]) * sx + oy) for x, y in r] for r in (r0 if k == 0 else proj[c])]
            fill = CORES["vinho"] if k == 0 else VIZINHO
            svgs.append(f'<path d="{d_path(rr, mind=1.0)}" fill="{fill}" stroke="#ffffff" stroke-width="{8 if k == 0 else 5}" stroke-linejoin="round"/>')
    if not codes and MARCA == "dustlight":
        svgs.append('<defs><radialGradient id="ct" cx="35%" cy="32%" r="75%"><stop offset="0" stop-color="#6fa6d6"/><stop offset="1" stop-color="#1f4c7a"/></radialGradient>'
                    '<radialGradient id="cl" cx="35%" cy="32%" r="75%"><stop offset="0" stop-color="#e6e1d6"/><stop offset="1" stop-color="#7d776c"/></radialGradient></defs>'
                    '<circle cx="1420" cy="640" r="330" fill="#6fa6d6" opacity="0.10"/><circle cx="1420" cy="640" r="270" fill="url(#ct)"/>'
                    f'<path d="M1650 470 Q1760 170 1800 300" fill="none" stroke="{CORES["amarelo"]}" stroke-width="10" stroke-linecap="round"/>'
                    '<circle cx="1790" cy="250" r="78" fill="url(#cl)"/>'
                    f'<circle cx="1745" cy="330" r="16" fill="#fff6e4" stroke="{CORES["amarelo"]}" stroke-width="6"/>')
    t2 = (f'<div style="position:absolute;left:90px;top:{300 + int(s1 * 1.0)}px;font-family:\'{FT}\';font-weight:900;font-size:{s2}px;'
          f'line-height:1;color:{CORES["amarelo"]};white-space:nowrap" data-layout-allow-overflow>{esc(l2)}</div>') if l2 else ""
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {OC}; }}</style></head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="{W}" data-height="{H}" data-no-timeline style="position:absolute;inset:0;background:{OC}">
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 74% 50%, {BRILHO} 0%, {OC} 62%)"></div>
    <div style="position:absolute;inset:0;background-image:linear-gradient({OC2} 2px, transparent 2px),linear-gradient(90deg, {OC2} 2px, transparent 2px);background-size:120px 120px;opacity:0.6"></div>
    <svg style="position:absolute;left:0;top:0;width:{W}px;height:{H}px" viewBox="0 0 {W} {H}">{"".join(svgs)}</svg>
    <div style="position:absolute;left:90px;top:300px;font-family:'{FT}';font-weight:900;font-size:{s1}px;line-height:1;color:#ffffff;white-space:nowrap" data-layout-allow-overflow>{esc(l1)}</div>
    {t2}
    <div style="position:absolute;left:94px;top:150px;display:flex;align-items:center;gap:18px">
      <div style="width:16px;height:64px;background:{CORES["vinho"]}"></div>
      <div style="font-family:Montserrat;font-weight:800;font-size:46px;letter-spacing:0.28em;color:#ffffff">{NOME_MARCA}</div>
    </div>
  </div>
</body></html>
"""
