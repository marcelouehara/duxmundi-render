# duxmundi-render

Render do canal **Dux Mundi** (geografia contada como história): Shorts diários e vídeos longos 2x por semana,
100% animados em HyperFrames com mapas. Disparado pelo n8n via `repository_dispatch` (`short` / `longo`).

- `geo_hf.py`: cenas (mapa, mundo, silhueta, comparar, bandeiras, numero, linha_do_tempo, titulo, citacao), capa e capítulos.
- `short.py` / `longo.py`: voz (Fish), render, música, upload no YouTube. O longo também gera a faixa em inglês.
- `geo/paises.json`: Natural Earth 1:50m (domínio público). `geo/bandeiras/`: flag-icons (MIT, Panayiotis Lipiridis).
- `audio/`: músicas CC0 (ver `audio/CREDITOS.md`).
