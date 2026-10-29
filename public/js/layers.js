/**
 * public/js/layers.js — Gerenciador de Camadas Vetoriais (GeoJSON) e Raster
 * 
 * Responsável por:
 * 1. Carregar assincronamente arquivos GeoJSON em WGS 84 (EPSG:4326) via fetch() com cache em memória.
 * 2. Carregar camadas raster georreferenciadas (L.imageOverlay) e tiles piramidais (L.tileLayer).
 * 3. Aplicar simbologias e estilos cartográficos temáticos estritos de acordo com o catálogo.
 * 4. Renderizar marcadores circulares (postes, covas, pixels) com raios e cores personalizadas.
 * 5. Controlar a visibilidade no mapa respeitando os Leaflet Panes hierárquicos:
 *    - baseImagePane (200) -> Rasters de satélite/fundo
 *    - rasterOverlayPane (400) -> Índices espectrais (MSAVI/NDVI)
 *    - polygonVectorPane (450) -> Calçadas, dossel e buffers de exclusão
 *    - lineVectorPane (500) -> Rede elétrica e eixos viários
 *    - markerVectorPane (600) -> Postes e covas candidatas
 * 6. Controlar opacidade dinâmica em tempo real (0 a 1) para vetores e rasters.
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

    // Metadados dos bairros (limites geográficos para ImageOverlay): { neighborhoodId: { bounds, center, zoom } }
    this.neighborhoods = new Map();

    // Cache de metadados de rasters: { neighborhoodId: { layerId: bounds } }
    this.rasterMetadata = new Map();

    // Callbacks para eventos de inspeção / clique
    this.onFeatureClickCallbacks = [];
  }

  /**
   * Registra a lista de configurações de camadas e bairros conhecidos
   * @param {Array<Object>} groups Grupos vindos de layers.json
   * @param {Array<Object>} neighborhoods Lista de bairros vinda de layers.json
   */
  registerCatalog(groups, neighborhoods = []) {
    if (groups) {
      groups.forEach(group => {
        group.layers.forEach(layer => {
          this.layerConfigs.set(layer.id, layer);
        });
      });
    }

    if (neighborhoods) {
      neighborhoods.forEach(n => {
        this.neighborhoods.set(n.id, n);
      });
    }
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
   * Obtém os limites geográficos (lat/lon bounds) do bairro atual
   * @returns {Array<Array<number>>} [[latMin, lonMin], [latMax, lonMax]]
   */
  getCurrentBounds() {
    const neighborhood = this.neighborhoods.get(this.currentNeighborhood);
    if (neighborhood && neighborhood.bounds) {
      return neighborhood.bounds;
    }
    // Fallback padrão se não configurado
    return [[-20.3070, -40.2930], [-20.2960, -40.2830]];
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

    geoJsonLayer._currentOpacity = initialOpacity;
    geoJsonLayer._layerConfig = layerConfig;

    return geoJsonLayer;
  }

  /**
   * Obtém metadados de raster para o bairro atual (se disponíveis)
   */
  async getRasterBounds(layerId) {
    if (!this.rasterMetadata.has(this.currentNeighborhood)) {
      try {
        const metaUrl = `data/${this.currentNeighborhood}/raster/metadata.json`;
        const res = await fetch(metaUrl);
        if (res.ok) {
          const meta = await res.json();
          this.rasterMetadata.set(this.currentNeighborhood, meta);
        } else {
          this.rasterMetadata.set(this.currentNeighborhood, {});
        }
      } catch (e) {
        this.rasterMetadata.set(this.currentNeighborhood, {});
      }
    }
    const meta = this.rasterMetadata.get(this.currentNeighborhood) || {};
    return meta[layerId] || null;
  }

  /**
   * Cria uma camada Raster (L.imageOverlay ou L.tileLayer)
   * @param {Object} layerConfig 
   * @returns {Promise<L.Layer>}
   */
  async createRasterLayer(layerConfig) {
    const paneName = layerConfig.pane || (layerConfig.id === "satelite_rgb" ? "baseImagePane" : "rasterOverlayPane");
    const initialOpacity = layerConfig.opacity !== undefined ? layerConfig.opacity : 1.0;
    const resolvedUrl = this.resolveUrl(layerConfig.url);

    // Se for formato de tiles {z}/{x}/{y}
    if (resolvedUrl.includes("{z}") && resolvedUrl.includes("{x}") && resolvedUrl.includes("{y}")) {
      const tileLayer = L.tileLayer(resolvedUrl, {
        pane: paneName,
        opacity: initialOpacity,
        maxZoom: 20,
        errorTileUrl: "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" // GIF transparente
      });
      tileLayer._currentOpacity = initialOpacity;
      tileLayer._layerConfig = layerConfig;
      return tileLayer;
    }

    // Se for imagem estática georreferenciada (L.imageOverlay)
    // Tenta primeiro os limites exatos do raster via metadata.json, senão limites da camada ou do bairro
    const exactBounds = await this.getRasterBounds(layerConfig.id);
    const bounds = exactBounds || layerConfig.bounds || this.getCurrentBounds();
    const imageOverlay = L.imageOverlay(resolvedUrl, bounds, {
      pane: paneName,
      opacity: initialOpacity,
      interactive: false,
      alt: layerConfig.title || "Camada Raster"
    });

    imageOverlay._currentOpacity = initialOpacity;
    imageOverlay._layerConfig = layerConfig;
    return imageOverlay;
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
   * Converte pontos em CircleMarker com raios e cores configuradas.
   * Se for a camada metrica_aptidao, interpola a cor pelo gradiente RdYlGn usando 'indice_vegetacao'.
   */
  createPointMarker(layerConfig, feature, latlng, opacity) {
    const cfgStyle = layerConfig.style || {};
    let radius = cfgStyle.radius || 4.5;
    let color = cfgStyle.color || "#e53e3e";
    let fillColor = cfgStyle.fillColor || color;
    let weight = cfgStyle.weight !== undefined ? cfgStyle.weight : 1.5;
    let fillOpacity = cfgStyle.fillOpacity !== undefined ? cfgStyle.fillOpacity * opacity : 0.85 * opacity;

    // Caso especial: Métrica Espacial com degradê RdYlGn baseado em 'indice_vegetacao'
    if (layerConfig.id === "metrica_aptidao" && feature && feature.properties) {
      const val = feature.properties.indice_vegetacao !== undefined 
        ? feature.properties.indice_vegetacao 
        : (feature.properties.ndvi !== undefined ? feature.properties.ndvi : 0.0);
      
      const dynamicColor = this.getRdYlGnColor(val, -0.5, 0.3);
      fillColor = dynamicColor;
      color = "#1e293b"; // Borda contrastante escura suave
      radius = 5.0;
      weight = 1.2;
      fillOpacity = 0.95 * opacity;
    }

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
   * Interpola cores pelo gradiente RdYlGn (Red -> Yellow -> Green)
   * RdYlGn: #d73027 (vermelho) -> #fee08b (amarelo) -> #1a9850 (verde)
   * @param {number} value Valor de entrada (ex: indice_vegetacao)
   * @param {number} min Limite inferior (padrão -0.5)
   * @param {number} max Limite superior (padrão 0.3)
   * @returns {string} Cor em formato hex ou rgb
   */
  getRdYlGnColor(value, min = -0.5, max = 0.3) {
    if (value === undefined || value === null || isNaN(value)) {
      return "#fee08b"; // Fallback neutro
    }
    
    // Normalizar entre 0 e 1
    const t = Math.max(0, Math.min(1, (value - min) / (max - min)));

    // Paleta RdYlGn interpolada em 5 pontos
    // 0.0: [215, 48, 39]   (#d73027 - vermelho intenso)
    // 0.25: [252, 141, 89]  (#fc8d59 - laranja)
    // 0.5: [254, 224, 139] (#fee08b - amarelo)
    // 0.75: [145, 207, 96] (#91cf60 - verde claro)
    // 1.0: [26, 152, 80]   (#1a9850 - verde escuro)
    const stops = [
      { p: 0.0, r: 215, g: 48, b: 39 },
      { p: 0.25, r: 252, g: 141, b: 89 },
      { p: 0.5, r: 254, g: 224, b: 139 },
      { p: 0.75, r: 145, g: 207, b: 96 },
      { p: 1.0, r: 26, g: 152, b: 80 }
    ];

    let lower = stops[0];
    let upper = stops[stops.length - 1];

    for (let i = 0; i < stops.length - 1; i++) {
      if (t >= stops[i].p && t <= stops[i + 1].p) {
        lower = stops[i];
        upper = stops[i + 1];
        break;
      }
    }

    const range = upper.p - lower.p;
    const factor = range > 0 ? (t - lower.p) / range : 0;

    const r = Math.round(lower.r + factor * (upper.r - lower.r));
    const g = Math.round(lower.g + factor * (upper.g - lower.g));
    const b = Math.round(lower.b + factor * (upper.b - lower.b));

    return `rgb(${r}, ${g}, ${b})`;
  }

  /**
   * Adiciona uma camada ao mapa (vetorial ou raster)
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
      } else if (layerConfig.type === "raster") {
        const rasterLayer = await this.createRasterLayer(layerConfig);
        rasterLayer.addTo(this.map);
        this.activeLayers.set(layerId, rasterLayer);
        return rasterLayer;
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
   * Atualiza a opacidade de uma camada em tempo real (vetorial ou raster)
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
            const childStyle = {
              opacity: opacity,
              fillOpacity: (cfgStyle.fillOpacity !== undefined ? cfgStyle.fillOpacity : 0.85) * opacity
            };
            // Se for metrica_aptidao, manter a cor RdYlGn calculada
            if (config.id === "metrica_aptidao" && child.feature && child.feature.properties) {
              const val = child.feature.properties.indice_vegetacao !== undefined
                ? child.feature.properties.indice_vegetacao
                : (child.feature.properties.ndvi !== undefined ? child.feature.properties.ndvi : 0.0);
              childStyle.fillColor = this.getRdYlGnColor(val, -0.5, 0.3);
              childStyle.color = "#1e293b";
            }
            child.setStyle(childStyle);
          }
        });
      }
    } else if (typeof leafletLayer.setOpacity === "function") {
      // Para L.imageOverlay ou L.tileLayer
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
