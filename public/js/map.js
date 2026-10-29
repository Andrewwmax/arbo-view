/**
 * public/js/map.js — Gerenciador Central da Instância do Leaflet e Panes Cartográficos
 */

export const NEIGHBORHOOD_DEFAULTS = {
  vitoria_ilhadofrade: {
    id: "vitoria_ilhadofrade",
    name: "Vitória — Ilha do Frade",
    center: [-20.3015, -40.2882],
    zoom: 16,
    bounds: [[-20.3070, -40.2930], [-20.2960, -40.2830]]
  },
  linhares_shell: {
    id: "linhares_shell",
    name: "Linhares — Shell",
    center: [-19.3920, -40.0670],
    zoom: 16,
    bounds: [[-19.4000, -40.0750], [-19.3850, -40.0600]]
  },
  colatina_saosilvano: {
    id: "colatina_saosilvano",
    name: "Colatina — São Silvano",
    center: [-19.5350, -40.6300],
    zoom: 16,
    bounds: [[-19.5420, -40.6380], [-19.5280, -40.6220]]
  },
  saomateus_litoraneo: {
    id: "saomateus_litoraneo",
    name: "São Mateus — Litorâneo",
    center: [-18.7200, -39.8600],
    zoom: 16,
    bounds: [[-18.7280, -39.8700], [-18.7120, -39.8500]]
  }
};

export class MapManager {
  constructor(containerId = "map") {
    this.containerId = containerId;
    this.map = null;
    this.currentNeighborhood = NEIGHBORHOOD_DEFAULTS.vitoria_ilhadofrade;
    this.panes = {};
  }

  /**
   * Inicializa o mapa com opções cartográficas e panes ordenados
   */
  init(neighborhoodId = "vitoria_ilhadofrade") {
    if (typeof L === "undefined") {
      console.error("Leaflet (L) não está disponível no escopo global.");
      return null;
    }

    this.currentNeighborhood = NEIGHBORHOOD_DEFAULTS[neighborhoodId] || NEIGHBORHOOD_DEFAULTS.vitoria_ilhadofrade;

    this.map = L.map(this.containerId, {
      center: this.currentNeighborhood.center,
      zoom: this.currentNeighborhood.zoom,
      zoomControl: false, // Controle de zoom customizado/re-posicionado
      attributionControl: false // Movido para barra inferior
    });

    // Adicionar controle de zoom no topo esquerdo
    L.control.zoom({ position: "topleft" }).addTo(this.map);

    // Configurar escala métrica nativa do Leaflet
    L.control.scale({
      position: "bottomleft",
      metric: true,
      imperial: false,
      maxWidth: 150
    }).addTo(this.map);

    this.setupPanes();
    this.setupBaseLayer();
    this.fitCurrentBounds();

    return this.map;
  }

  /**
   * Configura os Panes customizados para garantir ordem rígida de sobreposição cartográfica
   */
  setupPanes() {
    const paneDefinitions = [
      { name: "baseImagePane", zIndex: 200 },      // Ortofoto / CBERS-4A RGB Base
      { name: "rasterOverlayPane", zIndex: 400 },   // MSAVI / NDVI / Rasters analíticos
      { name: "polygonVectorPane", zIndex: 450 },   // Calçadas / Quadras / Buffers de Exclusão
      { name: "lineVectorPane", zIndex: 500 },      // Redes Elétricas / Água / Esgoto
      { name: "markerVectorPane", zIndex: 600 }     // Postes / Covas de plantio recomendadas
    ];

    paneDefinitions.forEach(({ name, zIndex }) => {
      const pane = this.map.createPane(name);
      pane.style.zIndex = zIndex;
      this.panes[name] = pane;
    });
  }

  /**
   * Adiciona camada base neutra (OpenStreetMap / CartoDB Positron como referência)
   */
  setupBaseLayer() {
    // Camada cartográfica neutra de referência base
    this.baseLayer = L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", {
      maxZoom: 20,
      subdomains: "abcd",
      pane: "baseImagePane"
    }).addTo(this.map);
  }

  /**
   * Enquadra a visão do mapa nos limites da área de estudo atual
   */
  fitCurrentBounds() {
    if (!this.map || !this.currentNeighborhood) return;
    this.map.fitBounds(this.currentNeighborhood.bounds, {
      padding: [20, 20],
      maxZoom: 18,
      animate: true
    });
  }

  /**
   * Altera a área de estudo / bairro ativo
   */
  setNeighborhood(neighborhoodId) {
    if (!NEIGHBORHOOD_DEFAULTS[neighborhoodId]) {
      console.warn(`Bairro não reconhecido: ${neighborhoodId}`);
      return;
    }
    this.currentNeighborhood = NEIGHBORHOOD_DEFAULTS[neighborhoodId];
    this.fitCurrentBounds();
  }

  /**
   * Força recálculo do tamanho da viewport (após colapso/expansão de sidebars)
   */
  invalidateSize() {
    if (this.map) {
      setTimeout(() => {
        this.map.invalidateSize();
      }, 200);
    }
  }
}
