# Issue 05: Renderização de Rasters Contínuos e Índices Espectrais (MSAVI/NDVI)

**Status:** `ready-for-agent`  
**Tipo:** AFK  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Implementar no módulo `js/layers.js` o carregamento e renderização de camadas raster pré-processadas (composição RGB CBERS-4A de fundo, superfícies contínuas de MSAVI/NDVI, máscaras binárias de exclusão de dossel e mapas de prioridade térmica/aptidão). Utilizar tiles piramidais (`L.tileLayer`) ou overlays de imagens georreferenciadas (`L.imageOverlay`) com transparência configurável e controle estrito de limites geográficos (`bounds`), garantindo alinhamento cartográfico milimétrico com as camadas vetoriais.

## Acceptance criteria

- [ ] Suporte à renderização de rasters por `L.tileLayer` (`{z}/{x}/{y}.png`) e `L.imageOverlay` com bounds lat/lon precisos.
- [ ] Ordem de sobreposição fixa: imagem de satélite na base, rasters espectrais semitransparentes intermediários e vetores no topo.
- [ ] Controle deslizante de opacidade ajusta dinamicamente a transparência do raster sobre a imagem de satélite.
- [ ] Tratamento de ausência de tiles com placeholder transparente ou aviso gracioso sem quebrar o loop do Leaflet.
- [ ] Teste unitário e de integração verificando alinhamento e atualização de opacidade do raster.

## Blocked by

- [.scratch/arbo-view/issues/04-vector-geojson-rendering-symbology.md](04-vector-geojson-rendering-symbology.md)
