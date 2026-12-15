"""Short diario do Dux Mundi (9:16, 40 a 55 s), disparado pelo n8n. 100% animado em HyperFrames (mapas),
com legenda palavra por palavra no topo (pedido do Marcelo em 15/12/2026). Sobe direto pela API do YouTube, agendado.

JOB (env, JSON = client_payload.job): {"id", "title", "youtube_description", "hashtags": [], "scenes": [{"narration", "cena"}],
  "fontes": [titulos], "fontes_url": [urls], "pergunta", "publicar_em"?, "teste"?}
Saida: out/short.json, out/short.mp4.
"""
import json
import os
import shutil
from concurrent.futures import ThreadPoolExecutor

import comum as cm
import geo_hf as g

job = json.loads(os.environ["JOB"])
teste = bool(job.get("teste"))
for p in ("work", "out"):
    os.makedirs(p, exist_ok=True)
PROJ = os.path.abspath("work/short")
shutil.rmtree(PROJ, ignore_errors=True)
os.makedirs(f"{PROJ}/assets/audio", exist_ok=True)
res = {"id": job["id"], "title": job["title"], "teste": teste}

cenas = job["scenes"][:12]
with ThreadPoolExecutor(3) as ex:
    list(ex.map(lambda ic: cm.fish(ic[1]["narration"], f"{PROJ}/assets/audio/f{ic[0]:02d}.mp3"), enumerate(cenas)))
duracoes = [round(cm.dur(f"{PROJ}/assets/audio/f{i:02d}.mp3"), 2) for i in range(len(cenas))]
total, _, tipos = g.montar_projeto(PROJ, cenas, duracoes, None, 1080, 1920, legenda=True)
res["tipos"] = {t: tipos.count(t) for t in sorted(set(tipos))}
print("projeto ok", total, "s", res["tipos"], flush=True)
cm.run(*cm.HF, "render", PROJ, "-o", os.path.abspath("work/anim.mp4"), "--crf", "20", "--quiet", quiet=False)
cm.mixar("work/anim.mp4", "out/short.mp4", total, f"{cm.AQUI}/audio/short.mp3", vol=0.12)
res["duracao"] = round(cm.dur("out/short.mp4"))

tags = [h.replace("#", "").strip() for h in job.get("hashtags") or [] if h.strip()]
fontes = " | ".join(f"{t} {u}" for t, u in zip(job.get("fontes") or [], job.get("fontes_url") or []))
descricao = (job["youtube_description"] + ("\n\nFontes: Wikipedia (" + fontes + ")" if fontes else "")
             + "\n\n" + " ".join("#" + x.replace(" ", "") for x in tags[:3] + ["shorts"]))
res["descricao"] = descricao
if teste:
    res["url"] = "(teste: nao subiu no YouTube; mp4 nos artefatos do Actions)"
elif os.environ.get("SEM_UPLOAD"):
    res["url"] = "(local: sem upload)"
else:
    res.update(cm.upload("out/short.mp4", job["title"], descricao, tags, job.get("publicar_em")))
with open("out/short.json", "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
