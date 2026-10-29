/**
 * public/js/layers.js — Gerenciador de Camadas Vetoriais (GeoJSON) e Raster
 * 
 * Responsável por:
 * 1. Carregar assincronamente arquivos GeoJSON em WGS 84 (EPSG:4326) via fetch() com cache em memória.
 * 2. Aplicar simbologias e estilos cartográficos temáticos estritos de acordo com o catálogo.
 * 3. Renderizar marcadores circulares (postes, covas, pixels) com raios e cores personalizadas.
 * 4. Controlar a visibilidade no mapa respeitando os Leaflet Panes hierárquicos.
 * 5. Controlar opacidade dinâmica em tempo real (0 a 1) para vetores e rasters.
 */

export class LayerManager {
  /**
   * @param {L.Map} map Instância do mapa Leaflet
   */
  constructor(map) {
    this.map = map;
    this.currentNeighborhood = "vitoria_ilhadofrade";
    
    // Cache de dados baixados: { url: geojsonData }
    this.cache = new Map();
    
    // Camadas ativas instanciadas no Leaflet: { layerId: L.Layer }
    this.activeLayers = new Map();

    // Definições de camadas do catálogo: { layerId: layerConfig }
    this.layerConfigs = new Map();

    // Callbacks para eventos de inspeção / clique
    this.onFeatureClickCallbacks = [];
  }

  /**
   * Registra a lista de configurações de camadas conhecidas
   * @param {Array<Object>} groups Grupos vindos de layers.json
   */
  registerCatalog(groups) {
    if (!groups) return;
    groups.forEach(group => {
      group.layers.forEach(layer => {
        this.layerConfigs.set(layer.id, layer);
      });
    });
  }

  /**
   * Define o bairro atual e atualiza camadas ativas
   * @param {string} neighborhoodId 
   */
  async setNeighborhood(neighborhoodId) {
    this.currentNeighborhood = neighborhoodId;
    
    // Recarregar todas as camadas atualmente visíveis para o novo bairro
    const currentActiveIds = Array.from(this.activeLayers.keys());
    for (const id of currentActiveIds) {
      const config = this.layerConfigs.get(id);
      this.removeLayer(id);
      if (config) {
        await this.addLayer(config);
      }
    }
  }

  /**
   * Resolve a URL substituindo o placeholder {neighborhood}
   * @param {string} template 
   * @returns {string}
   */
  resolveUrl(template) {
    return template.replace("{neighborhood}", this.currentNeighborhood);
  }

  /**
   * Busca e cacheia dados GeoJSON
   * @param {string} url 
   * @returns {Promise<Object>}
   */
  async fetchGeoJSON(url) {
    if (this.cache.has(url)) {
      return this.cache.get(url);
    }
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`Falha ao carregar GeoJSON de ${url} (HTTP ${response.status})`);
    }
    const data = await response.json();
    this.cache.set(url, data);
    return data;
  }

  /**
   * Cria uma camada L.geoJSON estilizada a partir da configuração
   * @param {Object} layerConfig Configuração da camada vinda de layers.json
   * @param {Object} geojsonData Objeto GeoJSON
   * @returns {L.GeoJSON}
   */
  createGeoJSONLayer(layerConfig, geojsonData) {
    const paneName = layerConfig.pane || "polygonVectorPane";
    const initialOpacity = layerConfig.opacity !== undefined ? layerConfig.opacity : 1.0;

    const geoJsonLayer = L.geoJSON(geojsonData, {
      pane: paneName,
      style: (feature) => {
        return this.getFeatureStyle(layerConfig, feature, initialOpacity);
      },
      pointToLayer: (feature, latlng) => {
        return this.createPointMarker(layerConfig, feature, latlng, initialOpacity);
      },
      onEachFeature: (feature, layer) => {
        layer.on("click", (e) => {
          if (L.DomEvent && L.DomEvent.stopPropagation) {
            L.DomEvent.stopPropagation(e);
          }
          this.notifyFeatureClick(layerConfig, feature, layer, e.latlng);
        });
      }
    });

    // Guardar referência de opacidade no objeto da camada
    geoJsonLayer._currentOpacity = initialOpacity;
    geoJsonLayer._layerConfig = layerConfig;

    return geoJsonLayer;
  }

  /**
   * Determina o estilo vetorial para polígonos e linhas
   */
  getFeatureStyle(layerConfig, feature, opacity) {
    const defaultStyle = {
      color: "#2563eb",
      weight: 2,
      opacity: opacity,
      fillColor: "#3b82f6",
      fillOpacity: opacity * 0.35
    };

    const cfgStyle = layerConfig.style || {};
    const weight = cfgStyle.weight !== undefined ? cfgStyle.weight : defaultStyle.weight;
    const color = cfgStyle.color || defaultStyle.color;
    const fillColor = cfgStyle.fillColor || color;
    const fillOpacity = cfgStyle.fillOpacity !== undefined ? cfgStyle.fillOpacity * opacity : defaultStyle.fillOpacity * opacity;
    const dashArray = cfgStyle.dashArray || null;

    return {
      color: color,
      weight: weight,
      opacity: opacity,
      fillColor: fillColor,
      fillOpacity: fillOpacity,
      dashArray: dashArray
    };
  }

  /**
   * Converte pontos em CircleMarker com raios e cores configuradas
   */
  createPointMarker(layerConfig, feature, latlng, opacity) {
    const cfgStyle = layerConfig.style || {};
    const radius = cfgStyle.radius || 4;
    const color = cfgStyle.color || "#e53e3e";
    const fillColor = cfgStyle.fillColor || color;
    const weight = cfgStyle.weight !== undefined ? cfgStyle.weight : 1.5;
    const fillOpacity = cfgStyle.fillOpacity !== undefined ? cfgStyle.fillOpacity * opacity : 0.85 * opacity;

    return L.circleMarker(latlng, {
      pane: layerConfig.pane || "markerVectorPane",
      radius: radius,
      color: color,
      weight: weight,
      opacity: opacity,
      fillColor: fillColor,
      fillOpacity: fillOpacity
    });
  }

  /**
   * Adiciona uma camada ao mapa
   * @param {Object} layerConfig 
   */
  async addLayer(layerConfig) {
    if (!this.map || !layerConfig) return null;
    const layerId = layerConfig.id;

    if (this.activeLayers.has(layerId)) {
      return this.activeLayers.get(layerId);
    }

    const resolvedUrl = this.resolveUrl(layerConfig.url);

    try {
      if (layerConfig.type === "geojson") {
        const geojsonData = await this.fetchGeoJSON(resolvedUrl);
        const leafletLayer = this.createGeoJSONLayer(layerConfig, geojsonData);
        leafletLayer.addTo(this.map);
        this.activeLayers.set(layerId, leafletLayer);
        return leafletLayer;
      }
    } catch (err) {
      console.warn(`[LayerManager] Aviso: Não foi possível carregar a camada ${layerId} (${resolvedUrl}):`, err.message);
      return null;
    }
  }

  /**
   * Remove uma camada do mapa
   * @param {string} layerId 
   */
  removeLayer(layerId) {
    if (this.activeLayers.has(layerId)) {
      const leafletLayer = this.activeLayers.get(layerId);
      if (this.map.hasLayer(leafletLayer)) {
        this.map.removeLayer(leafletLayer);
      }
      this.activeLayers.delete(layerId);
    }
  }

  /**
   * Alterna a visibilidade de uma camada
   * @param {string} layerId 
   * @param {boolean} visible 
   * @param {Object} layerConfig 
   */
  async toggleLayer(layerId, visible, layerConfig) {
    const config = layerConfig || this.layerConfigs.get(layerId);
    if (!config) return;

    if (visible) {
      await this.addLayer(config);
    } else {
      this.removeLayer(layerId);
    }
  }

  /**
   * Atualiza a opacidade de uma camada em tempo real
   * @param {string} layerId 
   * @param {number} opacity (0 a 1)
   */
  setLayerOpacity(layerId, opacity) {
    if (!this.activeLayers.has(layerId)) return;
    const leafletLayer = this.activeLayers.get(layerId);
    const config = this.layerConfigs.get(layerId);
    if (!config) return;

    leafletLayer._currentOpacity = opacity;

    if (config.type === "geojson" && typeof leafletLayer.setStyle === "function") {
      leafletLayer.setStyle((feature) => {
        return this.getFeatureStyle(config, feature, opacity);
      });

      if (typeof leafletLayer.eachLayer === "function") {
        leafletLayer.eachLayer((child) => {
          if (child.setStyle) {
            const cfgStyle = config.style || {};
            child.setStyle({
              opacity: opacity,
              fillOpacity: (cfgStyle.fillOpacity !== undefined ? cfgStyle.fillOpacity : 0.85) * opacity
            });
          }
        });
      }
    } else if (typeof leafletLayer.setOpacity === "function") {
      leafletLayer.setOpacity(opacity);
    }
  }

  /**
   * Registra callback para clique em feições
   */
  onFeatureClick(callback) {
    this.onFeatureClickCallbacks.push(callback);
  }

  notifyFeatureClick(layerConfig, feature, layer, latlng) {
    this.onFeatureClickCallbacks.forEach(cb => cb({ layerConfig, feature, layer, latlng }));
  }

  /**
   * Retorna se uma camada está ativa no mapa
   * @param {string} layerId 
   */
  isLayerActive(layerId) {
    return this.activeLayers.has(layerId);
  }
}
