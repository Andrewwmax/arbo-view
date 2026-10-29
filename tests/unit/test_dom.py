"""
tests/unit/test_dom.py — Validação Estrutural do HTML5 e Seletores das 6 Regiões
"""

import os
import re
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@pytest.fixture
def index_html_content():
    path = os.path.join(BASE_DIR, "public", "index.html")
    assert os.path.isfile(path), f"index.html não encontrado em {path}"
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def test_html5_doctype_and_language(index_html_content):
    assert "<!DOCTYPE html>" in index_html_content
    assert '<html lang="pt-BR">' in index_html_content

def test_six_regions_present_in_dom(index_html_content):
    # Região 1: Cabeçalho
    assert 'id="app-header"' in index_html_content
    assert 'id="neighborhood-select"' in index_html_content
    assert 'id="btn-reset-view"' in index_html_content
    assert 'id="btn-presentation-mode"' in index_html_content

    # Região 2: Camadas (Painel Esquerdo)
    assert 'id="panel-layers"' in index_html_content
    assert 'id="layer-tree"' in index_html_content

    # Região 3: Informações Metodológicas (Painel Direito)
    assert 'id="panel-info"' in index_html_content
    assert 'id="info-panel"' in index_html_content

    # Região 4: Mapa Central
    assert 'id="map"' in index_html_content

    # Região 5: Legenda Dinâmica
    assert 'id="legend-container"' in index_html_content

    # Região 6: Barra Inferior
    assert 'id="app-footer"' in index_html_content
    assert 'id="cursor-coordinates"' in index_html_content
    assert 'id="scale-indicator"' in index_html_content
    assert 'id="zoom-level"' in index_html_content
    assert 'id="crs-label"' in index_html_content

def test_css_files_exist():
    styles_path = os.path.join(BASE_DIR, "public", "css", "styles.css")
    pres_path = os.path.join(BASE_DIR, "public", "css", "presentation.css")
    assert os.path.isfile(styles_path), "public/css/styles.css ausente"
    assert os.path.isfile(pres_path), "public/css/presentation.css ausente"
    
    with open(styles_path, "r", encoding="utf-8") as f:
        content = f.read()
        assert "--sidebar-left-width" in content
        assert "--sidebar-right-width" in content
        assert ".app-layout" in content

def test_serve_script_exists():
    serve_path = os.path.join(BASE_DIR, "src", "scripts", "serve.py")
    assert os.path.isfile(serve_path), "src/scripts/serve.py ausente"
    with open(serve_path, "r", encoding="utf-8") as f:
        content = f.read()
        assert "SimpleHTTPRequestHandler" in content
        assert "DEFAULT_PORT" in content

