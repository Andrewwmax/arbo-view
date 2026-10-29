#!/usr/bin/env python3
"""
convert_gpkg_to_geojson.py — Conversor Automatizado de GPKG para GeoJSON WGS 84 (EPSG:4326)

Lê os arquivos GeoPackage oficiais do projeto Momentum (infraestrutura manual e outputs de arbo-process),
reprojeta de SIRGAS 2000 UTM 24S (EPSG:31984) para WGS 84 (EPSG:4326),
explode geometrias compostas quando conveniente (MultiPoint -> Point) e
grava os arquivos GeoJSON diretamente na estrutura do arbo-view em:
  public/data/{neighborhood}/vector/{layer_id}.geojson
"""

import sys
import os
import json
from pathlib import Path

try:
    import geopandas as gpd
    import shapely
except ImportError:
    print("[ERRO] geopandas e shapely são necessários para conversão direta.")
    print("Execute com o Python do sistema que possui geopandas:")
    print("  /usr/bin/python3 src/scripts/convert_gpkg_to_geojson.py")
    sys.exit(1)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MOMENTUM_ROOT = REPO_ROOT.parent.parent.parent
PUBLIC_DATA_DIR = REPO_ROOT / "public" / "data"

SOURCES_BY_NEIGHBORHOOD = {
    "vitoria_ilhadofrade": {
        "bairro_limite": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/vitoria/aoi_vitoria.gpkg",
        "calcadas": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/vitoria/Vitória - Calcadas - new melhor op.gpkg",
        "postes": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/vitoria/Vitoria - Postes_reproj_norm_merged_valid.gpkg",
        "fiacao_aerea": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/vitoria/Vitória - Tensão Média - dissolvido_gpkg_reproj_norm_merged_valid.gpkg",
        "pixels_vagos": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/01_Pixels_Vagos/pixels_vagos_vitoria_msavi.gpkg",
        "metrica_aptidao": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/02_Metrica_Espacial/metrica_espacial_vitoria_msavi.gpkg",
        "especies_selecionadas": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/04_Selecao_Especies/especies_selecionadas_vitoria_msavi.gpkg"
    },
    "linhares_shell": {
        "bairro_limite": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/linhares/aoi_linhares.gpkg",
        "calcadas": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/linhares/Linhares Calçada Final.gpkg",
        "postes": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/linhares/Linhares Postes.gpkg",
        "fiacao_aerea": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/linhares/Linhares Primaria.gpkg",
        "pixels_vagos": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/01_Pixels_Vagos/pixels_vagos_linhares_msavi.gpkg",
        "metrica_aptidao": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/02_Metrica_Espacial/metrica_espacial_linhares_msavi.gpkg",
        "especies_selecionadas": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/04_Selecao_Especies/especies_selecionadas_linhares_msavi.gpkg"
    },
    "colatina_saosilvano": {
        "bairro_limite": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/colatina/aoi_colatina.gpkg",
        "calcadas": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/colatina/Colatina - calçadas_gpkg_reproj_norm_merged_valid.gpkg",
        "postes": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/colatina/Colatina - Bairro - Postes_reproj_norm_merged_valid.gpkg",
        "fiacao_aerea": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/colatina/Colatina - Baixa Tensao_reproj_norm_merged_valid.gpkg",
        "pixels_vagos": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/01_Pixels_Vagos/pixels_vagos_colatina_msavi.gpkg",
        "metrica_aptidao": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/02_Metrica_Espacial/metrica_espacial_colatina_msavi.gpkg",
        "especies_selecionadas": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/04_Selecao_Especies/especies_selecionadas_colatina_msavi.gpkg"
    },
    "saomateus_litoraneo": {
        "bairro_limite": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/sao_mateus/aoi_sao_mateus.gpkg",
        "calcadas": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/sao_mateus/São Mateus - Calçada_gpkg_reproj_norm_merged_valid.gpkg",
        "postes": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/sao_mateus/São Mateus - Postes_gpkg_reproj_norm_merged_valid.gpkg",
        "fiacao_aerea": MOMENTUM_ROOT / "03_Dados_e_Bases/01_Vetor_Infraestrutura/sao_mateus/São Mateus - Tensão Média_gpkg_reproj_norm_merged_valid.gpkg",
        "pixels_vagos": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/01_Pixels_Vagos/pixels_vagos_saomateus_msavi.gpkg",
        "metrica_aptidao": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/02_Metrica_Espacial/metrica_espacial_saomateus_msavi.gpkg",
        "especies_selecionadas": MOMENTUM_ROOT / "04_Codigo_e_Processamento/02_Outputs_Produtos/04_Selecao_Especies/especies_selecionadas_saomateus_msavi.gpkg"
    }
}

def convert_single_gpkg(gpkg_path: Path, output_geojson_path: Path, layer_id: str):
    """Lê um GPKG, reprojeta para WGS 84 e salva GeoJSON limpo."""
    if not gpkg_path.exists():
        print(f"  [PULADO] Arquivo de origem não encontrado: {gpkg_path}")
        return False

    try:
        gdf = gpd.read_file(gpkg_path)
        if len(gdf) == 0:
            print(f"  [VAZIO] Nenhuma feição em {gpkg_path.name}")
            return False

        # Explodir se for MultiPoint ou se for feição pontual para que cada ponto seja renderizado individualmente
        geom_type = gdf.geom_type.iloc[0] if len(gdf) > 0 else ""
        if "MultiPoint" in geom_type or layer_id in ["postes", "pixels_vagos", "metrica_aptidao", "especies_selecionadas"]:
            if "Multi" in geom_type:
                gdf = gdf.explode(index_parts=False).reset_index(drop=True)

        # Reprojeção para EPSG:4326 (WGS 84)
        if gdf.crs is None:
            gdf.set_crs(epsg=31984, inplace=True)
        if gdf.crs.to_string() != "EPSG:4326":
            gdf = gdf.to_crs(epsg=4326)

        # Validação geométrica
        gdf = gdf[gdf.geometry.notnull() & gdf.geometry.is_valid]

        # Criar diretório e salvar GeoJSON
        output_geojson_path.parent.mkdir(parents=True, exist_ok=True)
        gdf.to_file(output_geojson_path, driver="GeoJSON")
        print(f"  ✓ {layer_id}: {len(gdf)} feições exportadas -> {output_geojson_path.name}")
        return True
    except Exception as e:
        print(f"  [ERRO] Falha ao converter {gpkg_path.name}: {e}")
        return False

def run_conversion():
    """Itera sobre todas as fontes mapeadas e realiza a conversão."""
    print("=" * 70)
    print("🔄 Conversão Automática de GPKG para GeoJSON WGS 84 (arbo-view)")
    print("=" * 70)

    total_converted = 0
    for neighborhood, layers in SOURCES_BY_NEIGHBORHOOD.items():
        print(f"\n📍 Processando Bairro: {neighborhood}")
        dest_vector_dir = PUBLIC_DATA_DIR / neighborhood / "vector"

        for layer_id, gpkg_file in layers.items():
            filename_map = {
                "bairro_limite": "bairro_limite.geojson",
                "calcadas": "calcadas.geojson",
                "postes": "postes.geojson",
                "fiacao_aerea": "rede_eletrica.geojson",
                "pixels_vagos": "pixels_vagos.geojson",
                "metrica_aptidao": "metrica_aptidao.geojson",
                "especies_selecionadas": "especies_selecionadas.geojson"
            }
            target_name = filename_map.get(layer_id, f"{layer_id}.geojson")
            out_path = dest_vector_dir / target_name
            if convert_single_gpkg(gpkg_file, out_path, layer_id):
                total_converted += 1

    print("\n" + "=" * 70)
    print(f"✅ Conversão finalizada! Total de {total_converted} camadas GeoJSON geradas/atualizadas.")
    print("=" * 70)

if __name__ == "__main__":
    run_conversion()
