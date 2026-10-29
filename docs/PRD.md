# Product Requirements Document (PRD) — Visualizador Geográfico da Monografia (arbo-view)

**Feature Slug:** `arbo-view`  
**Status:** `ready-for-agent`  
**Base de Especificação:** `def-arbo-view.md`

---

## Problem Statement

Durante a apresentação e defesa acadêmica de monografia/TCC sobre análise espacial da arborização urbana no Espírito Santo, pesquisadores e avaliadores enfrentam uma barreira crítica de comunicação: depender exclusivamente de mapas estáticos impressos ou inseridos no corpo do texto em PDF limita a compreensão dinâmica da metodologia. O projeto de pesquisa desenvolveu um encadeamento complexo de etapas geoespaciais — englobando pré-processamento de imagens CBERS-4A (2m), cálculo de índices espectrais (MSAVI/NDVI), detecção de pixels vagos, análise de largura de calçadas por Medial Axis, buffers tridimensionais de exclusão física contra infraestrutura cinza (fiação aérea, postes, tubulações de água/esgoto) e seleção automatizada de espécies nativas recomendadas a partir de 5 volumes da literatura silvicultural.

Sem uma ferramenta interativa dedicada, é impossível para a banca examinadora navegar em nível de microescala pelas calçadas, isolar camadas intermediárias, inspecionar atributos calculados de feições individuais ou contrastar visualmente os dados de entrada com os resultados finais. Por outro lado, utilizar softwares SIG completos de desktop (como o QGIS) durante uma defesa é inviável e propenso a falhas: a interface do QGIS é sobrecarregada de ferramentas desnecessárias, pesada para projetores, requer gerenciamento manual de dezenas de layers descontextualizados e não apresenta explicações metodológicas voltadas à oratória da banca.

## Solution

Construir o **arbo-view**: uma aplicação web estática, leve, executável localmente em qualquer navegador moderno via servidor HTTP básico (sem dependência de backend de negócio ou banco de dados), baseada em HTML5, CSS3, JavaScript nativo (ES Modules) e Leaflet.

A aplicação organiza os dados geoespaciais dos quatro bairros metropolitanos estudados no Espírito Santo (Litorâneo em São Mateus, São Silvano em Colatina, Shell em Linhares e Ilha do Frade em Vitória) em cinco grupos semânticos correspondentes ao funil metodológico da pesquisa:

1. **Imagens de Referência** (Composições CBERS-4A RGB e limites territoriais).
2. **Diagnóstico da Vegetação** (Índices espectrais MSAVI/NDVI e máscaras de dossel existente).
3. **Infraestrutura Urbana** (Calçadas vetorizadas, eixos viários, edificações, postes e redes).
4. **Restrições e Condições de Plantio** (Buffers de exclusão rígida 2D/3D, restrição de largura mínima de calçada < 1,5m e centroides de pixels vagos candidatos).
5. **Resultados e Aptidão** (Métrica Espacial de Aptidão $ME_p \in [0, 100]$, agrupamentos viáveis e espécies arbóreas nativas ranqueadas).

O visualizador disponibiliza:

- Um **Painel Informativo Metodológico** dedicado, que contextualiza cientificamente a camada ativa (objetivo, arquivo de origem, parâmetros matemáticos, limitações e interpretação cartográfica).
- Uma **Legenda Dinâmica**, que se adapta à camada selecionada com gradientes contínuos para rasters e categorias discretas para espécies botânicas e infraestrutura.
- Um **Inspetor de Atributos Interativo**, permitindo clicar em qualquer feição vetorial (calçada, poste, cova de plantio) para examinar métricas reais calculadas pelo pipeline analítico (`arbo-process`).
- **Presets de Visualização Metodológica**, para alternância imediata em 1 clique entre os principais cenários da monografia.
- Um **Modo de Apresentação Acadêmica**, que recolhe os painéis de configuração para maximizar a área cartográfica em projetores ou telas cheias durante a arguição da banca.

---

## User Stories

1. As a presenter defending my monograph, I want to open the web visualizer in a local browser using a simple static server command, so that I can demonstrate the research findings without requiring an internet connection or external cloud services.
2. As a presenter, I want to select between the 4 study neighborhoods (Litorâneo, São Silvano, Shell, Ilha do Frade) in the header selector, so that the map immediately frames and loads the datasets corresponding to that municipality.
3. As an academic evaluator, I want to pan and smoothly zoom down to sub-metric sidewalk scale, so that I can verify the alignment between satellite imagery, sidewalk polygons, and obstacle points.
4. As an academic evaluator, I want to see a real-time graphic scale bar and coordinate readout in degrees/meters on the bottom bar, so that I have immediate spatial reference during the demonstration.
5. As an evaluator, I want to view the study area boundaries clearly delineated on top of the CBERS-4A base image, so that I understand the exact spatial extent of the analyzed neighborhood.
6. As a presenter, I want layers organized into five methodology-based collapsible groups (Reference, Vegetation, Infrastructure, Restrictions, Results), so that the layer hierarchy naturally mirrors the chapters of my monograph.
7. As a presenter, I want to toggle the visibility of each vector and raster layer individually via checkboxes, so that I can isolate specific variables when answering questions from the committee.
8. As a presenter, I want an opacity slider for each active layer, so that I can blend spectral rasters (like MSAVI/NDVI) over the RGB orthophoto to visually demonstrate vegetation canopy correspondence.
9. As an evaluator, I want to click on any layer item to view its detailed scientific card in the Information Panel, so that I understand what equation produced it, its spatial resolution, and its data source.
10. As an evaluator reading the information panel for MSAVI, I want to see an explicit methodological explanation of why MSAVI was preferred over NDVI to mitigate urban asphalt and concrete soil noise, so that the scientific rigor of the spectral processing is transparent.
11. As an evaluator, I want to inspect a dynamic legend that automatically updates to reflect the active layer, so that I can interpret continuous metric gradients ($ME_p$) and discrete botanical classifications accurately.
12. As a presenter, I want the legend for the Spatial Metric ($ME_p$) to clearly differentiate the score intervals (Inapto = 0, Baixa Aptidão = 1–39, Moderada Aptidão = 40–69, Alta Aptidão = 70–100), so that the committee understands the suitability graduation.
13. As an evaluator, I want to click on a sidewalk polygon or centerline point and see its real calculated width in meters, length, and accessibility status in a clean popup or inspection card, so that I can validate the Voronoi Medial Axis width analysis.
14. As an evaluator, I want to click on a recommended planting location and view the ranked list of native tree species assigned to that point (including scientific name, popular name, growth rate, root system type, and mature canopy height), so that I can assess the silvicultural decision matrix.
15. As a presenter, I want a single-click "Preset A: Referência" button, so that the visualizer immediately resets to show only the RGB satellite image and territorial limits without manually toggling dozens of layers.
16. As a presenter, I want a single-click "Preset B: Diagnóstico da Vegetação" button, so that the map activates the MSAVI/NDVI raster and dense canopy exclusion mask simultaneously.
17. As a presenter, I want a single-click "Preset C: Restrições Urbanas" button, so that the map displays sidewalks, aerial electrical wiring, utility poles, underground networks, and strict 2D/3D exclusion buffers together.
18. As a presenter, I want a single-click "Preset D: Resultado Final" button, so that the map showcases prioritized planting clusters, the $ME_p$ suitability surface, and recommended native species.
19. As a presenter, I want an "Apresentar" (Presentation Mode) button in the header that collapses sidebars and expands the map to fullscreen with a minimalist floating legend, so that projected slides and visuals remain clean and legible to an auditorium.
20. As a presenter, I want to toggle sidebars back on demand during presentation mode, so that I can field spontaneous detailed inquiries from examiners.
21. As a GIS developer, I want all layer definitions, file paths, visual styles, and metadata stored in an external `config/layers.json` catalog, so that I can add or update layers without altering core application code.
22. As a GIS developer, I want pre-rendered raster tiles or georeferenced image overlays used for continuous surfaces, so that the browser does not crash attempting to decode uncompressed multi-gigabyte GeoTIFFs directly in JavaScript.
23. As a GIS developer, I want all vector layers loaded asynchronously as standard GeoJSON in WGS 84 (EPSG:4326), so that geometries render natively in Leaflet with optimal vector performance.
24. As a user, I want user-friendly visual feedback (loading spinners, graceful error notifications) when a dataset fails to load or is missing from disk, so that the application never freezes or breaks silently.
25. As a presenter, I want an easily accessible "Reset View" button in the header, so that if I zoom in too far or pan away, I can instantly restore the neighborhood bounding box.

---

## Implementation Decisions

### 1. Architectural Strategy & Modules

- **Static Decoupled Architecture:** Zero server-side business logic and zero SQL database. Execution relies on any standard static HTTP server (e.g. `python3 -m http.server 8000` or `npx serve`).
- **Native ES Modules (Vanilla JS):** Modular ES6 JavaScript without compilation steps, Webpack, Vite, React, or complex bundling to guarantee long-term academic reproducibility and instant zero-install local startup.
- **Leaflet 1.9+ Core:** The geographic engine handles tiled base layers, vector GeoJSON overlays, pan/zoom interaction, popups, and spatial bounds.

### 2. File and Directory Structure (`arbo-view`)

```text
04_Codigo_e_Processamento/01_Scripts/arbo-view/
├── index.html                   # Shell HTML estruturado em 6 regiões
├── assets/                      # Ícones SVG, fontes e favicons locais
│   └── icons/
├── css/
│   ├── styles.css               # Estilos globais, grid 1440x900 e variáveis
│   ├── components.css           # Estilos de painéis, accordion e sliders
│   └── presentation.css         # Regras de sobreposição do modo apresentação
├── js/
│   ├── app.js                   # Ponto de entrada, orquestração e inicialização
│   ├── map.js                   # Instanciação do Leaflet, CRS, zoom e bounds
│   ├── catalog.js               # Carregador e validador do layers.json e presets.json
│   ├── layers.js                # Fábrica de camadas Leaflet (GeoJSON e Rasters)
│   ├── legend.js                # Renderizador dinâmico de legendas contínuas e discretas
│   ├── inspect.js               # Gerenciador de cliques e exibição de atributos de feições
│   └── presets.js               # Lógica de chaveamento de estados predefinidos
├── config/
│   ├── layers.json              # Catálogo formal de camadas, estilos e metadados
│   └── presets.json             # Definição dos 4 presets metodológicos
├── scripts/
│   └── export_data_to_web.py    # Script utilitário GDAL/GeoPandas para converter GPKG/TIF para web
└── README.md                    # Instruções de execução local e reprodutibilidade
```

### 3. Data Flow and Catalog Contract (`config/layers.json`)

The catalog decouples data inventory from interface code:

```json
{
  "neighborhoods": [
    {
      "id": "vitoria_ilhadofrade",
      "name": "Vitória — Ilha do Frade",
      "center": [-20.3015, -40.2882],
      "zoom": 16,
      "bounds": [[-20.3070, -40.2930], [-20.2960, -40.2830]]
    }
  ],
  "groups": [
    {
      "id": "vegetacao",
      "title": "2. Diagnóstico da Vegetação",
      "layers": [
        {
          "id": "msavi_raster",
          "title": "Índice MSAVI (Solo Ajustado)",
          "type": "raster",
          "url": "data/vitoria_ilhadofrade/raster/msavi_tiles/{z}/{x}/{y}.png",
          "bounds": [[-20.3070, -40.2930], [-20.2960, -40.2830]],
          "opacity": 0.85,
          "visible": false,
          "metadata": {
            "objective": "Mapear a densidade de cobertura vegetal mitigando o ruído de fundo do solo urbano.",
            "source": "CBERS-4A WPM (Fusão Pancromática 2m)",
            "method": "MSAVI = (2*NIR + 1 - sqrt((2*NIR + 1)^2 - 8*(NIR - RED))) / 2",
            "crs": "SIRGAS 2000 / UTM 24S (Convertido para Web)",
            "interpretation": "Valores >= 0.4 indicam dossel vegetal denso; valores < 0.2 indicam pavimento/concreto."
          },
          "legend": {
            "type": "continuous",
            "min": -0.2,
            "max": 0.8,
            "stops": ["#d73027", "#fee08b", "#d9ef8b", "#1a9850"]
          }
        }
      ]
    }
  ]
}
```

### 4. Cartographic & Spatial Standards

- **Coordinate Transformation:** All geospatial data derived from `03_Dados_e_Bases/` and `Outputs/` in UTM SIRGAS 2000 (EPSG:31984) must be reprojected to WGS84 (EPSG:4326) for GeoJSON and Web Mercator (EPSG:3857) for raster tiles.
- **Raster Management:** Rasters are pre-rendered into standard Slippy Map Tile structures (`{z}/{x}/{y}.png`) or optimized bounding-box PNG overlays via `export_data_to_web.py` using GDAL/rasterio, preventing client-side RAM exhaustion.
- **Layer Z-Index Ordering:** Leaflet map panes enforce strict cartographic layering:
  1. Base Orthophoto / Satellite (`tilePane`, z=200)
  2. Continuous Spectral Rasters (`overlayPane` bottom, z=400)
  3. Sidewalk Polygons & Streets (`overlayPane` mid, z=450)
  4. Network Lines & Cables (`overlayPane` upper, z=500)
  5. Poles & Planting Candidate Points (`markerPane`, z=600)

---

## Testing Decisions

### What Makes a Good Test

- **Behavioral & Interaction Focus:** Verify observable DOM transformations, Leaflet layer state changes, event reactions, and catalog parsing resilience, rather than internal function variables.
- **No Mocking of Leaflet Core when testing integration:** Use real headless DOM fixtures (e.g. via Vitest / Playwright / Python test server) where layer addition, removal, and opacity modifications are directly verified against the Leaflet map state.

### Modules Tested

1. **Catalog & Preset Parser (`test_catalog.js` / `test_presets.js`):** Validates schema adherence of `layers.json`, handles missing files gracefully, detects circular dependencies, and confirms preset toggle logic.
2. **Layer Factory & Coordinate Conversion (`test_layers.js`):** Confirms correct Leaflet layer creation (`L.geoJSON`, `L.tileLayer`, `L.imageOverlay`) and verifies GeoJSON coordinate winding order.
3. **Attribute Inspector & Legend Engine (`test_inspect.js` / `test_legend.js`):** Tests attribute formatting (units, labels) and verifies gradient/discrete swatch DOM generation.
4. **End-to-End Visual Smoke Test:** Confirms the application initializes with zero console errors, loads the default neighborhood, and toggles presentation mode seamlessly.

### Prior Art

- Test patterns established in `04_Codigo_e_Processamento/01_Scripts/arbo-process/tests/` (137 automated pytest tests for data validation, spatial calculations, and cartographic neatlines).

---

## Out of Scope

- Client-side GIS editing, digitizing, geometry modification, or vertex dragging.
- Performing live NDVI/MSAVI spectral calculation or DBSCAN clustering inside JavaScript in the browser.
- Replacing professional GIS software like QGIS for map authoring or complex topology creation.
- Direct raw GeoTIFF decoding of gigabyte-sized files on client-side CPU.
- User authentication, cloud database persistence, user registration, or multi-tenant authorization.

---

## Further Notes

- The color palettes must match the official monograph figures: viridis/ylgn for vegetation indices, standard infrastructural orange for electrical wiring, blue for water/sewage networks, and green graduated symbols for native species planting candidates.
- The visualizer is designed to be demonstrated during the oral defense of the academic thesis and stored as an interactive portfolio artifact in the repository.
