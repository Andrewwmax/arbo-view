/**
 * public/js/presets.js — Gerenciador de Presets Metodológicos em Lote
 */

export class PresetsManager {
  constructor(presetsUrl = "config/presets.json") {
    this.presetsUrl = presetsUrl;
    this.presetsData = null;
    this.onApplyCallback = null;
  }

  async load() {
    try {
      const response = await fetch(this.presetsUrl);
      if (!response.ok) {
        throw new Error(`Falha HTTP ${response.status} ao carregar presets`);
      }
      this.presetsData = await response.json();
      return this.presetsData;
    } catch (error) {
      console.warn("Aviso ao carregar presets:", error);
      return null;
    }
  }

  init(onApply) {
    this.onApplyCallback = onApply;
    if (!this.presetsData || !this.presetsData.presets) return;

    this.presetsData.presets.forEach((preset) => {
      const btn = document.getElementById(preset.button_id);
      if (btn) {
        btn.addEventListener("click", () => {
          this.applyPreset(preset);
        });
      }
    });
  }

  applyPreset(preset) {
    // Destacar botão ativo no cabeçalho
    document.querySelectorAll(".btn-preset").forEach(b => b.classList.remove("active"));
    const activeBtn = document.getElementById(preset.button_id);
    if (activeBtn) {
      activeBtn.classList.add("active");
    }

    if (this.onApplyCallback) {
      this.onApplyCallback(preset.active_layers, preset);
    }
  }
}
