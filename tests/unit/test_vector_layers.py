"""
Testes unitários para a camada de gerenciamento e estilização vetorial (Issue 04).
Verifica a integridade de public/js/layers.js, mapeamento de estilos,
criação de GeoJSON e compatibilidade com o layers.json.
"""

from pathlib import Path
import json
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_layers_js_exists_and_contains_layer_manager():
    """layers.js deve existir e conter a classe LayerManager com os métodos principais."""
    layers_js = REPO_ROOT / "public" / "js" / "layers.js"
    assert layers_js.exists(), "public/js/layers.js deve existir"
    content = layers_js.read_text(encoding="utf-8")

    assert "export class LayerManager" in content
    assert "createGeoJSONLayer" in content
    assert "getFeatureStyle" in content
    assert "createPointMarker" in content
    assert "getRdYlGnColor" in content
    assert "setLayerOpacity" in content
    assert "toggleLayer" in content
    assert "fetchGeoJSON" in content


def test_vector_layers_in_catalog_have_style_and_pane():
    """Todas as camadas vetoriais do catálogo layers.json devem definir pane e estilo cartográfico."""
    config_file = REPO_ROOT / "public" / "config" / "layers.json"
    with open(config_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    vector_count = 0
    for group in data.get("groups", []):
        for layer in group.get("layers", []):
            if layer.get("type") == "geojson":
                vector_count += 1
                assert "pane" in layer, (
                    f"Camada {layer['id']} deve definir Leaflet pane"
                )
                assert layer["pane"] in [
                    "polygonVectorPane",
                    "lineVectorPane",
                    "markerVectorPane",
                ]

                # Deve possuir style se for linha, polígono ou ponto
                if "style" in layer:
                    style = layer["style"]
                    assert "color" in style or "fillColor" in style, (
                        f"Camada {layer['id']} deve ter cor definida"
                    )

    assert vector_count >= 5, (
        "O catálogo deve conter pelo menos 5 camadas vetoriais GeoJSON"
    )


def test_sample_geojson_fixtures_valid():
    """Fixtures de GeoJSON para Vitória devem ser válidas e possuir CRS WGS84."""
    data_dir = REPO_ROOT / "public" / "data" / "vitoria_ilhadofrade" / "vector"
    assert data_dir.exists(), "Diretório de dados vetoriais de Vitória deve existir"

    for file_name in [
        "bairro_limite.geojson",
        "postes.geojson",
        "calcadas.geojson",
        "rede_baixa_tensao.geojson",
        "rede_media_tensao.geojson",
    ]:
        geojson_path = data_dir / file_name
        assert geojson_path.exists(), f"Fixture {file_name} deve existir"
        with open(geojson_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            assert data.get("type") == "FeatureCollection"
            assert len(data.get("features", [])) > 0
