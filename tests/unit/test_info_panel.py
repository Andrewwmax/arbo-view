"""
Testes unitários para o painel de informações metodológicas (Issue 06).
Verifica a presença da classe InfoPanelManager, renderização de cards,
inclusão dos 5 atributos científicos e destaque da fórmula do MSAVI.
"""

from pathlib import Path
import json
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_info_js_exists_and_implements_panel():
    """info.js deve existir e conter a classe InfoPanelManager com os métodos necessários."""
    info_js = REPO_ROOT / "public" / "js" / "info.js"
    assert info_js.exists(), "public/js/info.js deve existir"
    content = info_js.read_text(encoding="utf-8")

    assert "export class InfoPanelManager" in content
    assert "renderEmptyState" in content
    assert "renderLayerInfo" in content
    assert "formatMethod" in content
    assert "Qi et al." in content


def test_layers_catalog_contains_methodological_fields_for_msavi():
    """layers.json deve conter os campos objective, source, method, interpretation e citação Qi et al. 1994 no MSAVI."""
    config_file = REPO_ROOT / "public" / "config" / "layers.json"
    with open(config_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    msavi_layer = None
    for group in data.get("groups", []):
        for layer in group.get("layers", []):
            if layer.get("id") == "msavi_raster":
                msavi_layer = layer
                break

    assert msavi_layer is not None, "Camada msavi_raster deve existir no catálogo"
    metadata = msavi_layer.get("metadata", {})
    assert "objective" in metadata
    assert "source" in metadata
    assert "method" in metadata
    assert "interpretation" in metadata
    assert "Qi et al., 1994" in metadata["method"]
    assert "MSAVI" in metadata["method"]
