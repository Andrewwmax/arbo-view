"""
tests/unit/test_catalog.py — Validação Estrutural e de Schemas de layers.json e presets.json
"""

import os
import json
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_layers_json_schema():
    path = os.path.join(BASE_DIR, "src", "config", "layers.json")
    assert os.path.isfile(path), "src/config/layers.json ausente"

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Validar bairros
    assert "neighborhoods" in data
    assert len(data["neighborhoods"]) == 4
    neighborhood_ids = [n["id"] for n in data["neighborhoods"]]
    assert "vitoria_ilhadofrade" in neighborhood_ids
    assert "linhares_shell" in neighborhood_ids
    assert "colatina_saosilvano" in neighborhood_ids
    assert "saomateus_litoraneo" in neighborhood_ids

    for n in data["neighborhoods"]:
        assert "center" in n and len(n["center"]) == 2
        assert "zoom" in n
        assert "bounds" in n and len(n["bounds"]) == 2

    # Validar os 5 grupos metodológicos
    assert "groups" in data
    assert len(data["groups"]) == 5
    group_ids = [g["id"] for g in data["groups"]]
    assert "referencia" in group_ids
    assert "vegetacao" in group_ids
    assert "infraestrutura" in group_ids
    assert "restricoes" in group_ids
    assert "resultados" in group_ids

    # Validar campos de cada camada
    for g in data["groups"]:
        assert len(g["layers"]) > 0
        for l in g["layers"]:
            assert "id" in l
            assert "title" in l
            assert "type" in l
            assert l["type"] in ["raster", "geojson"]
            assert "metadata" in l
            assert "objective" in l["metadata"]
            assert "source" in l["metadata"]
            assert "method" in l["metadata"]


def test_presets_json_schema():
    path = os.path.join(BASE_DIR, "src", "config", "presets.json")
    assert os.path.isfile(path), "src/config/presets.json ausente"

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "presets" in data
    assert len(data["presets"]) == 4

    preset_ids = [p["id"] for p in data["presets"]]
    assert "preset_a" in preset_ids
    assert "preset_b" in preset_ids
    assert "preset_c" in preset_ids
    assert "preset_d" in preset_ids

    for p in data["presets"]:
        assert "button_id" in p
        assert "active_layers" in p
        assert len(p["active_layers"]) > 0


def test_public_config_copies_exist():
    assert os.path.isfile(os.path.join(BASE_DIR, "public", "config", "layers.json"))
    assert os.path.isfile(os.path.join(BASE_DIR, "public", "config", "presets.json"))
