/**
 * public/js/catalog.js — Carregador e Gerenciador de Catálogo de Camadas
 */

export class CatalogManager {
  constructor(configUrl = "config/layers.json") {
    this.configUrl = configUrl;
    this.catalogData = null;
    this.container = document.getElementById("layer-tree");
    this.listeners = {
      layerToggle: [],
      layerOpacity: [],
      layerSelect: []
    };
  }

  /**
   * Carrega os dados do catálogo JSON via fetch
   */
  async load() {
    try {
      const response = await fetch(this.configUrl);
      if (!response.ok) {
        throw new Error(`Falha HTTP ${response.status} ao carregar catálogo`);
      }
      this.catalogData = await response.json();
      return this.catalogData;
    } catch (error) {
      console.error("Erro ao carregar catálogo de camadas:", error);
      if (this.container) {
        this.container.innerHTML = `
          <div class="empty-state-info" style="color: #ef4444;">
            <p><strong>Erro de Carregamento</strong></p>
            <p style="font-size: 0.75rem;">Não foi possível carregar ${this.configUrl}.</p>
          </div>
        `;
      }
      throw error;
    }
  }

  /**
   * Renderiza a árvore de grupos e camadas no container do painel esquerdo
   */
  render() {
    if (!this.container || !this.catalogData || !this.catalogData.groups) return;

    this.container.innerHTML = "";

    this.catalogData.groups.forEach((group, groupIdx) => {
      const groupEl = document.createElement("div");
      groupEl.className = "layer-group";
      groupEl.dataset.groupId = group.id;

      // Cabeçalho expansível do grupo
      const headerEl = document.createElement("div");
      headerEl.className = "group-header open";
      headerEl.innerHTML = `
        <span>${group.title}</span>
        <span class="group-arrow">▶</span>
      `;
      headerEl.addEventListener("click", () => {
        headerEl.classList.toggle("open");
        bodyEl.classList.toggle("hidden");
      });

      // Corpo com a lista de camadas
      const bodyEl = document.createElement("div");
      bodyEl.className = "group-body";

      group.layers.forEach((layer) => {
        const itemEl = document.createElement("div");
        itemEl.className = `layer-item ${layer.visible ? "active" : ""}`;
        itemEl.dataset.layerId = layer.id;

        itemEl.innerHTML = `
          <div class="layer-main-row">
            <label class="layer-checkbox-label">
              <input type="checkbox" id="chk-${layer.id}" class="layer-checkbox" ${layer.visible ? "checked" : ""}>
              <span>${layer.title}</span>
            </label>
          </div>
          <div class="layer-opacity-row">
            <span>Opacidade:</span>
            <input type="range" class="layer-opacity-slider" min="0" max="1" step="0.05" value="${layer.opacity || 1.0}">
          </div>
        `;

        // Evento de seleção para exibição no painel de informações
        itemEl.addEventListener("click", (e) => {
          if (e.target.tagName !== "INPUT") {
            this.notifySelect(layer);
            // Destaque visual
            document.querySelectorAll(".layer-item").forEach(el => el.classList.remove("selected"));
            itemEl.classList.add("selected");
          }
        });

        // Evento de alternância do checkbox
        const chk = itemEl.querySelector(".layer-checkbox");
        chk.addEventListener("change", (e) => {
          const isChecked = e.target.checked;
          itemEl.classList.toggle("active", isChecked);
          this.notifyToggle(layer.id, isChecked, layer);
        });

        // Evento do controle deslizante de opacidade
        const slider = itemEl.querySelector(".layer-opacity-slider");
        slider.addEventListener("input", (e) => {
          const val = parseFloat(e.target.value);
          this.notifyOpacity(layer.id, val, layer);
        });

        bodyEl.appendChild(itemEl);
      });

      groupEl.appendChild(headerEl);
      groupEl.appendChild(bodyEl);
      this.container.appendChild(groupEl);
    });
  }

  on(event, callback) {
    if (this.listeners[event]) {
      this.listeners[event].push(callback);
    }
  }

  notifyToggle(layerId, visible, layer) {
    this.listeners.layerToggle.forEach(cb => cb(layerId, visible, layer));
  }

  notifyOpacity(layerId, opacity, layer) {
    this.listeners.layerOpacity.forEach(cb => cb(layerId, opacity, layer));
  }

  notifySelect(layer) {
    this.listeners.layerSelect.forEach(cb => cb(layer));
  }
}
