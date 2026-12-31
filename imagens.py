"""Imagens das cenas "foto", "documento" e "jornal" (30/12/2026, pedido do Marcelo: menos repeticao de tela).

- foto / documento: imagem REAL de banco livre. Ordem: imagens dos artigos da Wikipedia do proprio tema (job.fontes),
  busca no Wikimedia Commons, banco da NASA. So licencas livres (dominio publico, CC0, CC BY, CC BY-SA);
  o credito (autor + licenca) aparece pequeno no rodape, como a licenca pede. Nunca a narracao cita a fonte.
- jornal: desenho simples feito no Cloudflare Workers AI (FLUX.2 Klein 4B, cota gratis), estilo cartoon/desenho
  SEM ROSTO (o Marcelo pediu: o modelo erra rosto e realismo). A manchete entra em texto de verdade no HTML.
- Sem imagem: a cena falha e o motor troca por "titulo" (o video sai do mesmo jeito).
Limites: no maximo MAX_IA desenhos por video (cota gratis do Cloudflare: 10 mil neurons/dia).
"""
import base64
import html
import json
import os
import re
import socket
import subprocess
import time
import urllib.parse
import urllib.request

_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET] or _orig(*a, **k)

UA = {"User-Agent": "DuxRender/1.0 (https://github.com/marcelouehara/duxmundi-render; educational videos)"}
TIPOS_IMG = ("foto", "documento", "jornal")
LIVRE = re.compile(r"public domain|^pd\b|cc0|cc[ -]by(?![ -]?(nc|nd))(-sa)?|cc-by(-sa)?-\d|attribution", re.I)
NAO = re.compile(r"\b(nc|nd|non-?free|fair use|copyright)", re.I)
RUIM = re.compile(r"logo|icon|flag|bandeira|coat[ _]of|brasão|escudo|crest|badge|distintivo|map|mapa|locator|location|signature|assinatura|symbol|"
                  r"diagram|chart|graph|seal|emblem|button|commons-|wiki|question_book|edit-clear|ambox|padlock", re.I)
_ultimo = [0.0]
ERA = os.environ.get("MARCA") == "futebol"  # Futebol Raiz: busca com ano = foto daquela epoca


def _get(url, tent=4):
    for k in range(tent):
        espera = 1.1 - (time.time() - _ultimo[0])
        if espera > 0:
            time.sleep(espera)
        _ultimo[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(4 * (k + 1))
                continue
            raise
        except Exception:  # noqa: BLE001
            time.sleep(2 * (k + 1))
    raise RuntimeError("falhou: " + url[:120])


def _json(url):
    return json.loads(_get(url))


def _limpa(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def _palavras(s):
    return {w for w in re.findall(r"[a-zà-ú0-9]{3,}", (s or "").lower()) if w not in
            {"the", "and", "with", "from", "for", "file", "jpg", "png", "jpeg", "photo", "image", "of", "das", "dos", "uma"}}


def _info(titulos):
    """metadados de arquivos do Commons; so os que servem (bitmap grande, licenca livre, nao e logo/mapa)."""
    out = []
    for k in range(0, len(titulos), 40):
        lote = titulos[k:k + 40]
        q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": "|".join(lote), "prop": "imageinfo",
                                    "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1600})
        for p in _json("https://commons.wikimedia.org/w/api.php?" + q).get("query", {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            md = ii.get("extmetadata") or {}
            lic = _limpa(md.get("LicenseShortName", {}).get("value"))
            if ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < 640 or ii.get("height", 0) < 400:
                continue
            if not LIVRE.search(lic) or NAO.search(lic) or RUIM.search(p["title"]):
                continue
            autor = _limpa(md.get("Artist", {}).get("value"))[:60]
            desc = _limpa(md.get("ImageDescription", {}).get("value"))[:300]
            out.append({"titulo": p["title"], "url": ii.get("thumburl") or ii["url"], "w": ii["width"], "h": ii["height"],
                        "lic": "Public domain" if re.search(r"public domain|^pd", lic, re.I) else lic, "autor": autor,
                        "texto": p["title"] + " " + desc})
    return out


class Banco:
    def __init__(s, fontes, lg):
        s.fontes, s.lg, s.usadas, s.n_ia, s._art = list(fontes or [])[:3], lg, set(), 0, None

    def artigo(s):
        if s._art is None:
            s._art = []
            for t in s.fontes:
                try:
                    wiki = "en"
                    m = re.match(r"https?://([a-z\-]+)\.(?:m\.)?wikipedia\.org/wiki/(.+)", str(t))
                    if m:  # URL de qualquer wikipedia (o Short do Futebol Raiz usa a pt)
                        wiki, t = m.group(1), urllib.parse.unquote(m.group(2)).replace("_", " ")
                    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": t, "prop": "images",
                                                "imlimit": 80, "redirects": 1})
                    pg = list(_json(f"https://{wiki}.wikipedia.org/w/api.php?" + q)["query"]["pages"].values())[0]
                    nomes = [i["title"] for i in pg.get("images", []) if i["title"].lower().endswith((".jpg", ".jpeg", ".png"))]
                    nomes = ["File:" + n.split(":", 1)[1] for n in nomes]  # "Ficheiro:"/"Arquivo:" da pt -> nome no Commons
                    s._art += [dict(x, artigo=True) for x in _info(nomes[:60])]
                except Exception as e:  # noqa: BLE001
                    print("imagens: artigo", t, "falhou:", e, flush=True)
            print(f"imagens: {len(s._art)} fotos livres nos artigos", flush=True)
        return s._art

    def commons(s, busca):
        q = urllib.parse.urlencode({"action": "query", "format": "json", "list": "search", "srsearch": busca,
                                    "srnamespace": 6, "srlimit": 15})
        for k in range(3):  # sem "query" = limite de uso do Commons: espera e tenta de novo
            j = _json("https://commons.wikimedia.org/w/api.php?" + q)
            if "query" in j:
                return _info([r["title"] for r in j["query"]["search"]])
            time.sleep(6 * (k + 1))
        return []

    def nasa(s, busca):
        q = urllib.parse.urlencode({"q": busca, "media_type": "image"})
        its = _json("https://images-api.nasa.gov/search?" + q)["collection"]["items"][:10]
        return [{"titulo": i["data"][0]["title"], "url": i["links"][0]["href"].replace("~thumb", "~medium"), "w": 1200, "h": 800,
                 "lic": "Public domain", "autor": "NASA", "texto": i["data"][0]["title"] + " " + i["data"][0].get("description", "")[:300]}
                for i in its if i.get("links")]

    def escolher(s, cands, busca, minimo):
        alvo = _palavras(busca)
        melhor, nota = None, minimo - 0.01
        ano = re.search(r"\b(18[5-9]\d|19\d\d)\b", busca or "")
        for c in cands:
            if c["url"] in s.usadas:
                continue
            if ano and ERA:  # foto de pessoa/jogo de epoca: precisa trazer um ano perto do da busca
                anos = [int(a) for a in re.findall(r"\b(18[5-9]\d|19\d\d|20[0-2]\d)\b", c["texto"])]
                if not anos or min(abs(a - int(ano.group(1))) for a in anos) > 8:
                    continue
            n = len(alvo & _palavras(c["texto"])) + (0.3 if c["w"] >= c["h"] else 0)
            if n > nota:
                melhor, nota = c, n
        return melhor

    def foto(s, busca, dest):
        """baixa a melhor foto real para a busca (ingles). Devolve o credito ou None."""
        if not busca:
            return None
        fontes = [("artigo", lambda: s.artigo(), 1), ("commons", lambda: s.commons(busca), 1)]
        if re.search(r"space|apollo|nasa|rocket|orbit|moon|mars|astronaut|shuttle|satellite|earth from", busca, re.I):
            fontes.insert(1, ("nasa", lambda: s.nasa(busca), 1))
        for nome, f, minimo in fontes:
            try:
                c = s.escolher(f(), busca, minimo)
            except Exception as e:  # noqa: BLE001
                print("imagens:", nome, "falhou:", e, flush=True)
                continue
            if not c:
                continue
            try:
                open(dest, "wb").write(_get(c["url"]))
            except Exception as e:  # noqa: BLE001
                print("imagens: download falhou", c["url"][:80], e, flush=True)
                continue
            s.usadas.add(c["url"])
            autor = c["autor"] if c["autor"] and len(c["autor"]) < 50 and not re.search(r"unknown|desconhecido|anonymous", c["autor"], re.I) else ""
            pre = "Photo" if s.lg == "en" else "Foto"
            lic = "public domain" if c["lic"] == "Public domain" else c["lic"]
            if s.lg != "en" and lic == "public domain":
                lic = "domínio público"
            print(f"imagens: {nome} -> {c['titulo'][:70]} ({c['lic']})", flush=True)
            return f"{pre}: {autor + ' · ' if autor else ''}{lic}"
        return None

    def desenho(s, prompt, dest, estilo, w=1024, h=640, max_ia=12):
        """desenho simples no Cloudflare (gratis). Sem rosto, sem texto."""
        conta, tok = os.environ.get("CLOUDFLARE_ACCOUNT_ID"), os.environ.get("CLOUDFLARE_API_TOKEN")
        if not prompt or not conta or not tok or s.n_ia >= max_ia:
            return False
        obj = len(str(prompt).split()) <= 5  # busca curta = um objeto: desenha so ele, centralizado, sem cenario
        full = ((f"A single {prompt}, centered, isolated on a plain white background, nothing else in the scene. " if obj else f"{prompt}. ")
                + f"{estilo}. Simple flat cartoon drawing, thick clean outlines, few shapes, no human faces "
                "(people only as tiny distant silhouettes or seen from behind), no faces on objects, animals or the sun, no text, no letters, no logos")
        url = f"https://api.cloudflare.com/client/v4/accounts/{conta}/ai/run/@cf/black-forest-labs/flux-2-klein-4b"
        for k in range(3):
            try:
                out = subprocess.run(["curl", "-s", "--max-time", "120", "-X", "POST", url, "-H", "Authorization: Bearer " + tok,
                                      "--form-string", "prompt=" + full, "-F", f"width={w}", "-F", f"height={h}"],
                                     capture_output=True, text=True).stdout
                j = json.loads(out)
                if j.get("success"):
                    open(dest, "wb").write(base64.b64decode(j["result"]["image"]))
                    s.n_ia += 1
                    return True
                print("imagens: cloudflare recusou:", str(j.get("errors"))[:200], flush=True)
                if "4006" in str(j.get("errors")):  # cota do dia acabou
                    return False
            except Exception as e:  # noqa: BLE001
                print("imagens: cloudflare falhou:", e, flush=True)
            time.sleep(3)
        return False


def preparar(cenas, pasta, lg, estilo, vertical=False, fontes=None, jornal_foto=False, so_ia=False, max_ia=None):
    """baixa/gera as imagens das cenas de imagem e grava em spec["_img"] / spec["_credito"]."""
    if not any(isinstance(c.get("cena"), dict) and str(c["cena"].get("tipo", "")).lower() in TIPOS_IMG for c in cenas):
        return
    if fontes is None:
        try:
            j = json.loads(os.environ.get("JOB") or "{}")
            fontes = j.get("fontes") or [x for x in [j.get("fonte"), j.get("source_url")] if x]
        except ValueError:
            fontes = []
    os.makedirs(f"{pasta}/assets/img", exist_ok=True)
    b = Banco(fontes, lg)
    max_ia = max_ia or (4 if vertical else 12)
    for i, c in enumerate(cenas):
        spec = c.get("cena")
        if not isinstance(spec, dict):
            continue
        tipo = str(spec.get("tipo", "")).lower()
        if tipo not in TIPOS_IMG:
            continue
        rel = f"assets/img/c{i}.jpg"
        dest = f"{pasta}/{rel}"
        try:
            if tipo == "jornal" and jornal_foto and (cred := b.foto(spec.get("busca"), dest)):
                spec["_img"], spec["_credito"] = rel, cred
            elif tipo == "jornal":
                if b.desenho(spec.get("desenho") or spec.get("busca"), dest, estilo, max_ia=max_ia):
                    spec["_img"] = rel
                elif not so_ia and (cred := b.foto(spec.get("busca"), dest)):
                    spec["_img"], spec["_credito"] = rel, cred
            elif so_ia:  # BVAMR ritmo (31/12/2026, pedido do Marcelo): foto real nao ficou boa, so ilustracao de IA
                if b.desenho(spec.get("desenho") or spec.get("busca"), dest, estilo, max_ia=max_ia):
                    spec["_img"], spec["_desenho"] = rel, True
            else:
                cred = b.foto(spec.get("busca"), dest)
                if cred:
                    spec["_img"], spec["_credito"] = rel, cred
                elif b.desenho(spec.get("desenho") or spec.get("busca"), dest, estilo, max_ia=max_ia):
                    spec["_img"], spec["_desenho"] = rel, True
        except Exception as e:  # noqa: BLE001
            print(f"imagens: cena {i} falhou: {e}", flush=True)
    print(f"imagens: {sum(1 for c in cenas if isinstance(c.get('cena'), dict) and c['cena'].get('_img'))} cenas com imagem,"
          f" {b.n_ia} desenhos de IA", flush=True)
