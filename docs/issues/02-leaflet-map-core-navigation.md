# Issue 02: Inicialização do Leaflet e Controles de Navegação Cartográfica

**Status:** `completed`  
**Tipo:** AFK  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Implementar o módulo cartográfico central `js/map.js` e inicializá-lo a partir de `js/app.js`. Configurar a instância do Leaflet no container `#map`, definir pane layers cartográficos para controle de z-index, adicionar controles nativos de zoom e escala gráfica métrica na barra inferior, habilitar arrasto e scroll suaves, implementar rastreamento contínuo de coordenadas do cursor (graus decimais formatados) e botão de "Reset View" (re-enquadramento à extensão geográfica da área de estudo ativa).

## Acceptance criteria

- [x] Instância do Leaflet inicializada sem dependência de chaves de API externas proprietárias (`public/js/map.js`).
- [x] Panes cartográficos configurados com z-index crescente: base raster (200), rasters espectrais (400), polígonos/linhas (450-500) e marcadores pontuais (600).
- [x] Barra inferior exibe escala gráfica em metros e coordenadas em tempo real do ponteiro do mouse (`Lat: -20.xxxx°, Lon: -40.xxxx°`) via `public/js/controls.js`.
- [x] Botão "Restaurar Visualização" centraliza e reajusta o zoom aos bounds da área de estudo atual.
- [x] Redimensionamento dinâmico (`map.invalidateSize()`) acionado automaticamente quando painéis laterais são abertos ou fechados.
- [x] Teste automatizado validando a inicialização do mapa e adição correta dos controles (3/3 testes verdes em `test_layers.py`).

## Blocked by

- [.scratch/arbo-view/issues/01-scaffold-and-static-server.md](01-scaffold-and-static-server.md)

