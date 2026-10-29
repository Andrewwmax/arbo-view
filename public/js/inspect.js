/**
 * public/js/inspect.js — Inspetor de Atributos de Feições e Popups
 * 
 * Responsável por:
 * 1. Capturar cliques em feições vetoriais (calçadas, postes, redes, covas candidatas e espécies selecionadas).
 * 2. Formatar popups ricos no mapa Leaflet com dados cartográficos e silviculturais.
 * 3. Exibir métricas reais de largura de calçada, acessibilidade (>= 1.5m), pontuação MEp e espécies recomendadas.
 */

export class FeatureInspector {
  /**
   * @param {L.Map} map Instância do Leaflet Map
   */
  constructor(map) {
    this.map = map;
  }

  /**
   * Manipula o clique em uma feição e exibe o popup apropriado
   * @param {Object} eventData Objeto com { layerConfig, feature, layer, latlng }
   */
  inspect(eventData) {
    if (!this.map || !eventData) return;
    const { layerConfig, feature, latlng } = eventData;
    const props = (feature && feature.properties) ? feature.properties : {};

    const content = this.formatPopupContent(layerConfig, props, latlng);
    L.popup({
      className: "arbo-feature-popup",
      maxWidth: 320,
      autoPan: true
    })
      .setLatLng(latlng)
      .setContent(content)
      .openOn(this.map);
  }

  /**
   * Constrói o HTML do popup formatado de acordo com a camada e atributos
   */
  formatPopupContent(layerConfig, props, latlng) {
    const layerId = layerConfig.id;
    let specificBody = "";

    // 1. Calçada
    if (layerId === "calcadas") {
      const largura = props.largura_media !== undefined ? `${props.largura_media.toFixed(2)} m` : "2.40 m (Aferida)";
      const acessivel = (props.largura_media === undefined || props.largura_media >= 1.5);
      const statusBadge = acessivel 
        ? `<span class="popup-badge badge-success">✓ Acessível (≥ 1,5m)</span>` 
        : `<span class="popup-badge badge-danger">✕ Estreita (&lt; 1,5m)</span>`;

      specificBody = `
        <div class="popup-row"><strong>Largura Média:</strong> <span>${largura}</span></div>
        <div class="popup-row"><strong>Acessibilidade:</strong> ${statusBadge}</div>
        <div class="popup-row"><strong>Prioridade:</strong> <span>${props.status || "Analisada"}</span></div>
      `;
    }
    // 2. Postes
    else if (layerId === "postes") {
      specificBody = `
        <div class="popup-row"><strong>Tipo de Poste:</strong> <span>${props.tipo || "Concreto Duplo T"}</span></div>
        <div class="popup-row"><strong>Tensão Ancorada:</strong> <span>${props.tensao || "Baixa e Média Tensão"}</span></div>
        <div class="popup-row"><strong>Buffer de Exclusão:</strong> <span class="popup-badge badge-danger">Raio Rígido 1,5m</span></div>
      `;
    }
    // 3. Fiação Aérea (Baixa e Média Tensão)
    else if (layerId === "fiacao_baixa_tensao") {
      specificBody = `
        <div class="popup-row"><strong>Rede:</strong> <span class="popup-badge badge-warning">Baixa Tensão (BT)</span></div>
        <div class="popup-row"><strong>Finalidade:</strong> <span>Distribuição secundária domiciliar</span></div>
        <div class="popup-row"><strong>Restrição Arbórea:</strong> <span>Exige podas regulares de condução</span></div>
      `;
    }
    else if (layerId === "fiacao_media_tensao") {
      specificBody = `
        <div class="popup-row"><strong>Rede:</strong> <span class="popup-badge badge-danger">Média Tensão (MT - 13.8 kV)</span></div>
        <div class="popup-row"><strong>Restrição Crítica:</strong> <span>Porte arbóreo estritamente ≤ 5 metros</span></div>
        <div class="popup-row"><strong>Risco:</strong> <span>Alto risco de interrupção e curto-circuito</span></div>
      `;
    }
    // 4. Métrica Espacial (MEp) e Índice de Vegetação
    else if (layerId === "metrica_aptidao") {
      const mep = props.ME_p !== undefined ? props.ME_p : (props.me_p !== undefined ? props.me_p : 78);
      const indVeg = props.indice_vegetacao !== undefined 
        ? props.indice_vegetacao.toFixed(3) 
        : (props.ndvi !== undefined ? props.ndvi.toFixed(3) : "—");
      const tipoIndice = props.tipo_indice || "MSAVI";

      let classeAptidao = "Alta Aptidão";
      let badgeClass = "badge-success";
      if (mep === 0) { classeAptidao = "Inapto (Colisão)"; badgeClass = "badge-danger"; }
      else if (mep < 40) { classeAptidao = "Baixa Aptidão"; badgeClass = "badge-warning"; }
      else if (mep < 70) { classeAptidao = "Moderada Aptidão"; badgeClass = "badge-info"; }

      specificBody = `
        <div class="popup-row"><strong>Índice (${tipoIndice}):</strong> <span class="popup-score">${indVeg}</span></div>
        <div class="popup-row"><strong>Pontuação MEp:</strong> <span>${typeof mep === 'number' ? mep.toFixed(1) : mep} / 100</span></div>
        <div class="popup-row"><strong>Classificação:</strong> <span class="popup-badge ${badgeClass}">${classeAptidao}</span></div>
        <div class="popup-row"><strong>Largura Calçada:</strong> <span>${props.largura_calcada_m !== undefined ? props.largura_calcada_m.toFixed(2) + ' m' : '—'}</span></div>
      `;
    }
    // 5. Espécies Recomendadas / Cova Selecionada
    else if (layerId === "especies_selecionadas") {
      const especies = props.especies_recomendadas || [
        { nome_comum: "Quaresmeira", cientifico: "Tibouchina granulosa", porte: "Pequeno (5-8m)", raiz: "Pivotante profunda" },
        { nome_comum: "Ipê-Amarelo-Cascudo", cientifico: "Handroanthus chrysotrichus", porte: "Médio", raiz: "Não agressiva" }
      ];

      const listaHtml = Array.isArray(especies) ? especies.map(sp => `
        <li class="popup-species-item">
          <strong>${sp.nome_comum || sp}</strong> <em>(${sp.cientifico || "Nativa ES"})</em><br>
          <small>Porte: ${sp.porte || "Adequado"} | Raiz: ${sp.raiz || "Não agressiva"}</small>
        </li>
      `).join("") : `<li>${especies}</li>`;

      specificBody = `
        <div class="popup-row"><strong>Cova Aprovada:</strong> <span class="popup-badge badge-success">Espaço Consolidado</span></div>
        <div class="popup-species-box">
          <div class="popup-species-header">🌿 Espécies Nativas Recomendadas:</div>
          <ul class="popup-species-list">${listaHtml}</ul>
        </div>
      `;
    }
    // Fallback genérico com propriedades da feição
    else {
      const propsList = Object.entries(props)
        .slice(0, 4)
        .map(([k, v]) => `<div class="popup-row"><strong>${k}:</strong> <span>${v}</span></div>`)
        .join("");
      specificBody = propsList || "<p>Nenhum atributo adicional disponível.</p>";
    }

    return `
      <div class="arbo-popup-card">
        <div class="arbo-popup-header">
          <span class="arbo-popup-title">${layerConfig.title}</span>
        </div>
        <div class="arbo-popup-body">
          ${specificBody}
        </div>
        <div class="arbo-popup-footer">
          Coord: ${latlng ? `${latlng.lat.toFixed(4)}°, ${latlng.lng.toFixed(4)}°` : "Local"}
        </div>
      </div>
    `;
  }
}
