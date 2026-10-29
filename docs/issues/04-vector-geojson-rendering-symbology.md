# Issue 04: Renderização de Camadas Vetoriais GeoJSON e Controle de Simbologia

**Status:** `ready-for-agent`  
**Tipo:** AFK  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Implementar o pipeline de camadas vetoriais em `js/layers.js`. Suportar carregamento assíncrono sob demanda de arquivos GeoJSON (calçadas, eixos viários, redes elétricas aéreas, redes de água/esgoto, postes e centroides de covas candidatas de plantio). Aplicar estilos visuais cartográficos estritos e personalizados por tipo de feição (cores hexadecimais, opacidade de preenchimento, espessura de borda e marcadores pontuais circulares estilizados). Conectar cada camada a um checkbox de visibilidade e a um slider de opacidade independente no painel esquerdo.

## Acceptance criteria

- [ ] Carregamento assíncrono via `fetch()` de arquivos GeoJSON em EPSG:4326 com caching em memória no frontend.
- [ ] Renderização estilizada de:
  - Calçadas: polígonos com preenchimento cinza-azulado `#cbd5e0` e contorno suave.
  - Postes: círculos vermelhos `#e53e3e` com raio métrico proporcional.
  - Fiação aérea: linhas laranjas `#dd6b20` com distinção de espessura para baixa/média tensão.
  - Redes subterrâneas: linhas azuis `#3182ce`.
  - Covas de plantio candidatas: pontos verdes `#38a169`.
- [ ] Checkboxes no painel esquerdo adicionam e removem as camadas do mapa sem recarregar a página.
- [ ] Sliders de opacidade (0% a 100%) alteram em tempo real a transparência dos vetores no mapa.
- [ ] Testes unitários para a fábrica de camadas vetoriais e aplicação de estilos.

## Blocked by

- [.scratch/arbo-view/issues/03-catalog-loader-and-presets.md](03-catalog-loader-and-presets.md)
