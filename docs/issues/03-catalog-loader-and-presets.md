# Issue 03: Carregador de Catálogo de Camadas, Bairros e Presets

**Status:** `ready-for-agent`  
**Tipo:** AFK  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Implementar o módulo `js/catalog.js` e a lógica de presets em `js/presets.js`. Criar os esquemas JSON `config/layers.json` e `config/presets.json` suportando os 4 bairros da monografia (São Mateus, Colatina, Linhares, Vitória). Desenvolver o seletor de bairro no cabeçalho superior que atualiza o centro e os limites geográficos do mapa, carrega os grupos semânticos de camadas e renderiza a árvore de acordeão no painel esquerdo.

## Acceptance criteria

- [ ] Esquema JSON formal `config/layers.json` estruturado por bairro com os 5 grupos metodológicos (Referência, Vegetação, Infraestrutura, Restrições, Resultados).
- [ ] Esquema JSON `config/presets.json` definindo os 4 cenários predefinidos (Preset A: Referência, Preset B: Vegetação, Preset C: Restrições, Preset D: Resultados).
- [ ] Módulo `catalog.js` carrega e valida o arquivo de catálogo com tratamento robusto de erros e exibição de alerta em caso de falha de I/O.
- [ ] Troca de bairro no seletor do cabeçalho re-enquadra a câmera do mapa e atualiza dinamicamente as camadas listadas.
- [ ] Botões de presets no cabeçalho aplicam em 1 clique o estado booleano de visibilidade em massa nas camadas correspondentes.
- [ ] Testes unitários para carregamento de JSON e alternância de estado de presets.

## Blocked by

- [.scratch/arbo-view/issues/02-leaflet-map-core-navigation.md](02-leaflet-map-core-navigation.md)
