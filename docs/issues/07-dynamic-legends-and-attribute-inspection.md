# Issue 07: Legendas Dinâmicas e Inspetor de Atributos de Feições

**Status:** `ready-for-agent`  
**Tipo:** AFK  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Implementar o módulo `js/legend.js` e o inspetor interativo de cliques `js/inspect.js`. A legenda dinâmica deve renderizar barras de gradiente contínuo com valores numéricos para rasters (NDVI, MSAVI e Métrica Espacial $ME_p$) e paletas discretas com swatches para camadas categóricas (classes de aptidão e espécies nativas). O inspetor de atributos deve capturar cliques em feições vetoriais no mapa (calçadas, postes, covas de plantio candidatas) e abrir popup com os atributos reais calculados (largura métrica, distância a postes/redes, pontuação $ME_p$ e espécies botânicas recomendadas).

## Acceptance criteria

- [ ] Módulo `legend.js` gera gradientes contínuos em CSS para rasters e listas de símbolos discretos com rótulos para vetores.
- [ ] Legenda da Métrica Espacial ($ME_p$) exibe as faixas: Inapto (0), Baixa Aptidão (1–39), Moderada Aptidão (40–69) e Alta Aptidão (70–100).
- [ ] Clique em calçada exibe popup com largura média calculada (m) e status de acessibilidade ($\ge 1{,}5$m).
- [ ] Clique em ponto de plantio exibe $ME_p$ e lista de espécies nativas recomendadas com dados botânicos (porte, copa, sistema radicular).
- [ ] Testes unitários para renderização de legendas e formatação de atributos.

## Blocked by

- [.scratch/arbo-view/issues/05-raster-tiles-and-spectral-indices.md](05-raster-tiles-and-spectral-indices.md)
- [.scratch/arbo-view/issues/06-information-panel-and-methodology.md](06-information-panel-and-methodology.md)
