"""
Testes unitários para a camada de gerenciamento e renderização de Rasters (Issue 05).
Verifica a fábrica de camadas raster em public/js/layers.js, mapeamento de panes,
suporte a L.imageOverlay, L.tileLayer, controle de opacidade e bounds.
"""

from pathlib import Path
import json
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_layer_manager_supports_raster():
    """layers.js deve conter createRasterLayer e suporte a tipos raster com imageOverlay e tileLayer."""
    layers_js = REPO_ROOT / "public" / "js" / "layers.js"
    assert layers_js.exists()
    content = layers_js.read_text(encoding="utf-8")

    assert "createRasterLayer" in content
    assert "L.imageOverlay" in content
    assert "L.tileLayer" in content
    assert "getCurrentBounds" in content
    assert "baseImagePane" in content
    assert "rasterOverlayPane" in content


def test_raster_layers_defined_in_catalog():
    """layers.json deve definir camadas raster com panes corretos e metadados."""
    config_file = REPO_ROOT / "public" / "config" / "layers.json"
    with open(config_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    raster_count = 0
    for group in data.get("groups", []):
        for layer in group.get("layers", []):
            if layer.get("type") == "raster":
                raster_count += 1
                assert layer["pane"] in ["baseImagePane", "rasterOverlayPane"], (
                    f"Pane inválido para raster: {layer['pane']}"
                )
                assert "url" in layer
                assert "opacity" in layer
                assert "metadata" in layer

    assert raster_count >= 2, (
        "Catálogo deve ter ao menos 2 camadas raster (satélite e msavi)"
    )


def test_raster_fixtures_exist():
    """As imagens PNG de fixture para teste de raster em Vitória devem existir."""
    raster_dir = REPO_ROOT / "public" / "data" / "vitoria_ilhadofrade" / "raster"
    assert raster_dir.exists()
    assert (raster_dir / "cbers_rgb.png").exists()
    assert (raster_dir / "msavi.png").exists()
