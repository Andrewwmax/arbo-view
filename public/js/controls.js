/**
 * public/js/controls.js — Controles Cartográficos e Rastreamento de Barra Inferior
 */

export class ControlsManager {
  constructor(mapInstance) {
    this.map = mapInstance;
    this.coordsElement = document.getElementById("cursor-coordinates");
    this.zoomElement = document.getElementById("zoom-level");
    this.scaleElement = document.getElementById("scale-indicator");
  }

  init() {
    if (!this.map) return;

    this.bindCursorCoordinates();
    this.bindZoomTracker();
  }

  /**
   * Monitora o movimento do mouse para atualizar coordenadas em graus decimais formatados
   */
  bindCursorCoordinates() {
    this.map.on("mousemove", (event) => {
      if (this.coordsElement) {
        const lat = event.latlng.lat.toFixed(5);
        const lng = event.latlng.lng.toFixed(5);
        this.coordsElement.textContent = `Lat: ${lat}°, Lon: ${lng}°`;
      }
    });

    this.map.on("mouseout", () => {
      if (this.coordsElement) {
        this.coordsElement.textContent = "Lat: ---, Lon: ---";
      }
    });
  }

  /**
   * Atualiza indicador de zoom e estimativa de escala
   */
  bindZoomTracker() {
    const updateZoom = () => {
      const currentZoom = this.map.getZoom();
      if (this.zoomElement) {
        this.zoomElement.textContent = currentZoom;
      }
      if (this.scaleElement) {
        // Estimativa aproximada de escala visual por zoom
        const scaleMap = {
          14: "1:25.000",
          15: "1:15.000",
          16: "1:8.000",
          17: "1:4.000",
          18: "1:2.000",
          19: "1:1.000",
          20: "1:500"
        };
        this.scaleElement.textContent = scaleMap[currentZoom] || `Zoom ${currentZoom}`;
      }
    };

    this.map.on("zoomend", updateZoom);
    updateZoom();
  }
}
