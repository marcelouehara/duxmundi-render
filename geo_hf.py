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
TEXTO = TINTA if MARCA == "bvamr" else PAPEL  # texto direto sobre o fundo
# caderno (BVAMR): tudo e desenhado a caneta na hora (Vivus em modo manual, guiado pela timeline: deterministico)
CADERNO = MARCA == "bvamr" and os.environ.get("CADERNO", "1") == "1"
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
    if MARCA == "bvamr":
        return (f"background:{OC};background-image:linear-gradient(90deg, transparent {150*u:.0f}px, #f2a7a7 {150*u:.0f}px, #f2a7a7 {154*u:.0f}px, transparent {154*u:.0f}px),"
                f"linear-gradient({OC2} 2px, transparent 2px);background-size:100% 100%, 100% {64*u:.0f}px")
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
            spans = "".join(f'<span id="{e}w{j}" style="color:#ffffff">{esc(ws[i], True)} </span>' for j, i in enumerate(b))
            s.topo.append(f'<div id="{e}" style="position:absolute;left:{70*u:.0f}px;top:{250*u:.0f}px;width:{W - 140*u:.0f}px;text-align:center;'
                           f'font-family:\'{FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.1;-webkit-text-stroke:{9*u:.0f}px {OC};paint-order:stroke fill;opacity:0" data-layout-allow-overlap>{spans}</div>')
            s.js.append(f'tl.set("#{e}", {{ opacity: 1 }}, {t0});')
            s.js.append(f'tl.fromTo("#{e}", {{ scale: 0.85 }}, {{ scale: 1, duration: 0.12, ease: "back.out(2)" }}, {t0});')
            if t1 < s.d:
                s.js.append(f'tl.set("#{e}", {{ opacity: 0 }}, {t1});')
            for j, i in enumerate(b):
                s.js.append(f'tl.set("#{e}w{j}", {{ color: "{CORES["amarelo"]}" }}, {ini[i]});')
                if j + 1 < len(b):
                    s.js.append(f'tl.set("#{e}w{j}", {{ color: "#ffffff" }}, {ini[b[j + 1]]});')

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
    {"" if MARCA == "bvamr" else f'<div style="position:absolute;inset:0;box-shadow:inset 0 0 {220*s.u:.0f}px rgba(5,12,20,0.55);pointer-events:none" data-layout-ignore></div>'}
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
        rx = min(W * 0.46, len(txt) * fs * 0.34 + 90 * u)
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
        c.front.append(f'<div id="{e}" style="position:absolute;left:{120*u:.0f}px;top:{y:.0f}px;width:{W - 240*u:.0f}px;text-align:center;font-family:\'{FT}\';font-weight:900;font-size:{fs:.0f}px;line-height:1.05;color:{col}">{esc(txt)}</div>')
        c.anim(e, ti, "{ opacity: 0, y: 50 }")


def t_citacao(c, d):
    txt = d.get("texto")
    if not txt:
        raise ValueError("citacao")
    u, W, H = c.u, c.W, c.H
    w = W - 300 * u
    e = c.uid("q")
    c.front.append(f'<div id="{e}" style="position:absolute;left:{150*u:.0f}px;top:{H*0.5 - 220*u:.0f}px;width:{w:.0f}px;padding:{50*u:.0f}px {60*u:.0f}px;background:{PAPEL};border-left:{16*u:.0f}px solid {CORES["vinho"]}">'
                   f'<div style="font-family:\'Playfair Display\';font-style:italic;font-weight:700;font-size:{fit(txt, w * 2.2, 70*u, k=0.5):.0f}px;line-height:1.2;color:{TINTA}">“{esc(txt)}”</div>'
                   f'<div style="margin-top:{24*u:.0f}px;font-family:\'{FL}\';font-weight:800;font-size:{36*u:.0f}px;letter-spacing:0.1em;color:{CORES["vinho"]}">{esc(d.get("autor"), True)}</div></div>')
    c.anim(e, c.T(d.get("gatilho"), 0.3), "{ opacity: 0, x: -60 }", '{ opacity: 1, x: 0, duration: 0.5, ease: "power3.out" }')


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
             f'<g id="{e}d"><path d="{dd}" fill="none" stroke="{TINTA}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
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
                        partes.append(f'<g id="{ea}" fill="none" stroke="{TINTA}" stroke-width="{8 * u:.1f}" stroke-linecap="round" stroke-linejoin="round">'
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


TIPOS = {"mapa": t_mapa, "mundo": t_mundo, "silhueta": t_silhueta, "comparar": t_comparar, "bandeiras": t_bandeiras,
         "numero": t_numero, "linha_do_tempo": t_linha, "titulo": t_titulo, "citacao": t_citacao, "espaco": t_espaco,
         "icones": t_icones, "grafico": t_grafico, "versus": t_versus}
ALIAS = {"linha": "linha_do_tempo", "bandeira": "bandeiras", "comparacao": "comparar", "mapa_mundi": "mundo", "frase": "citacao", "space": "espaco", "orbita": "espaco", "icone": "icones", "processo": "icones", "etapas": "icones", "barras": "grafico", "vs": "versus", "comparar_coisas": "versus"}


def palavras_fortes(narr, n=5):
    ws = [w for w in re.findall(r"[\wÀ-ú]+", narr or "") if len(w) > 3]
    return " ".join(ws[:n]) or "..."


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
    faixa, corpo = CORES["amarelo"], OC2 if MARCA != "bvamr" else CORES["azul"]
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
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>{chr(10) + '    <script src="' + VIVUS + '"></script>' if CADERNO else ""}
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
        open(f"{pasta}/compositions/trans.html", "w").write(transicoes_html(cortes, t, W, H))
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
