"""
Testes unitários para Legenda Dinâmica e Inspetor de Atributos (Issue 07).
Verifica a presença das classes LegendManager e FeatureInspector,
geração de gradientes CSS, classes de classificação do MEp e formatação de popups.
"""

from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def test_legend_js_exists_and_implements_methods():
    """legend.js deve existir e conter suporte a faixas do MEp, gradientes e símbolos vetoriais."""
    legend_js = REPO_ROOT / "public" / "js" / "legend.js"
    assert legend_js.exists(), "public/js/legend.js deve existir"
    content = legend_js.read_text(encoding="utf-8")

    assert "export class LegendManager" in content
    assert "createMepLegend" in content
    assert "createContinuousLegend" in content
    assert "createVectorSymbolLegend" in content
    assert "Inapto (0)" in content
    assert "Baixa Aptidão" in content
    assert "Moderada Aptidão" in content
    assert "Alta Aptidão" in content


def test_inspect_js_exists_and_formats_popups():
    """inspect.js deve existir e formatar popups para calçadas, postes e espécies recomendadas."""
    inspect_js = REPO_ROOT / "public" / "js" / "inspect.js"
    assert inspect_js.exists(), "public/js/inspect.js deve existir"
    content = inspect_js.read_text(encoding="utf-8")

    assert "export class FeatureInspector" in content
    assert "formatPopupContent" in content
    assert "Acessível (≥ 1,5m)" in content
    assert "Pontuação MEp" in content
    assert "Espécies Nativas Recomendadas" in content
