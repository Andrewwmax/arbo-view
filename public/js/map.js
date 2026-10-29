/**
 * public/js/map.js — Gerenciador Central da Instância do Leaflet e Panes Cartográficos
 */

export const NEIGHBORHOOD_DEFAULTS = {
	vitoria_ilhadofrade: {
		id: "vitoria_ilhadofrade",
		name: "Vitória — Ilha do Frade",
		center: [-20.3015, -40.28114],
		zoom: 17,
		bounds: [
			[-20.307, -40.293],
			[-20.296, -40.283],
		],
	},
	linhares_shell: {
		id: "linhares_shell",
		name: "Linhares — Shell",
		center: [-19.392, -40.067],
		zoom: 16,
		bounds: [
			[-19.4, -40.075],
			[-19.385, -40.06],
		],
	},
	colatina_saosilvano: {
		id: "colatina_saosilvano",
		name: "Colatina — São Silvano",
		center: [-19.535, -40.63],
		zoom: 16,
		bounds: [
			[-19.542, -40.638],
			[-19.528, -40.622],
		],
	},
	saomateus_litoraneo: {
		id: "saomateus_litoraneo",
		name: "São Mateus — Litorâneo",
		center: [-18.72, -39.86],
		zoom: 16,
		bounds: [
			[-18.728, -39.87],
			[-18.712, -39.85],
		],
	},
};

export class MapManager {
	constructor(containerId = "map") {
		this.containerId = containerId;
		this.map = null;
		this.neighborhoods = { ...NEIGHBORHOOD_DEFAULTS };
		this.currentNeighborhood = this.neighborhoods.vitoria_ilhadofrade;
		this.panes = {};
	}

	/**
	 * Atualiza a tabela de bairros com centros e limites calculados dinamicamente dos limites reais
	 * @param {Object} dynamicBoundsData Objeto no formato { neighborhoodId: { center, bounds, zoom, name } }
	 */
	updateNeighborhoodsData(dynamicBoundsData) {
		if (!dynamicBoundsData) return;
		Object.keys(dynamicBoundsData).forEach((id) => {
			this.neighborhoods[id] = {
				...(this.neighborhoods[id] || {}),
				...dynamicBoundsData[id],
			};
		});
		if (this.currentNeighborhood && this.neighborhoods[this.currentNeighborhood.id]) {
			this.currentNeighborhood = this.neighborhoods[this.currentNeighborhood.id];
		}
	}

	/**
	 * Inicializa o mapa com opções cartográficas e panes ordenados
	 */
	init(neighborhoodId = "vitoria_ilhadofrade") {
		if (typeof L === "undefined") {
			console.error("Leaflet (L) não está disponível no escopo global.");
			return null;
		}

		this.currentNeighborhood = this.neighborhoods[neighborhoodId] || this.neighborhoods.vitoria_ilhadofrade;

		this.map = L.map(this.containerId, {
			center: this.currentNeighborhood.center,
			zoom: this.currentNeighborhood.zoom,
			zoomControl: false, // Controle de zoom customizado/re-posicionado
			attributionControl: false, // Movido para barra inferior
		});

		// Adicionar controle de zoom no topo esquerdo
		L.control.zoom({ position: "topleft" }).addTo(this.map);

		// Configurar escala métrica nativa do Leaflet
		L.control
			.scale({
				position: "bottomleft",
				metric: true,
				imperial: false,
				maxWidth: 150,
			})
			.addTo(this.map);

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
			{ name: "baseImagePane", zIndex: 200 }, // Ortofoto / CBERS-4A RGB Base
			{ name: "rasterOverlayPane", zIndex: 400 }, // MSAVI / NDVI / Rasters analíticos
			{ name: "polygonVectorPane", zIndex: 450 }, // Calçadas / Quadras / Buffers de Exclusão
			{ name: "lineVectorPane", zIndex: 500 }, // Redes Elétricas / Água / Esgoto
			{ name: "markerVectorPane", zIndex: 600 }, // Postes / Covas de plantio recomendadas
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
		// this.baseLayer = L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", {
		this.baseLayer = L.tileLayer(
			"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
			{
				attribution:
					"Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community",
				// Camada cartográfica neutra de referência base
				maxZoom: 20,
				subdomains: "abcd",
				pane: "baseImagePane",
			},
		).addTo(this.map);
	}

	/**
	 * Enquadra a visão do mapa nos limites da área de estudo atual
	 */
	fitCurrentBounds() {
		if (!this.map || !this.currentNeighborhood) return;
		this.map.fitBounds(this.currentNeighborhood.bounds, {
			padding: [20, 20],
			maxZoom: 18,
			animate: true,
		});
	}

	/**
	 * Altera a área de estudo / bairro ativo
	 */
	setNeighborhood(neighborhoodId) {
		if (!this.neighborhoods[neighborhoodId]) {
			console.warn(`Bairro não reconhecido: ${neighborhoodId}`);
			return;
		}
		this.currentNeighborhood = this.neighborhoods[neighborhoodId];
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
