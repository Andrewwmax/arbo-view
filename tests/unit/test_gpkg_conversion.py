"""
Testes unitários para o script de conversão de GPKG para GeoJSON e integração com serve.py.
"""

from pathlib import Path
import json
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_convert_script_exists():
    """O script convert_gpkg_to_geojson.py deve existir e conter as rotinas de conversão."""
    script_path = REPO_ROOT / "src" / "scripts" / "convert_gpkg_to_geojson.py"
    assert script_path.exists(), "src/scripts/convert_gpkg_to_geojson.py deve existir"
    content = script_path.read_text(encoding="utf-8")
    assert "find_latest_output_dir" in content
    assert "INPUT_BASE_DIR" in content
    assert "convert_single_gpkg" in content
    assert "EPSG:4326" in content


def test_all_4_neighborhoods_have_converted_vector_layers():
    """Cada um dos 4 bairros deve ter camadas GeoJSON convertidas e válidas."""
    data_dir = REPO_ROOT / "public" / "data"
    neighborhoods = [
        "vitoria_ilhadofrade",
        "linhares_shell",
        "colatina_saosilvano",
        "saomateus_litoraneo",
    ]

    for n in neighborhoods:
        vec_dir = data_dir / n / "vector"
        assert vec_dir.exists(), f"Diretório {vec_dir} deve existir"

        # Pelo menos limite e pixels_vagos / especies devem existir
        limite = vec_dir / "bairro_limite.geojson"
        assert limite.exists(), f"Limite de {n} deve existir"

        with open(limite, "r", encoding="utf-8") as f:
            data = json.load(f)
            assert data.get("type") == "FeatureCollection"
            assert len(data.get("features", [])) > 0


def test_serve_py_has_gpkg_conversion_endpoint():
    """serve.py deve implementar o endpoint /api/convert-gpkg e ensure_gpkg_converted."""
    serve_py = REPO_ROOT / "src" / "scripts" / "serve.py"
    content = serve_py.read_text(encoding="utf-8")
    assert "/api/convert-gpkg" in content
    assert "ensure_gpkg_converted" in content
