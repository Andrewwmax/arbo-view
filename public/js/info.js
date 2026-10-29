/**
 * public/js/info.js — Gerenciador do Painel de Informações Metodológicas
 * 
 * Responsável por:
 * 1. Exibir estado vazio orientador caso nenhuma camada esteja selecionada.
 * 2. Renderizar card estruturado com 5 seções científicas:
 *    (A) Identificação da Camada (Título, tipo de dado e pane)
 *    (B) Objetivo da análise
 *    (C) Procedência e Sensores (Satélite, resolução, CRS)
 *    (D) Método e parâmetros (Fórmulas matemáticas, ex: Qi et al. 1994, normalizações)
 *    (E) Interpretação cartográfica das grandezas
 */

export class InfoPanelManager {
  /**
   * @param {string} containerId ID do elemento container do painel
   */
  constructor(containerId = "info-panel") {
    this.container = document.getElementById(containerId);
    this.currentLayer = null;
  }

  /**
   * Renderiza o estado vazio inicial
   */
  renderEmptyState() {
    if (!this.container) return;
    this.currentLayer = null;
    this.container.innerHTML = `
      <div class="empty-state-info">
        <div class="empty-icon">ℹ️</div>
        <p class="empty-title">Nenhuma camada selecionada</p>
        <p class="empty-desc">Clique em qualquer camada no painel esquerdo para visualizar sua descrição metodológica, fórmula espectral, procedência e critérios de classificação.</p>
      </div>
    `;
  }

  /**
   * Renderiza os metadados científicos da camada selecionada
   * @param {Object} layer Objeto de configuração da camada
   */
  renderLayerInfo(layer) {
    if (!this.container || !layer) return;
    this.currentLayer = layer;

    const metadata = layer.metadata || {};
    const typeLabel = layer.type === "raster" ? "Raster Contínuo / Imagem" : "Vetor Espacial (GeoJSON)";
    const crs = metadata.crs || "WGS 84 (EPSG:4326)";
    const objective = metadata.objective || "Finalidade analítica da camada no diagnóstico urbano.";
    const source = metadata.source || "Base de dados cartográfica e de sensoriamento remoto.";
    const method = metadata.method || "Procedimento de processamento geoespacial padronizado.";
    const interpretation = metadata.interpretation || "Critérios de leitura espacial das grandezas e símbolos.";

    this.container.innerHTML = `
      <div class="info-card">
        <header class="info-card-header">
          <div class="info-badge-type">${typeLabel}</div>
          <h3 class="info-card-title">${layer.title}</h3>
          <div class="info-card-id">ID: <code>${layer.id}</code></div>
        </header>

        <section class="info-section">
          <h4 class="info-section-title">🎯 Objetivo</h4>
          <p class="info-section-content">${objective}</p>
        </section>

        <section class="info-section">
          <h4 class="info-section-title">📡 Procedência & Sensores</h4>
          <p class="info-section-content">${source}</p>
          <div class="info-meta-tag">CRS: ${crs}</div>
        </section>

        <section class="info-section">
          <h4 class="info-section-title">📐 Método & Formulação</h4>
          <div class="info-section-method">
            ${this.formatMethod(method)}
          </div>
        </section>

        <section class="info-section">
          <h4 class="info-section-title">🔍 Interpretação Cartográfica</h4>
          <p class="info-section-content">${interpretation}</p>
        </section>
      </div>
    `;
  }

  /**
   * Formata métodos destacando fórmulas ou referências matemáticas
   */
  formatMethod(methodText) {
    // Se contiver equação (sinal de = ou parênteses matemáticos), estilizar em bloco destacado
    if (methodText.includes("=") || methodText.includes("Qi et al.")) {
      return `
        <div class="method-equation-box">
          <code>${methodText}</code>
        </div>
      `;
    }
    return `<p class="info-section-content">${methodText}</p>`;
  }
}
