# 🌿 arbo-view — Painel Interativo de Diagnóstico e Arborização Urbana

Aplicação web cartográfica interativa para visualização, diagnóstico ambiental e seleção de espécies arbóreas nativas nos 4 bairros de estudo do Espírito Santo (**Vitória — Ilha do Frade**, **Linhares — Shell**, **Colatina — São Silvano** e **São Mateus — Litorâneo**).

Desenvolvido como componente interativo do projeto de pesquisa em Arborização Urbana (Orientador: Prof. Dr. Faimison).

---

## 🏛️ Arquitetura e Estrutura do Projeto

O **arbo-view** foi construído com arquitetura modular desacoplada no padrão Vanilla ES Modules e Leaflet.js, sem dependência de frameworks compilados pesados:

```
arbo-view/
├── docs/                      # PRD, Arquitetura e Issues Locais
│   ├── ARCHITECTURE.md
│   ├── PRD.md
│   └── issues/                # Issues 01 a 08
├── public/                    # Frontend estático entregue ao navegador
│   ├── index.html             # Shell da aplicação estruturada em 6 Regiões
│   ├── css/
│   │   ├── styles.css         # Grid responsivo e paleta institucional (Navy Blue)
│   │   └── presentation.css   # Modo de Apresentação Acadêmica (tela limpa)
│   ├── js/
│   │   ├── app.js             # Ponto de entrada e orquestração de eventos
│   │   ├── map.js             # Leaflet MapManager e hierarquia de Panes
│   │   ├── controls.js        # Coordenadas em tempo real e escala
│   │   ├── catalog.js         # Carregamento assíncrono de camadas e acordeões
│   │   ├── presets.js         # Presets metodológicos de visualização (A, B, C, D)
│   │   ├── layers.js          # LayerManager (GeoJSON, rasters e controle de opacidade)
│   │   ├── info.js            # InfoPanelManager (5 atributos científicos e MSAVI)
│   │   ├── legend.js          # LegendManager (gradientes contínuos e faixas MEp)
│   │   └── inspect.js         # FeatureInspector (popups de atributos e espécies)
│   ├── config/
│   │   ├── layers.json        # Catálogo mestre de camadas e metadados
│   │   └── presets.json       # Combinações de camadas por objetivo
│   └── data/                  # Dados vetoriais (GeoJSON) e raster por bairro
│       ├── vitoria_ilhadofrade/
│       ├── linhares_shell/
│       ├── colatina_saosilvano/
│       └── saomateus_litoraneo/
├── src/
│   ├── config/                # Espelhamento de configurações do backend
│   └── scripts/
│       ├── serve.py           # Servidor de desenvolvimento com CORS e MIME types
│       ├── export_rasters_to_png.py
│       └── export_data_to_web.py
├── tests/
│   └── unit/                  # 20 testes unitários automatizados com pytest
│       ├── test_dom.py
│       ├── test_layers.py
│       ├── test_catalog.py
│       ├── test_vector_layers.py
│       ├── test_raster_layers.py
│       ├── test_info_panel.py
│       └── test_legend_and_inspect.py
└── pyproject.toml
```

---

## 🚀 Como Executar Localmente

### Pré-requisitos
- Python 3.10+ (ou `uv`)

### 1. Iniciar o Servidor de Desenvolvimento
A partir da raiz do repositório `arbo-view`:

```bash
# Opção A: Utilizando o script servidor com suporte nativo a CORS e MIME types
python3 src/scripts/serve.py

# Opção B: Utilizando o módulo nativo do Python apontando para public/
python3 -m http.server 8000 --directory public
```

Acesse no navegador:
👉 **`http://localhost:8000`**

---

## 🧪 Execução dos Testes Automatizados

A suíte possui cobertura unitária completa cobrindo integridade do DOM, Leaflet Panes, catálogo, camadas vetoriais e raster, painel informativo, legendas e inspeção:

```bash
# Executar todos os 20 testes com pytest
uv run pytest
# ou
python3 -m pytest
```

---

## 🎨 Funcionalidades Principais

1. **Navegação Multiaérea:** Alternância instantânea entre Vitória (Ilha do Frade), Linhares (Shell), Colatina (São Silvano) e São Mateus (Litorâneo).
2. **Presets Metodológicos de 1 Clique:**
   - `[Preset A]` Diagnóstico da Vegetação (MSAVI + Dossel)
   - `[Preset B]` Conflitos de Infraestrutura (Postes + Fiação + Calçadas)
   - `[Preset C]` Potencial de Plantio (Pixels Vagos + Buffers de Exclusão)
   - `[Preset D]` Síntese e Aptidão (Métrica Espacial $ME_p$ + Espécies Selecionadas)
3. **Hierarquia Cartográfica Estrita (Leaflet Panes):**
   - `baseImagePane` (z-index 200)
   - `rasterOverlayPane` (z-index 400)
   - `polygonVectorPane` (z-index 450)
   - `lineVectorPane` (z-index 500)
   - `markerVectorPane` (z-index 600)
4. **Contexto Metodológico com Rastreabilidade Científica:**
   - Apresentação da formulação do MSAVI (*Qi et al., 1994*) para mitigação do background de solo urbano.
   - Fórmula matemática da Métrica Espacial de Aptidão ($ME_p \in [0, 100]$).
5. **Modo de Apresentação Acadêmica:**
   - Visualização em tela limpa acionada pelo botão **"Apresentar"** ou atalho `Esc` para projeção de bancas e defesas.
