# 🏛️ Plano de Arquitetura Técnica — Visualizador Geográfico arbo-view

**Projeto:** `arbo-view` (Frontend do Projeto de Arborização Urbana / Monografia)  
**Documentos Relacionados:** `def-arbo-view.md`, `.scratch/arbo-view/PRD.md`, `.specs/features/arbo_view/`  
**Data:** 2026-10-28  
**Autor:** Antigravity / Tech Lead & Arquiteto

---

## 1. 🎯 Visão Executiva e Diretrizes Arquiteturais

O **arbo-view** é uma aplicação web geográfica de alta fidelidade cartográfica e estática, projetada como complemento interativo à defesa de monografia sobre análise espacial da arborização urbana metropolitana no Espírito Santo (abrangendo Vitória, Linhares, Colatina e São Mateus).

### Diretrizes Centrais (Invariantes)

1. **Desacoplamento Total de Backend de Negócio:** Sem servidores de aplicação complexos, microsserviços ou bancos de dados SQL/NoSQL. Toda a computação geoespacial pesada (NDVI/MSAVI, Medial Axis, DBSCAN e seleção silvicultural) é pré-calculada pelo `arbo-process`. O `arbo-view` consome estritamente arquivos estáticos.
2. **Zero-Build no Cliente (Vanilla ES Modules):** A interface utiliza JavaScript ES6+ nativo sem bundlers intrusivos (Webpack, Rollup, Vite) ou transpiladores na versão de produção, assegurando máxima portabilidade e execução com zero configurações adicionais em bancas examinadoras.
3. **Isolamento de Ambiente e Gestão Determinística (Python / uv):** Ferramentas de apoio (servidor estático, scripts de preparação cartográfica e testes unitários/E2E) são gerenciadas em ambiente virtual dedicado via `uv` com `pyproject.toml` formal.
4. **Respeito aos Dados Originais:** A base científica em `03_Dados_e_Bases/` e `Outputs/` permanece inalterada; um script automatizado de exportação gera os subprodutos web (GeoJSON em WGS 84 e tiles/PNGs georreferenciados).

---

## 2. 🛠️ Stack Tecnológica e Bibliotecas

| Camada | Tecnologia / Biblioteca | Versão / Padrão | Justificativa Técnica |
| --- | --- | --- | --- |
| **Ambiente & Ferramentas** | `uv` / Python | Python 3.12+ (ou 3.10+) | Gerenciador extremamente rápido de dependências para o ambiente de testes e scripts de automação. |
| **Servidor Local** | `scripts/serve.py` / `uv run python -m http.server` | HTTP/1.1 Nativo | Execução local sem falhas com controle de cabeçalhos CORS e MIME types (`.js`, `.json`, `.geojson`, `.png`). |
| **Estrutura & Semântica** | HTML5 | Semântico | Organização rígida nas 6 regiões espaciais acadêmicas de `def-arbo-view.md`. |
| **Estilos & Layout** | CSS3 Nativo (Variables, Grid, Flexbox) | CSS Moderno | Layout padrão para 1440×900px, transições fluidas e colapso responsivo para apresentação. |
| **Lógica de Interface** | JavaScript ES Modules (`import`/`export`) | ES2022+ | Modularidade limpa (`app.js`, `map.js`, `catalog.js`, `layers.js`, `legend.js`, `inspect.js`, `presets.js`). |
| **Motor Cartográfico** | **Leaflet** | `1.9.4` (CDN + Fallback local) | Motor de renderização cartográfica leve (<40kB), de altíssimo desempenho para vetores e tiles rasters. |
| **Formato Vetorial** | **GeoJSON (RFC 7946)** | WGS 84 (EPSG:4326) | Padrão nativo do navegador para representação de polígonos de calçada, fiação, postes e covas de plantio. |
| **Formato Raster** | **Tiles PNG / GeoTIFF exportado** | Slippy Map / Web Mercator | Evita decodificar TIFs multiespectrais pesados no cliente; entrega fatiamento piramidal `{z}/{x}/{y}.png`. |
| **Processamento Auxiliar** | `geopandas`, `rasterio`, `shapely` | Via `.venv` | Conversão e reprojeção de UTM 24S (EPSG:31984) para WGS 84 / Web Mercator. |
| **Suíte de Testes** | `pytest`, `pytest-cov`, `unittest` | Suíte Automatizada | Validação de seletores DOM, schemas JSON de catálogos e integridade cartográfica. |

---

## 3. 🗺️ Mapeamento e Cobertura das 8 Issues (Tracer Bullets)

O plano de arquitetura atende de ponta a ponta cada uma das 8 issues cadastradas em `.scratch/arbo-view/issues/`:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   MAPA DE DEPENDÊNCIA DAS ISSUES                       │
│                                                                        │
│   [Issue 01: Scaffold & Server] ──► [Issue 02: Leaflet Core]           │
│                                                │                       │
│                                                ▼                       │
│                                   [Issue 03: Catálogo & Presets]       │
│                                                │                       │
│                        ┌───────────────────────┴──────────────────────┐ │
│                        ▼                                              ▼ │
│          [Issue 04: Vetores GeoJSON]                      [Issue 06: Info Panel]
│                        │                                              │ │
│                        ▼                                              ▼ │
│          [Issue 05: Rasters & MSAVI] ──► [Issue 07: Legendas & Inspect]│
│                                                        │               │
│                                                        ▼               │
│                                           [Issue 08: Modo Apresentação]│
└────────────────────────────────────────────────────────────────────────┘
```

### Detalhamento por Issue

#### • Issue 01: Scaffold e Servidor Estático Local com Grid de 6 Regiões

- **Módulos:** `index.html`, `css/styles.css`, `scripts/serve.py`, `pyproject.toml`.
- **Arquitetura:** Layout em CSS Grid/Flexbox distribuído em 6 regiões (Cabeçalho, Camadas, Info Metodológica, Mapa, Legenda, Barra Inferior). Servidor local com entrega de tipos MIME adequados.

#### • Issue 02: Inicialização do Leaflet e Controles de Navegação Cartográfica

- **Módulos:** `js/map.js`, `js/controls.js`.
- **Arquitetura:** Criação do mapa Leaflet, injeção de panes de sobreposição com Z-Index estrito, limites geográficos (*bounds*), escala gráfica e rastreador de coordenadas lat/lon na barra inferior.

#### • Issue 03: Carregador de Catálogo de Camadas, Bairros e Presets

- **Módulos:** `js/catalog.js`, `js/presets.js`, `config/layers.json`, `config/presets.json`.
- **Arquitetura:** Leitura assíncrona dos metadados dos 4 bairros (São Mateus, Colatina, Linhares, Vitória), montagem da árvore de acordeões à esquerda e vinculação dos 4 presets (A: Ref, B: Veg, C: Restr, D: Final).

#### • Issue 04: Renderização de Camadas Vetoriais GeoJSON e Controle de Simbologia

- **Módulos:** `js/layers.js`.
- **Arquitetura:** Instanciação de `L.geoJSON` com funções temáticas (`style` e `pointToLayer`) para calçadas, fiação, postes e covas, com suporte a ligar/desligar e sliders de opacidade individuais.

#### • Issue 05: Renderização de Rasters Contínuos e Índices Espectrais (MSAVI/NDVI)

- **Módulos:** `js/layers.js`, `scripts/export_data_to_web.py`.
- **Arquitetura:** Suporte a `L.tileLayer` (`{z}/{x}/{y}.png`) e `L.imageOverlay` com bounds lat/lon, renderizados no `rasterOverlayPane` (Z=400) sob os vetores e sobre a imagem base.

#### • Issue 06: Painel Informativo Metodológico Contextual

- **Módulos:** `js/app.js` (seção info), `index.html`.
- **Arquitetura:** Card científico no painel direito exibindo: Identificação, Objetivo, Procedência (CBERS-4A 2m, SIRGAS 2000), Método (Fórmula de Qi et al. 1994 para MSAVI mitigando solo urbano) e Interpretação.

#### • Issue 07: Legendas Dinâmicas e Inspetor de Atributos de Feições

- **Módulos:** `js/legend.js`, `js/inspect.js`.
- **Arquitetura:** Renderização de barras contínuas para MSAVI/$ME_p$ e swatches para espécies nativas. Captura de cliques em calçadas (largura, acessibilidade) e covas (espécies recomendadas dos 5 volumes).

#### • Issue 08: Modo de Apresentação Acadêmica, Validação Integrada e Docs

- **Módulos:** `css/presentation.css`, `README.md`.
- **Arquitetura:** Alternância para tela cheia com recolhimento animado de painéis, legenda flutuante compacta, atalho de teclado `Esc` e validação nos 4 municípios.

---

## 4. 🗂️ Estrutura Fina de Diretórios e Arquivos

```text
04_Codigo_e_Processamento/01_Scripts/arbo-view/
├── pyproject.toml              # Especificação de dependências Python (uv)
├── uv.lock                     # Lockfile do ambiente gerenciado via uv
├── .venv/                      # Ambiente virtual gerenciado via uv
├── README.md                   # Guia de instalação e execução
├── public/                     # Frontend estático servido pelo servidor HTTP
│   ├── index.html              # Shell HTML5 estruturado em 6 regiões
│   ├── assets/                 # Assets estáticos
│   │   ├── icons/              # Ícones SVG (árvore, mapa, camadas)
│   │   └── vendor/             # Fallback local do Leaflet (CSS e JS)
│   │       └── leaflet/
│   ├── css/
│   │   ├── styles.css          # Layout principal, grid 1440x900 e variáveis
│   │   └── presentation.css    # Regras de sobreposição do modo apresentação
│   └── js/
│       ├── app.js              # Ponto de entrada e orquestração dos módulos
│       ├── map.js              # Motor Leaflet, CRS, bounds e panes Z-index
│       ├── controls.js         # Escala gráfica, coordenadas e reset de zoom
│       ├── catalog.js          # Carregador assíncrono de config/layers.json
│       ├── layers.js           # Fábrica de camadas Leaflet (GeoJSON e Rasters)
│       ├── legend.js           # Gerador de legendas contínuas e discretas
│       ├── inspect.js          # Inspetor de atributos e popups informativos
│       └── presets.js          # Lógica dos 4 presets metodológicos (A, B, C, D)
├── src/                        # Scripts e configurações de apoio
│   ├── config/
│   │   ├── layers.json         # Catálogo oficial de camadas dos 4 bairros
│   │   └── presets.json        # Configuração dos presets metodológicos
│   └── scripts/
│       ├── serve.py            # Servidor HTTP estático nativo (serve pasta public/)
│       └── export_data_to_web.py # Conversão de GPKG e TIF para GeoJSON e tiles
├── data/                       # Subprodutos geoespaciais prontos para web (gerados)
│   ├── vitoria_ilhadofrade/
│   ├── linhares_shell/
│   ├── colatina_saosilvano/
│   └── saomateus_litoraneo/
├── tests/
│   ├── unit/
│   │   ├── test_dom.py         # Validação estrutural do HTML e CSS
│   │   ├── test_catalog.py     # Validação dos schemas de layers.json e presets.json
│   │   └── test_layers.py      # Teste lógico de instanciação e bounds
│   └── integration/
│       └── test_web.py         # Teste de rotas locais e integridade HTTP
└── docs/
    ├── ARCHITECTURE.md         # Plano de Arquitetura Técnica
    ├── PRD.md                  # PRD formalizado
    ├── agents/                 # Configuração de agentes e issue tracker
    └── issues/                 # As 8 issues registradas
```

---

## 5. ⚙️ Gestão de Dependências Python e Ambiente `uv`

Para garantir que a suíte de testes e os scripts rodem determinística e perfeitamente, o projeto utilizará um arquivo de manifesto `pyproject.toml` compatível com `uv`:

```toml
[project]
name = "arbo-view"
version = "0.1.0"
description = "Visualizador Geográfico da Monografia de Arborização Urbana"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "pytest>=8.0.0",
    "geopandas>=0.14.0",
    "rasterio>=1.3.0",
    "shapely>=2.0.0",
]

[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"
```

---

## 6. 🚀 Próximos Passos de Execução

1. Criar o `pyproject.toml` no diretório raiz do `arbo-view`.
2. Sincronizar o ambiente com `uv` e executar a suíte de validação da **Issue 01** (`test_dom.py`).
3. Prosseguir com a implementação sequencial da **Issue 02** (Leaflet Map Core) até a **Issue 08**, registrando cada marco no `ai-memory`.
