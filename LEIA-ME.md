# Digital Radar Škoda: web app

Web app do Digital Radar Škoda, preparado pela NORMAJEAN. É a versão do cliente do radar, só de leitura, com ícone próprio, em ecrã inteiro e a abrir sem rede com a última versão guardada.

## Instalar

- **iPhone e iPad:** abrir o endereço no Safari, tocar em Partilhar e escolher «Adicionar ao ecrã principal».
- **Android:** abrir o endereço no Chrome e escolher «Instalar app» no menu.
- **Mac e PC:** abrir o endereço no Chrome ou no Edge e escolher «Instalar» na barra do endereço. No Safari do Mac: Ficheiro, «Adicionar à Dock».

## Como se atualiza

A pesquisa automática do radar corre uma vez por dia, às 10h20. No fim, gera a página com `ferramentas/fazer_app.py` e guarda-a neste repositório. O GitHub Pages publica a pasta `docs` sempre que o repositório muda. Ao abrir a app com rede, aparece a versão do dia.

`docs/index.html` e `docs/sw.js` são gerados: não se editam à mão. O manifesto, os ícones e este ficheiro só mudam quando se muda a app.

## O que tem

| Ficheiro | Para quê |
|---|---|
| `docs/` | o que o GitHub Pages publica |
| `docs/index.html` | a página do radar (gerada) |
| `docs/sw.js` | guarda a última versão para abrir sem rede (gerado) |
| `docs/manifest.webmanifest` | nome, cores e ícones da app |
| `docs/icones/` | ícones da app |
| `ferramentas/fazer_app.py` | gera `docs/index.html` e `docs/sw.js` a partir da versão do cliente |
