"""Capa dos videos longos com ilustracao de IA (16/12/2026).

Cada capa precisa ser diferente das outras (o YouTube penaliza capa repetida). Por isso:
  1. a ilustracao e gerada para o tema do video (kie.ai principal, WaveSpeed reserva);
  2. o texto entra por cima em HTML, no estilo do canal, numa variante escolhida pelo id do video
     (lado do texto, cor de destaque, inclinacao), entao dois videos seguidos nunca ficam com a mesma cara.
Se as duas APIs falharem, gerar() devolve None e o render usa a capa antiga (so HTML).

Uso:
    import capa_ia
    html = capa_ia.gerar("dustlight", job, "work/capa")   # escreve work/capa/index.html e work/capa/fundo.jpg
    if html is None: ... capa antiga ...
Ambiente: KIE_API_KEY (principal), WAVESPEED_API_KEY (reserva). Ref. do mascote do BVAMR: URL publica.
"""
import hashlib
import html as _html
import json
import os
import socket
import time
import urllib.request

_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET] or _orig(*a, **k)

MASCOTE_URL = "https://raw.githubusercontent.com/marcelouehara/bvamr-render/main/assets/mascote_ref.jpg"

# estilo da ilustracao por canal (sempre sem texto: o texto e nosso, em HTML)
ESTILO = {
    "dustlight": ("Cinematic painted illustration for a history documentary thumbnail, dramatic chiaroscuro lighting, "
                  "deep dark shadows, warm golden highlights, rich detail, high contrast, emotional moment."),
    "duxmundi": ("Bold editorial illustration for a geography video thumbnail, vivid saturated colours, strong light, "
                 "clear shapes, a sense of place and landscape, high contrast."),
    "futebolraiz": ("Vintage illustration of 1970s and 1980s football, warm faded film colours, grain, stadium atmosphere, "
                    "players seen from behind or far away, no recognisable faces, no club crests, no sponsor logos, plain advertising boards with no writing."),
    "tec": ("Clean modern 3D isometric tech illustration for a technology explainer thumbnail, deep navy blue background, "
            "glowing cyan and amber accents, crisp shapes, one clear object or device as the hero, soft studio light, high contrast."),
    "bvamr": ("Crude MS Paint mouse drawing, thick wobbly black outlines, flat bright colours, no shading, no 3D. "
              "Use the mascot from the reference image exactly (round WHITE bald head, keep the head white, band-aid, red necktie), "
              "big expressive reaction."),
}
SEM_TEXTO = "No text, no letters, no words, no captions, no watermark."

# variantes de layout por canal: (cor do texto 1, cor do texto 2, fundo da faixa)
PALETAS = {
    "dustlight": [("#fff6e4", "#f2b544"), ("#f2b544", "#fff6e4"), ("#fff6e4", "#e0562c")],
    "duxmundi": [("#ffffff", "#FBE369"), ("#FBE369", "#ffffff"), ("#ffffff", "#f6c9d3")],
    "futebolraiz": [("#efe6d2", "#e8b931"), ("#e8b931", "#efe6d2"), ("#efe6d2", "#ff7a45")],
    "tec": [("#ffffff", "#4cc9f0"), ("#4cc9f0", "#ffffff"), ("#ffffff", "#ffd166")],
    "bvamr": [("#1b1b1b", "#e63946"), ("#1b1b1b", "#2b6cd4"), ("#1b1b1b", "#2a9d5c")],
}
FONTE = {"dustlight": ("'Playfair Display'", 900, 0.60), "duxmundi": ("Montserrat", 900, 0.66),
         "futebolraiz": ("'League Gothic'", 400, 0.42), "bvamr": ("Nunito", 900, 0.66), "tec": ("Outfit", 800, 0.62)}
MARCA_NOME = {"dustlight": "DUSTLIGHT FILMS", "duxmundi": "DUX MUNDI", "futebolraiz": "FUTEBOL RAIZ", "bvamr": "BEM-VINDO AO MUNDO REAL", "tec": "DUX TECH"}


def _http(url, corpo=None, cab=None, metodo=None, tempo=60):
    req = urllib.request.Request(url, json.dumps(corpo).encode() if corpo is not None else None,
                                 cab or {}, method=metodo or ("POST" if corpo is not None else "GET"))
    with urllib.request.urlopen(req, timeout=tempo) as r:
        return json.load(r)


def variante(job_id):
    """numero estavel por video: mesmo id = mesma capa; ids vizinhos caem em variantes diferentes."""
    return int(hashlib.sha1(str(job_id).encode()).hexdigest(), 16)


def prompt_imagem(marca, job, lado_texto):
    tema = (job.get("thumb_imagem") or "").strip()
    if not tema:  # o roteiro antigo nao manda thumb_imagem: usa o titulo
        tema = f"The most dramatic single moment of this story: {job.get('title', '')}."
    vazio = "left" if lado_texto == "esq" else "right"
    cheio = "right" if vazio == "left" else "left"
    if marca == "bvamr":  # sem painel colorido: o bilhete de caderno ja entra por cima
        return (f"{ESTILO[marca]} {tema} Wide 16:9 composition: the mascot large on the {cheio} half, "
                f"the {vazio} third is plain light paper background with a few small doodles. {SEM_TEXTO}")
    return (f"{ESTILO[marca]} {tema} Wide 16:9 composition: main subject large on the {cheio} half, "
            f"the {vazio} third calmer and darker so a title can sit there. {SEM_TEXTO}")


def _kie(prompt, marca, destino):
    chave = os.environ.get("KIE_API_KEY")
    if not chave:
        raise RuntimeError("sem KIE_API_KEY")
    cab = {"Authorization": "Bearer " + chave, "Content-Type": "application/json"}
    if marca == "bvamr":
        corpo = {"model": "flux-3/klein-edit-image", "input": {"prompt": prompt, "image_urls": [MASCOTE_URL], "aspect_ratio": "16:9"}}
    else:
        corpo = {"model": "seedream/5-5-text-to-image", "input": {"prompt": prompt, "aspect_ratio": "16:9", "size": "2K", "output_format": "jpeg"}}
    d = _http("https://api.kie.ai/api/v1/jobs/createTask", corpo, cab)
    if d.get("code") != 200:
        raise RuntimeError(f"kie code {d.get('code')}: {d.get('msg')}")
    tid = d["data"]["taskId"]
    fim = time.time() + 360
    while time.time() < fim:
        time.sleep(5)
        r = _http(f"https://api.kie.ai/api/v1/jobs/recordInfo?taskId={tid}", cab=cab)["data"]
        if r.get("state") == "success":
            urllib.request.urlretrieve(json.loads(r["resultJson"])["resultUrls"][0], destino)
            return destino
        if r.get("state") == "fail":
            raise RuntimeError("kie falhou: " + str(r.get("failMsg"))[:200])
    raise RuntimeError("kie demorou mais de 6 min")


def _wavespeed(prompt, marca, destino):
    chave = os.environ.get("WAVESPEED_API_KEY")
    if not chave:
        raise RuntimeError("sem WAVESPEED_API_KEY")
    cab = {"Authorization": "Bearer " + chave, "Content-Type": "application/json"}
    api = "https://api.wavespeed.ai/api/v3/"
    if marca == "bvamr":
        ep, corpo = "wavespeed-ai/flux-3-klein-image-distilled/edit", {"prompt": prompt, "images": [MASCOTE_URL], "aspect_ratio": "16:9",
                                                                       "resolution": "1k", "output_format": "jpeg"}
    else:
        ep, corpo = "bytedance/seedream-v5.5", {"prompt": prompt, "size": "2048*1152", "output_format": "jpeg"}
    tid = _http(api + ep, corpo, cab)["data"]["id"]
    fim = time.time() + 360
    while time.time() < fim:
        time.sleep(5)
        d = _http(f"{api}predictions/{tid}/result", cab=cab)["data"]
        if d["status"] == "completed":
            urllib.request.urlretrieve(d["outputs"][0], destino)
            return destino
        if d["status"] == "failed":
            raise RuntimeError("WaveSpeed falhou: " + str(d.get("error"))[:200])
    raise RuntimeError("WaveSpeed demorou mais de 6 min")


def _fit(txt, largura, maximo, k, minimo):
    n = max(1, len(txt))
    return int(max(minimo, min(maximo, largura / (n * k))))


def _linhas(texto):
    pal = str(texto or "").upper().split()
    meio = max(1, (len(pal) + 1) // 2)
    return " ".join(pal[:meio]), " ".join(pal[meio:])


def html_capa(marca, texto, fundo, v, W=1920, H=1080):
    lado = "esq" if v % 2 == 0 else "dir"
    c1, c2 = PALETAS[marca][(v // 2) % len(PALETAS[marca])]
    fam, peso, k = FONTE[marca]
    l1, l2 = _linhas(texto)
    larg = 960
    teto = 230 if marca == "futebolraiz" else 190
    s1 = _fit(l1, larg, teto, k, 70)
    s2 = _fit(l2, larg, teto, k, 70) if l2 else 0
    x = 90 if lado == "esq" else W - 90 - larg
    alinha = "flex-start" if lado == "esq" else "flex-end"
    rot = [-3, -2, 2, 3][(v // 6) % 4] if marca in ("futebolraiz", "bvamr") else 0
    if marca == "bvamr":
        sombra = "none"
        bloco = ("background:#fffdf7;border:10px solid #1b1b1b;padding:40px 44px;"
                 "background-image:linear-gradient(#d6e4f0 2px, transparent 2px);background-size:100% 56px;")
        veu = ""
        x = x - 20 if lado == "esq" else x + 20
    else:
        sombra = "0 6px 0 rgba(0,0,0,0.55), 0 0 40px rgba(0,0,0,0.65)"
        bloco = ""
        deg = "90deg" if lado == "esq" else "270deg"
        veu = f'<div style="position:absolute;inset:0;background:linear-gradient({deg}, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0.45) 42%, rgba(0,0,0,0) 68%)"></div>'
    linha = lambda txt, s, cor: (  # noqa: E731
        f'<div class="tt" style="max-width:{larg - (88 if bloco else 0)}px;font-family:{fam};font-weight:{peso};font-size:{s}px;'
        f'line-height:1.02;color:{cor};white-space:nowrap;overflow:hidden;text-shadow:{sombra}">{_html.escape(txt)}</div>')
    linhas = linha(l1, s1, c1) + (linha(l2, s2, c2) if l2 else "")
    texto_html = (f'<div style="position:absolute;left:{x}px;top:0;width:{larg}px;height:{H}px;display:flex;flex-direction:column;'
                  f'justify-content:center;align-items:{alinha};padding-top:40px">'
                  f'<div style="display:flex;flex-direction:column;align-items:{alinha};{bloco}transform:rotate({rot}deg)" '
                  f'data-layout-allow-overflow>{linhas}</div></div>')
    marca_html = (f'<div style="position:absolute;{"left" if lado == "esq" else "right"}:94px;top:70px;font-family:Montserrat;'
                  f'font-weight:800;font-size:34px;letter-spacing:0.24em;color:{"#1b1b1b" if marca == "bvamr" else "#ffffff"};'
                  f'{"background:#ffb703;padding:10px 22px;border:6px solid #1b1b1b" if marca == "bvamr" else "text-shadow:0 2px 12px rgba(0,0,0,0.8)"}">'
                  f'{MARCA_NOME[marca]}</div>')
    # encolhe a linha que nao couber (medida real da fonte no navegador)
    ajuste = ("<script>document.querySelectorAll('.tt').forEach(function(e){var s=parseFloat(e.style.fontSize);"
              "while(e.scrollWidth>e.clientWidth+1&&s>50){s-=3;e.style.fontSize=s+'px';}});</script>")
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<style>* {{ margin: 0; padding: 0; box-sizing: border-box; }} html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}</style></head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="{W}" data-height="{H}" data-no-timeline style="position:absolute;inset:0;background:#000">
    <img src="{fundo}" style="position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover" />
    {veu}
    {texto_html}
    {marca_html}
  </div>
  {ajuste}
</body></html>
"""


def gerar(marca, job, pasta):
    """gera a ilustracao e escreve pasta/index.html. Devolve o caminho do html, ou None se nao deu."""
    os.makedirs(pasta, exist_ok=True)
    v = variante(job.get("id") or job.get("title"))
    lado = "esq" if v % 2 == 0 else "dir"
    prompt = prompt_imagem(marca, job, lado)
    destino = os.path.join(pasta, "fundo.jpg")
    for nome, f in (("kie", _kie), ("wavespeed", _wavespeed)):
        try:
            f(prompt, marca, destino)
            print(f"capa: ilustracao pela {nome}")
            break
        except Exception as e:  # noqa: BLE001
            print(f"capa: {nome} falhou: {str(e)[:200]}")
    else:
        return None
    caminho = os.path.join(pasta, "index.html")
    open(caminho, "w").write(html_capa(marca, job.get("thumb_text") or job.get("title", ""), "fundo.jpg", v))
    return caminho
