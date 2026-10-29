#!/usr/bin/env python3
"""
convert_gpkg_to_geojson.py — Conversor Automatizado de GPKG para GeoJSON WGS 84 (EPSG:4326)

Fontes:
1. Inputs: 03_Dados_e_Bases/{neighborhood} (camadas de infraestrutura: calçadas, postes, rede elétrica, limites)
2. Outputs: Outputs/ (sempre a pasta mais recente de cada bairro ordenada pelo prefixo de timestamp)
   (camadas de processamento: pixels vagos, métrica espacial MEp, matriz de decisão e espécies selecionadas)

Exporta para: public/data/{neighborhood}/vector/{layer_id}.geojson
"""

import sys
import os
import json
from pathlib import Path

try:
    import geopandas as gpd
    import shapely
except ImportError:
    print("[ERRO] geopandas e shapely são necessários para a conversão.")
    print("Execute com o Python do sistema que possui geopandas:")
    print("  /usr/bin/python3 src/scripts/convert_gpkg_to_geojson.py")
    sys.exit(1)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MOMENTUM_ROOT = REPO_ROOT.parent.parent.parent
PUBLIC_DATA_DIR = REPO_ROOT / "public" / "data"

INPUT_BASE_DIR = MOMENTUM_ROOT / "03_Dados_e_Bases"
OUTPUT_BASE_DIR = MOMENTUM_ROOT / "Outputs"

NEIGHBORHOODS = [
    "colatina_saosilvano",
    "linhares_shell",
    "saomateus_litoraneo",
    "vitoria_ilhadofrade"
]

def find_latest_output_dir(neighborhood: str) -> Path | None:
    """Encontra a pasta de output mais recente do bairro ordenada por data/prefixo."""
    if not OUTPUT_BASE_DIR.exists():
        return None
    matching_dirs = sorted([
        d for d in OUTPUT_BASE_DIR.iterdir()
        if d.is_dir() and d.name.endswith(neighborhood)
    ])
    if matching_dirs:
        return matching_dirs[-1]
    return None

def find_first_existing(paths: list[Path | None]) -> Path | None:
    """Retorna o primeiro arquivo existente na lista."""
    for p in paths:
        if p and p.exists():
            return p
    return None

def get_layer_sources(neighborhood: str) -> dict[str, Path | None]:
    """Mapeia os caminhos dos arquivos GPKG para cada camada do bairro."""
    in_dir = INPUT_BASE_DIR / neighborhood
    short_name = neighborhood.split("_")[0]
    latest_out = find_latest_output_dir(neighborhood)

    sources = {}

    # 1. Limite Territorial (AOI / Bairro)
    sources["bairro_limite"] = find_first_existing([
        in_dir / "bairro/bairro_real.gpkg",
        in_dir / "aoi" / f"aoi_{short_name}.gpkg",
        in_dir / "aoi" / f"aoi_sao_mateus.gpkg",
        in_dir / f"aoi_{short_name}.gpkg",
        in_dir / "bairro" / f"{short_name.capitalize()} Bairro.gpkg"
    ])

    # 2. Calçadas Analisadas
    sources["calcadas"] = find_first_existing([
        in_dir / "calcada/calcada_real.gpkg",
        latest_out / "01_Pixels_Vagos/largura_poligono_calcada_real.gpkg" if latest_out else None,
        in_dir / "calcada/calcada_real_dissolve.gpkg",
        in_dir / "calcada" / "Vitória - Calcadas - new melhor op.gpkg",
        in_dir / "calcada" / "Linhares Calçada Final.gpkg"
    ])

    # 3. Postes
    sources["postes"] = find_first_existing([
        in_dir / "postes/postes_real.gpkg",
        in_dir / "postes" / f"{short_name.capitalize()} Postes.gpkg",
        in_dir / "Vitoria - Postes_reproj_norm_merged_valid.gpkg",
        in_dir / "Linhares Postes.gpkg"
    ])

    # 4. Fiação Aérea / Rede Elétrica
    sources["fiacao_aerea"] = find_first_existing([
        in_dir / "fiacao/media_tensao.gpkg",
        in_dir / "fiacao/baixa_tensao.gpkg",
        in_dir / "fiacao" / "Linhares Primaria.gpkg",
        in_dir / "Vitória - Tensão Média - dissolvido_gpkg_reproj_norm_merged_valid.gpkg"
    ])

    # 5. Camadas dinâmicas do último Output
    if latest_out:
        # Pixels Vagos
        pv_list = list(latest_out.glob("01_Pixels_Vagos/pixels_vagos_*.gpkg"))
        sources["pixels_vagos"] = pv_list[0] if pv_list else None

        # Métrica Espacial (MEp)
        me_list = list(latest_out.glob("02_Metrica_Espacial/metrica_espacial_*.gpkg"))
        sources["metrica_aptidao"] = me_list[0] if me_list else None

        # Espécies Selecionadas
        es_list = list(latest_out.glob("04_Selecao_Especies/especies_selecionadas_*.gpkg"))
        sources["especies_selecionadas"] = es_list[0] if es_list else None
    else:
        sources["pixels_vagos"] = None
        sources["metrica_aptidao"] = None
        sources["especies_selecionadas"] = None

    return sources

def convert_single_gpkg(gpkg_path: Path, output_geojson_path: Path, layer_id: str) -> bool:
    """Lê um GPKG, reprojeta para WGS 84 e salva GeoJSON limpo."""
    if not gpkg_path or not gpkg_path.exists():
        return False

    try:
        gdf = gpd.read_file(gpkg_path)
        if len(gdf) == 0:
            print(f"  [VAZIO] Nenhuma feição em {gpkg_path.name}")
            return False

        # Explodir se for MultiPoint para que cada ponto seja renderizado individualmente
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

        output_geojson_path.parent.mkdir(parents=True, exist_ok=True)
        gdf.to_file(output_geojson_path, driver="GeoJSON")
        print(f"  ✓ {layer_id}: {len(gdf)} feições [{gpkg_path.name}] -> {output_geojson_path.name}")
        return True
    except Exception as e:
        print(f"  [ERRO] Falha ao converter {gpkg_path.name}: {e}")
        return False

def run_conversion():
    """Itera sobre todos os bairros e realiza a conversão."""
    print("=" * 72)
    print("🔄 Sincronização e Conversão Automática de GPKG para GeoJSON (arbo-view)")
    print(f"📁 Diretório de Inputs: {INPUT_BASE_DIR.relative_to(MOMENTUM_ROOT)}")
    print(f"📁 Diretório de Outputs: {OUTPUT_BASE_DIR.relative_to(MOMENTUM_ROOT)}")
    print("=" * 72)

    total_converted = 0
    for neighborhood in NEIGHBORHOODS:
        latest_out = find_latest_output_dir(neighborhood)
        latest_info = latest_out.name if latest_out else "Nenhum output encontrado"
        print(f"\n📍 Bairro: {neighborhood}")
        print(f"   ⏱️ Último Output: {latest_info}")

        dest_vector_dir = PUBLIC_DATA_DIR / neighborhood / "vector"
        sources = get_layer_sources(neighborhood)

        filename_map = {
            "bairro_limite": "bairro_limite.geojson",
            "calcadas": "calcadas.geojson",
            "postes": "postes.geojson",
            "fiacao_aerea": "rede_eletrica.geojson",
            "pixels_vagos": "pixels_vagos.geojson",
            "metrica_aptidao": "metrica_aptidao.geojson",
            "especies_selecionadas": "especies_selecionadas.geojson"
        }

        for layer_id, gpkg_file in sources.items():
            target_name = filename_map.get(layer_id, f"{layer_id}.geojson")
            out_path = dest_vector_dir / target_name
            if gpkg_file:
                if convert_single_gpkg(gpkg_file, out_path, layer_id):
                    total_converted += 1
            else:
                print(f"  [PULADO] Nenhuma fonte GPKG disponível para '{layer_id}'")

    print("\n" + "=" * 72)
    print(f"✅ Sincronização concluída com sucesso! Total de {total_converted} camadas atualizadas.")
    print("=" * 72)

if __name__ == "__main__":
    run_conversion()
