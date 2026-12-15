"""Video longo do Dux Mundi (16:9, ~9 min), 2x por semana, disparado pelo n8n. 100% animado em HyperFrames (mapas).
Tambem gera a faixa de audio em INGLES (mesmo tempo do video, cena a cena) para o Marcelo subir no YouTube Studio
(a API nao aceita faixa extra). Titulo e descricao em ingles vao como traducao pela API.

JOB (env, JSON = client_payload.job): {"id", "title", "youtube_description", "thumb_text", "thumb_paises": [ISO3],
  "hashtags": [], "chapters": [{"title", "first_scene"}], "scenes": [{"narration", "narration_en"?, "cena": {"tipo", ...}}],
  "en": {"title", "description"}?, "fontes": [titulos], "fontes_url": [urls], "pergunta", "publicar_em"?, "teste"?}
Saida: out/longo.json, out/thumb.jpg, out/longo.mp4, out/faixa_en.mp3.
"""
import json
import os
import shutil
from concurrent.futures import ThreadPoolExecutor

import comum as cm
import geo_hf as g

MAX_CENAS = 56
AVISO_DESC = "Animações e mapas ilustrativos. Narração baseada em fatos documentados."
VOZ_EN = os.environ.get("VOZ_EN") or "bf322df2096a46f18c579d0baa36f41d"

job = json.loads(os.environ["JOB"])
teste = bool(job.get("teste"))
for p in ("work", "out"):
    os.makedirs(p, exist_ok=True)
PROJ = os.path.abspath("work/proj")
shutil.rmtree(PROJ, ignore_errors=True)
os.makedirs(f"{PROJ}/assets/audio", exist_ok=True)
os.makedirs("work/en", exist_ok=True)
res = {"id": job["id"], "title": job["title"], "teste": teste}

cenas = job["scenes"][:MAX_CENAS]
capitulos = {max(0, int(c["first_scene"]) - 1): (k + 1, c["title"]) for k, c in enumerate(job.get("chapters") or [])}
capitulos = {k: v for k, v in capitulos.items() if k < len(cenas)}

# ---------- vozes (PT no video; EN para a faixa dublada) ----------
with ThreadPoolExecutor(3) as ex:
    list(ex.map(lambda ic: cm.fish(ic[1]["narration"], f"{PROJ}/assets/audio/f{ic[0]:02d}.mp3"), enumerate(cenas)))
duracoes = [round(cm.dur(f"{PROJ}/assets/audio/f{i:02d}.mp3"), 2) for i in range(len(cenas))]
print("voz pt ok", round(sum(duracoes)), "s", flush=True)
tem_en = all(str(c.get("narration_en") or "").strip() for c in cenas)
if tem_en:
    try:
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(lambda ic: cm.fish(ic[1]["narration_en"], f"work/en/e{ic[0]:02d}.mp3", VOZ_EN), enumerate(cenas)))
    except SystemExit as e:  # faixa em ingles e extra: sem ela o video sai do mesmo jeito
        print("voz en falhou:", e, flush=True)
        tem_en = False

# ---------- cenas ----------
total, marcas, tipos = g.montar_projeto(PROJ, cenas, duracoes, capitulos)
res["tipos"] = {t: tipos.count(t) for t in sorted(set(tipos))}
print("projeto ok", total, "s", res["tipos"], flush=True)
cm.run(*cm.HF, "render", PROJ, "-o", os.path.abspath("work/anim.mp4"), "--crf", "20", "--quiet", quiet=False)
cm.mixar("work/anim.mp4", "out/longo.mp4", total)
res["duracao"] = round(cm.dur("out/longo.mp4"))
res["capitulos"] = marcas

# ---------- faixa em ingles: cada fala no inicio da cena correspondente, acelerada se nao couber ----------
if tem_en:
    inicios = []
    t = 0.0
    for i, vd in enumerate(duracoes):
        if i in capitulos and i > 0:
            t += g.CARD
        inicios.append(t)
        t += vd + 0.45
    ins, fil, mix = [], [], ""
    for i, (t0, vd) in enumerate(zip(inicios, duracoes)):
        f = f"work/en/e{i:02d}.mp3"
        de = cm.dur(f)
        cabe = vd + 0.35
        fator = min(max(de / cabe, 1.0), 1.5)
        ins += ["-i", f]
        ms = int(t0 * 1000)
        fil.append(f"[{i}:a]atempo={fator:.3f},atrim=0:{cabe + 0.1:.2f},adelay={ms}|{ms}[e{i}]")
        mix += f"[e{i}]"
    fil.append(f"{mix}amix=inputs={len(inicios)}:duration=longest:normalize=0,apad,atrim=0:{total:.2f}[voz]")
    cm.run("ffmpeg", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "[voz]", "-ar", "44100", "work/en_voz.wav")
    fundo = f"{cm.AQUI}/audio/fundo.mp3"
    fil2 = (f"[1:a]atrim=0:{total + 1},afade=t=in:d=2,afade=t=out:st={max(total - 3, 0):.2f}:d=3,volume=0.10[bed];"
            f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    cm.run("ffmpeg", "-y", "-i", "work/en_voz.wav", "-stream_loop", "-1", "-i", fundo, "-filter_complex", fil2,
           "-map", "[a]", "-c:a", "libmp3lame", "-b:a", "192k", "out/faixa_en.mp3")
    res["faixa_en"] = True

# ---------- capa ----------
CAPA = os.path.abspath("work/capa")
os.makedirs(CAPA, exist_ok=True)
open(f"{CAPA}/index.html", "w").write(g.capa_html(job.get("thumb_text") or job["title"], job.get("thumb_paises") or []))
shutil.copy(f"{PROJ}/hyperframes.json", f"{CAPA}/hyperframes.json")
cm.run(*cm.HF, "snapshot", CAPA, "--at", "0.5", "--no-end", "-o", os.path.abspath("work/capa_snap"), quiet=False)
png = next(os.path.join(dp, f) for dp, _, fs in os.walk("work/capa_snap") for f in fs if f.endswith(".png"))
cm.run("ffmpeg", "-y", "-i", png, "-vf", "scale=1280:720", "-q:v", "2", "out/thumb.jpg")

tags = [h.replace("#", "").strip() for h in job.get("hashtags") or [] if h.strip()]
fontes = " | ".join(f"{t} {u}" for t, u in zip(job.get("fontes") or [], job.get("fontes_url") or []))
descricao = (job["youtube_description"] + "\n\n" + "\n".join(marcas) + "\n\n" + AVISO_DESC
             + ("\n\nFontes: Wikipedia (" + fontes + ")" if fontes else "") + "\n\n" + " ".join("#" + x.replace(" ", "") for x in tags[:5]))
res["descricao"] = descricao
en = job.get("en") or {}
if en.get("title"):
    en = {"title": en["title"], "description": (en.get("description") or "") + "\n\n" + "\n".join(marcas)}

if teste:
    res["url"] = "(teste: nao subiu no YouTube; mp4 nos artefatos do Actions)"
elif os.environ.get("SEM_UPLOAD"):
    res["url"] = "(local: sem upload)"
else:
    res.update(cm.upload("out/longo.mp4", job["title"], descricao, tags, job.get("publicar_em"), "out/thumb.jpg", en))
with open("out/longo.json", "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
