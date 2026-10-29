"""
tests/unit/test_layers.py — Validação Lógica de Módulos Cartográficos (map.js e controls.js)
"""

import os
import re
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_map_js_exists_and_defines_panes_and_neighborhoods():
    map_js_path = os.path.join(BASE_DIR, "public", "js", "map.js")
    assert os.path.isfile(map_js_path), "public/js/map.js ausente"

    with open(map_js_path, "r", encoding="utf-8") as f:
        content = f.read()

        # Verificar classes e métodos principais
        assert "export class MapManager" in content
        assert "setupPanes()" in content
        assert "fitCurrentBounds()" in content
        assert "setNeighborhood(" in content

        # Verificar os 4 bairros da monografia
        assert "vitoria_ilhadofrade" in content
        assert "linhares_shell" in content
        assert "colatina_saosilvano" in content
        assert "saomateus_litoraneo" in content

        # Verificar os Leaflet Panes essenciais com z-index crescente
        assert "baseImagePane" in content
        assert "rasterOverlayPane" in content
        assert "polygonVectorPane" in content
        assert "lineVectorPane" in content
        assert "markerVectorPane" in content


def test_controls_js_exists_and_tracks_coords():
    controls_js_path = os.path.join(BASE_DIR, "public", "js", "controls.js")
    assert os.path.isfile(controls_js_path), "public/js/controls.js ausente"

    with open(controls_js_path, "r", encoding="utf-8") as f:
        content = f.read()

        assert "export class ControlsManager" in content
        assert "bindCursorCoordinates()" in content
        assert "bindZoomTracker()" in content
        assert "cursor-coordinates" in content
        assert "zoom-level" in content
        assert "scale-indicator" in content


def test_app_js_imports_map_and_controls():
    app_js_path = os.path.join(BASE_DIR, "public", "js", "app.js")
    assert os.path.isfile(app_js_path), "public/js/app.js ausente"

    with open(app_js_path, "r", encoding="utf-8") as f:
        content = f.read()

        assert 'import { MapManager } from "./map.js"' in content
        assert 'import { ControlsManager } from "./controls.js"' in content
        assert "invalidateSize()" in content
