/**
 * js/app.js — Ponto de Entrada da Aplicação arbo-view
 */

console.log("🌿 arbo-view inicializado com sucesso.");

document.addEventListener("DOMContentLoaded", () => {
  const neighborhoodSelect = document.getElementById("neighborhood-select");
  const btnReset = document.getElementById("btn-reset-view");
  const btnPresent = document.getElementById("btn-presentation-mode");
  const btnExitPresent = document.getElementById("btn-exit-presentation");
  const btnToggleLeft = document.getElementById("btn-toggle-left-sidebar");
  const btnToggleRight = document.getElementById("btn-toggle-right-sidebar");
  const panelLeft = document.getElementById("panel-layers");
  const panelRight = document.getElementById("panel-info");

  // Alternância de painéis laterais
  if (btnToggleLeft && panelLeft) {
    btnToggleLeft.addEventListener("click", () => {
      panelLeft.classList.toggle("collapsed");
    });
  }

  if (btnToggleRight && panelRight) {
    btnToggleRight.addEventListener("click", () => {
      panelRight.classList.toggle("collapsed");
    });
  }

  // Alternância do Modo de Apresentação
  if (btnPresent) {
    btnPresent.addEventListener("click", () => {
      document.body.classList.add("presentation-mode");
    });
  }

  if (btnExitPresent) {
    btnExitPresent.addEventListener("click", () => {
      document.body.classList.remove("presentation-mode");
    });
  }

  // Tecla Escape para sair da apresentação
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && document.body.classList.contains("presentation-mode")) {
      document.body.classList.remove("presentation-mode");
    }
  });
});
