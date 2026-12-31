"""Titulo, descricao e faixas de audio em outros idiomas para os longos (31/12/2026, pedido do Marcelo).
Vale para Dux Tech, Dustlight e Futebol Raiz (o Dux Mundi ja recebe as traducoes prontas do n8n).
- Titulo e descricao traduzidos sobem pela API (localizations): automatico.
- Faixas de audio: a API do YouTube nao aceita faixa extra, entao viram mp3 (out/faixa_XX.mp3) com link no Slack
  para o Marcelo subir no Studio quando quiser. Voz Fish so no s2.1-pro-free. Se algo falhar, o video sai so no idioma original.
Traducao: gpt-6.1-sol (cota gratis), env OPENAI_API_KEY.
"""
import json
import os
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import comum as cm

NOMES = {"pt": "portugues do Brasil", "en": "ingles (americano)", "es": "espanhol (latino-americano)"}
# vozes Fish (todas no modelo gratis): EN = Adrian (Dustlight), ES = "Voz Narrador Documental", PT = narrador do Dux Mundi
VOZES = {"en": "bf322df2096a46f18c579d0baa36f41d", "es": "c87656721dda48a7906f990f036ce76f", "pt": "0ba1afd27db44eb2b4cb27fd331b93aa"}

SYS = """Voce traduz o roteiro de um video do YouTube do {de} para o {para}.
Traducao natural e fluida, como um narrador nativo falaria, mantendo o tom e os fatos. Nomes proprios ficam como sao.
Numeros e anos podem ficar em algarismo. Nunca use travessao. Nunca cite fonte, Wikipedia nem nome de narrador.
Cada fala traduzida deve ter mais ou menos o mesmo tamanho da original (vai ser dublada no mesmo tempo).
Responda JSON: {{"title": titulo traduzido (ate 95 caracteres, chamativo), "description": descricao traduzida,
"scenes": [uma string por fala, na MESMA ordem e na MESMA quantidade]}}"""


def _chamar(sistema, usuario):
    body = {"model": "gpt-6.1-sol", "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}]}
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"], "Content-Type": "application/json"})
    return json.loads(json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"])


def traduzir(titulo, descricao, falas, de, para):
    """{"title", "description", "scenes": [...]} ou None. scenes vazio se a contagem nao bater (fica so titulo/descricao)."""
    if not os.environ.get("OPENAI_API_KEY"):
        print("traducao: sem OPENAI_API_KEY", flush=True)
        return None
    usuario = json.dumps({"title": titulo, "description": descricao, "scenes": falas}, ensure_ascii=False)
    for t in range(3):
        try:
            r = _chamar(SYS.format(de=NOMES[de], para=NOMES[para]), usuario)
            if not r.get("title"):
                continue
            cenas = [re.sub(r"\s*[—–]\s*", ", ", str(x)) for x in (r.get("scenes") or [])]
            ok = len(cenas) == len(falas) and all(c.strip() for c in cenas)
            if not ok and t < 2:
                print(f"traducao {para}: {len(cenas)} falas de {len(falas)}, tentando de novo", flush=True)
                continue
            return {"title": r["title"].strip()[:100], "description": str(r.get("description") or "").strip(),
                    "scenes": cenas if ok else []}
        except Exception as e:  # noqa: BLE001
            print(f"traducao {para} falhou (tentativa {t + 1}): {e}", flush=True)
            time.sleep(5)
    return None


def inicios(proj, n):
    """inicio (s) de cada fala no video, lido do index.html do projeto (<audio id="vozN" data-start=...>)."""
    html = open(os.path.join(proj, "index.html")).read()
    m = {int(a): float(b) for a, b in re.findall(r'<audio id="voz(\d+)"[^>]*data-start="([\d.]+)"', html)}
    return [m.get(i) for i in range(n)]


def faixa(lg, falas, ini, duracoes, total, saida, voz=None, fundo=f"{cm.AQUI}/audio/fundo.mp3", vol=0.10):
    """dubla cada fala no inicio da original (acelera ate 1,5x se nao couber) e mistura com a musica. True se gerou."""
    pasta = f"work/faixa_{lg}"
    os.makedirs(pasta, exist_ok=True)
    voz = voz or VOZES[lg]
    try:
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(lambda ic: cm.fish(ic[1], f"{pasta}/e{ic[0]:02d}.mp3", voz), enumerate(falas)))
        ins, fil, mix, k = [], [], "", 0
        for i, (t0, vd) in enumerate(zip(ini, duracoes)):
            if t0 is None:
                continue
            f = f"{pasta}/e{i:02d}.mp3"
            cabe = vd + 0.35
            fator = min(max(cm.dur(f) / cabe, 1.0), 1.5)
            ins += ["-i", f]
            ms = int(t0 * 1000)
            fil.append(f"[{k}:a]atempo={fator:.3f},atrim=0:{cabe + 0.1:.2f},adelay={ms}|{ms}[e{k}]")
            mix += f"[e{k}]"
            k += 1
        fil.append(f"{mix}amix=inputs={k}:duration=longest:normalize=0,apad,atrim=0:{total:.2f}[voz]")
        cm.run("ffmpeg", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "[voz]", "-ar", "44100", f"{pasta}/voz.wav")
        if fundo and os.path.exists(fundo):
            fil2 = (f"[1:a]atrim=0:{total + 1},afade=t=in:d=2,afade=t=out:st={max(total - 3, 0):.2f}:d=3,volume={vol}[bed];"
                    f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
            cm.run("ffmpeg", "-y", "-i", f"{pasta}/voz.wav", "-stream_loop", "-1", "-i", fundo, "-filter_complex", fil2,
                   "-map", "[a]", "-c:a", "libmp3lame", "-b:a", "192k", saida)
        else:
            cm.run("ffmpeg", "-y", "-i", f"{pasta}/voz.wav", "-c:a", "libmp3lame", "-b:a", "192k", saida)
        return True
    except (Exception, SystemExit) as e:  # noqa: BLE001
        print(f"faixa {lg} falhou: {e}", flush=True)
        return False


def tudo(job, de, para, proj, duracoes, total, marcas, faixas=True, fundo=f"{cm.AQUI}/audio/fundo.mp3", vol=0.10):
    """traduz e gera as faixas. Devolve (trad para o upload {lg: {title, description}}, faixas geradas [lg])."""
    cenas = job["scenes"][:len(duracoes)]
    falas = [c["narration"] for c in cenas]
    with ThreadPoolExecutor(len(para)) as ex:
        trs = dict(zip(para, ex.map(lambda lg: traduzir(job["title"], job.get("youtube_description", ""), falas, de, lg), para)))
    trad, feitas = {}, []
    ini = inicios(proj, len(falas)) if faixas else []
    for lg, tr in trs.items():
        if not tr:
            continue
        trad[lg] = {"title": tr["title"], "description": tr["description"] + ("\n\n" + "\n".join(marcas) if marcas else "")}
        if faixas and tr["scenes"] and faixa(lg, tr["scenes"], ini, duracoes, total, f"out/faixa_{lg}.mp3", fundo=fundo, vol=vol):
            feitas.append(lg)
    print("idiomas:", sorted(trad), "faixas:", feitas, flush=True)
    return trad, feitas
