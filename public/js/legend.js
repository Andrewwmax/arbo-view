/**
 * public/js/legend.js — Gerenciador de Legendas Dinâmicas
 * 
 * Responsável por:
 * 1. Renderizar gradientes contínuos em CSS para índices e rasters (ex: MSAVI: -0.2 a 0.8).
 * 2. Renderizar paletas discretas com swatches para dados categóricos e faixas de aptidão (MEp: 0, 1-39, 40-69, 70-100).
 * 3. Renderizar amostras visuais de vetores (linhas de fiação, círculos de postes e polígonos de calçadas).
 * 4. Atualizar o container de legendas dinamicamente conforme camadas ativas no mapa.
 */

export class LegendManager {
  /**
   * @param {string} containerId ID do container da legenda
   */
  constructor(containerId = "legend-container") {
    this.container = document.getElementById(containerId);
    this.activeLegends = new Map(); // { layerId: layerConfig }
  }

  /**
   * Adiciona ou atualiza uma legenda para uma camada ativa
   * @param {Object} layerConfig 
   */
  addLayerLegend(layerConfig) {
    if (!layerConfig) return;
    this.activeLegends.set(layerConfig.id, layerConfig);
    this.render();
  }

  /**
   * Remove a legenda de uma camada desativada
   * @param {string} layerId 
   */
  removeLayerLegend(layerId) {
    if (this.activeLegends.has(layerId)) {
      this.activeLegends.delete(layerId);
      this.render();
    }
  }

  /**
   * Renderiza todas as legendas ativas
   */
  render() {
    if (!this.container) return;

    if (this.activeLegends.size === 0) {
      this.container.innerHTML = `<p class="legend-empty-text">Ative uma camada para exibir sua escala ou símbolos.</p>`;
      return;
    }

    this.container.innerHTML = "";

    this.activeLegends.forEach((layer) => {
      const itemEl = document.createElement("div");
      itemEl.className = "legend-block";

      const titleEl = document.createElement("div");
      titleEl.className = "legend-block-title";
      titleEl.textContent = layer.title;
      itemEl.appendChild(titleEl);

      // 1. Caso seja Métrica Espacial (MEp) com faixas de aptidão
      if (layer.id === "metrica_aptidao") {
        itemEl.appendChild(this.createMepLegend());
      }
      // 2. Caso seja Gradiente Contínuo configurado (ex: MSAVI)
      else if (layer.legend && layer.legend.type === "continuous") {
        itemEl.appendChild(this.createContinuousLegend(layer.legend));
      }
      // 3. Caso seja Vetor Estilizado com cores fixas (Polígonos, Linhas, Marcadores)
      else if (layer.style) {
        itemEl.appendChild(this.createVectorSymbolLegend(layer));
      } else {
        // Fallback genérico
        const simpleEl = document.createElement("div");
        simpleEl.className = "legend-symbol-row";
        simpleEl.innerHTML = `<span class="legend-swatch" style="background: #3b82f6;"></span><span>Camada Ativa</span>`;
        itemEl.appendChild(simpleEl);
      }

      this.container.appendChild(itemEl);
    });
  }

  /**
   * Gera a legenda em faixas discretas de classificação da Métrica Espacial (MEp)
   */
  createMepLegend() {
    const wrapper = document.createElement("div");
    wrapper.className = "legend-categories";

    const classes = [
      { label: "Inapto (0) — Colisão Física / Calçada Estreita", color: "#dc2626" },
      { label: "Baixa Aptidão (1–39) — Forte Restrição", color: "#f97316" },
      { label: "Moderada Aptidão (40–69) — Espaço Viável", color: "#eab308" },
      { label: "Alta Aptidão (70–100) — Totalmente Apto", color: "#10b981" }
    ];

    classes.forEach(c => {
      const row = document.createElement("div");
      row.className = "legend-symbol-row";
      row.innerHTML = `
        <span class="legend-swatch" style="background-color: ${c.color}; border-radius: 3px;"></span>
        <span class="legend-label">${c.label}</span>
      `;
      wrapper.appendChild(row);
    });

    return wrapper;
  }

  /**
   * Gera barra de gradiente contínuo com valores mínimo e máximo
   */
  createContinuousLegend(legendConfig) {
    const wrapper = document.createElement("div");
    wrapper.className = "legend-continuous-wrapper";

    const gradientBar = document.createElement("div");
    gradientBar.className = "legend-gradient-bar";
    gradientBar.style.background = legendConfig.gradient || "linear-gradient(to right, #d73027, #1a9850)";

    const labelsRow = document.createElement("div");
    labelsRow.className = "legend-gradient-labels";
    labelsRow.innerHTML = `
      <span>${legendConfig.min !== undefined ? legendConfig.min : "Mín"}</span>
      <span>${legendConfig.max !== undefined ? legendConfig.max : "Máx"}</span>
    `;

    wrapper.appendChild(gradientBar);
    wrapper.appendChild(labelsRow);
    return wrapper;
  }

  /**
   * Gera a amostra gráfica do símbolo vetorial
   */
  createVectorSymbolLegend(layer) {
    const wrapper = document.createElement("div");
    wrapper.className = "legend-symbol-row";
    const style = layer.style || {};

    let swatchHtml = "";
    if (layer.pane === "lineVectorPane") {
      swatchHtml = `<span class="legend-line-sample" style="border-top: 3px ${style.dashArray ? 'dashed' : 'solid'} ${style.color || '#d97706'};"></span>`;
    } else if (layer.pane === "markerVectorPane") {
      swatchHtml = `<span class="legend-circle-sample" style="background-color: ${style.fillColor || style.color || '#ef4444'}; border: 1.5px solid ${style.color || '#dc2626'};"></span>`;
    } else {
      swatchHtml = `<span class="legend-swatch" style="background-color: ${style.fillColor || style.color || '#cbd5e1'}; border: 1px solid ${style.color || '#64748b'};"></span>`;
    }

    wrapper.innerHTML = `
      ${swatchHtml}
      <span class="legend-label">${layer.title}</span>
    `;
    return wrapper;
  }
}
