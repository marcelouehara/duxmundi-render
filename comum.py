"""Pecas comuns do Dux Mundi (longo.py e short.py): voz Fish, duracao, mixagem com musica, YouTube.
Voz PT: "Narrador de Historias e Ciencias" (escolhida pelo Marcelo em 15/12/2026), so no modelo gratis s2.1-pro-free.
Nunca cai para o s1 pago sem o Marcelo.
"""
import json
import os
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
HF = ["npx", "-y", "hyperframes@0.10.41"]
MARCA = os.environ.get("MARCA", "duxmundi")
# voz PT: narrador do Dux Mundi; no BVAMR e a voz do Marcelo (secret FISH_VOICE do bvamr-render, a mesma dos Shorts)
VOZ_PT = ((os.environ.get("FISH_VOICE") if MARCA == "bvamr" else None)
          or ("652044da707645c29bc048a60776b0fd" if MARCA == "futebol" else None)  # Futebol Raiz: "Locutor Classico"
          or "0ba1afd27db44eb2b4cb27fd331b93aa")
IDIOMA = "en" if MARCA == "dustlight" else "pt-BR"
VOZ_EN = os.environ.get("VOZ_EN", "")  # voz inglesa da faixa dublada (definida no longo.yml)
for k, v in {"HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "HYPERFRAMES_NO_UPDATE_CHECK": "1"}.items():
    os.environ.setdefault(k, v)


def run(*a, quiet=True):
    subprocess.run(a, check=True, **({"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL} if quiet else {}))


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                check=True, capture_output=True, text=True).stdout)


def fish(texto, dest, voz=VOZ_PT):
    body = json.dumps({"text": texto, "reference_id": voz, "format": "mp3"}).encode()
    for t in range(5):
        try:
            req = urllib.request.Request("https://api.fish.audio/v1/tts", body, {
                "Authorization": "Bearer " + os.environ["FISH_API_KEY"], "Content-Type": "application/json",
                "model": "s2.1-pro-free"})
            with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
                f.write(r.read())
            if dur(dest) > 0.5:
                return
        except Exception as e:  # noqa: BLE001
            print(f"fish falhou (tentativa {t + 1}): {e}", flush=True)
        time.sleep(5 + 10 * t)
    raise SystemExit("Fish (s2.1-pro-free) falhou; nao troco para o s1 pago sem o Marcelo")


def mixar(video, saida, total, musica=f"{AQUI}/audio/fundo.mp3", vol=0.10):
    """voz do video + musica de fundo baixinha em loop (CC0, audio/CREDITOS.md)."""
    if not os.path.exists(musica):
        run("ffmpeg", "-y", "-i", video, "-c", "copy", "-movflags", "+faststart", saida)
        return
    fil = (f"[1:a]atrim=0:{total + 1},afade=t=in:d=2,afade=t=out:st={max(total - 3, 0):.2f}:d=3,volume={vol}[bed];"
           f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    run("ffmpeg", "-y", "-i", video, "-stream_loop", "-1", "-i", musica, "-filter_complex", fil, "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida)


def token():
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d, timeout=60))["access_token"]


def upload(mp4, titulo, descricao, tags, publicar_em=None, thumb=None, en=None, nao_listado=False):
    """sobe no YouTube (agendado se publicar_em; nao_listado = previa so com o link). en = traducoes do titulo/descricao."""
    tk = token()
    status = {"privacyStatus": "private", "publishAt": publicar_em} if publicar_em else {"privacyStatus": "public"}
    if nao_listado:
        status = {"privacyStatus": "unlisted"}
    status.update({"selfDeclaredMadeForKids": False, "containsSyntheticMedia": False})
    meta = {"snippet": {"title": titulo[:100], "description": descricao[:4900], "tags": tags, "categoryId": "27",
                        "defaultLanguage": IDIOMA, "defaultAudioLanguage": IDIOMA}, "status": status}
    partes = "snippet,status"
    # en: {"title", "description"} (formato antigo) ou {"en": {...}, "es": {...}}
    trad = {"en": en} if en and en.get("title") else {k: v for k, v in (en or {}).items() if isinstance(v, dict) and v.get("title")}
    if trad:
        meta["localizations"] = {k: {"title": v["title"][:100], "description": (v.get("description") or "")[:4900]} for k, v in trad.items()}
        partes += ",localizations"
    size = os.path.getsize(mp4)
    req = urllib.request.Request(
        f"https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part={partes}",
        data=json.dumps(meta).encode(), method="POST",
        headers={"Authorization": "Bearer " + tk, "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    loc = urllib.request.urlopen(req, timeout=60).headers["Location"]
    with open(mp4, "rb") as f:
        put = urllib.request.Request(loc, data=f.read(), method="PUT", headers={"Content-Type": "video/mp4", "Content-Length": str(size)})
        v = json.load(urllib.request.urlopen(put, timeout=1800))
    res = {"video_id": v["id"], "url": "https://youtu.be/" + v["id"], "publicar_em": publicar_em}
    if thumb:
        try:
            data = open(thumb, "rb").read()
            req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + v["id"], data=data,
                                         method="POST", headers={"Authorization": "Bearer " + tk, "Content-Type": "image/jpeg",
                                                                 "Content-Length": str(len(data))})
            urllib.request.urlopen(req, timeout=120).read()
            res["capa"] = "ok"
        except urllib.error.HTTPError as e:
            res["capa"] = f"erro HTTP {e.code}: {e.read().decode()[:200]}"
    return res
