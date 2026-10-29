/**
 * public/js/app.js — Ponto de Entrada da Aplicação arbo-view
 */

import { MapManager } from "./map.js";
import { ControlsManager } from "./controls.js";
import { CatalogManager } from "./catalog.js";
import { PresetsManager } from "./presets.js";

console.log("🌿 arbo-view inicializado com sucesso.");

document.addEventListener("DOMContentLoaded", async () => {
  // 1. Inicialização do Gerenciador de Mapa
  const mapManager = new MapManager("map");
  const map = mapManager.init("vitoria_ilhadofrade");

  // 2. Inicialização dos Controles e Barra Inferior
  if (map) {
    const controlsManager = new ControlsManager(map);
    controlsManager.init();
  }

  // 3. Inicialização e Carga do Catálogo de Camadas
  const catalogManager = new CatalogManager("config/layers.json");
  const presetsManager = new PresetsManager("config/presets.json");

  try {
    await catalogManager.load();
    catalogManager.render();
  } catch (err) {
    console.error("Falha ao inicializar catálogo:", err);
  }

  // 4. Inicialização dos Presets
  await presetsManager.load();
  presetsManager.init((activeLayerIds, preset) => {
    console.log(`Aplicando ${preset.title}:`, activeLayerIds);
    // Atualizar checkboxes no DOM
    document.querySelectorAll(".layer-checkbox").forEach(chk => {
      const layerId = chk.id.replace("chk-", "");
      const shouldBeActive = activeLayerIds.includes(layerId);
      chk.checked = shouldBeActive;
      const item = chk.closest(".layer-item");
      if (item) {
        item.classList.toggle("active", shouldBeActive);
      }
    });
  });

  // 5. Seletores e Elementos da Interface
  const neighborhoodSelect = document.getElementById("neighborhood-select");
  const btnReset = document.getElementById("btn-reset-view");
  const btnPresent = document.getElementById("btn-presentation-mode");
  const btnExitPresent = document.getElementById("btn-exit-presentation");
  const btnToggleLeft = document.getElementById("btn-toggle-left-sidebar");
  const btnToggleRight = document.getElementById("btn-toggle-right-sidebar");
  const panelLeft = document.getElementById("panel-layers");
  const panelRight = document.getElementById("panel-info");

  // Seletor de Bairros
  if (neighborhoodSelect) {
    neighborhoodSelect.addEventListener("change", (e) => {
      mapManager.setNeighborhood(e.target.value);
    });
  }

  // Botão de Enquadramento (Reset View)
  if (btnReset) {
    btnReset.addEventListener("click", () => {
      mapManager.fitCurrentBounds();
    });
  }

  // Alternância de painéis laterais com invalidação de tamanho do mapa
  if (btnToggleLeft && panelLeft) {
    btnToggleLeft.addEventListener("click", () => {
      panelLeft.classList.toggle("collapsed");
      mapManager.invalidateSize();
    });
  }

  if (btnToggleRight && panelRight) {
    btnToggleRight.addEventListener("click", () => {
      panelRight.classList.toggle("collapsed");
      mapManager.invalidateSize();
    });
  }

  // Alternância do Modo de Apresentação
  if (btnPresent) {
    btnPresent.addEventListener("click", () => {
      document.body.classList.add("presentation-mode");
      mapManager.invalidateSize();
    });
  }

  if (btnExitPresent) {
    btnExitPresent.addEventListener("click", () => {
      document.body.classList.remove("presentation-mode");
      mapManager.invalidateSize();
    });
  }

  // Tecla Escape para sair da apresentação
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && document.body.classList.contains("presentation-mode")) {
      document.body.classList.remove("presentation-mode");
      mapManager.invalidateSize();
    }
  });
});
