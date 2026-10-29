#!/usr/bin/env python3
"""
convert_gpkg_to_geojson.py — Conversor e Sincronizador de Vetores (GPKG -> GeoJSON) e Rasters (TIF -> PNG)

1. Vetores:
   - Inputs: 03_Dados_e_Bases/{neighborhood}
     - Limite de Bairro (bairro_real.gpkg / aoi)
     - Calçadas (calcada_real.gpkg)
     - Postes (postes_real.gpkg)
     - Fiação: Baixa Tensão (baixa_tensao.gpkg) e Média Tensão (media_tensao.gpkg) SEPARADAS
   - Outputs: Outputs/<timestamp>_{neighborhood}/ (último gerado ordenado cronologicamente)
     - Pixels Vagos
     - Métrica Espacial (MEp)
     - Espécies Selecionadas
   - Exporta para: public/data/{neighborhood}/vector/

2. Rasters:
   - Sincroniza e converte TIFs (MSAVI, Prioridade Térmica, RGB) para PNG georreferenciado
     em public/data/{neighborhood}/raster/ (cbers_rgb.png, msavi.png, prioridade.png).
"""

import sys
import os
import json
from pathlib import Path
import numpy as np

try:
    import geopandas as gpd
    import shapely
except ImportError:
    print("[ERRO] geopandas e shapely são necessários para a conversão de vetores.")
    print("Execute com: /usr/bin/python3 src/scripts/convert_gpkg_to_geojson.py")
    sys.exit(1)

try:
    import rasterio
    from PIL import Image
    import matplotlib.cm as cm
    RASTER_SUPPORT = True
except ImportError:
    RASTER_SUPPORT = False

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

    # 1. Limite Territorial
    sources["bairro_limite"] = find_first_existing([
        in_dir / "bairro/bairro_real.gpkg",
        in_dir / "aoi" / f"aoi_{short_name}.gpkg",
        in_dir / "aoi" / f"aoi_sao_mateus.gpkg",
        in_dir / f"aoi_{short_name}.gpkg",
        in_dir / "bairro" / f"{short_name.capitalize()} Bairro.gpkg"
    ])

    # 2. Calçadas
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

    # 4. Fiação Aérea: Baixa Tensão e Média Tensão SEPARADAS
    sources["fiacao_baixa_tensao"] = find_first_existing([
        in_dir / "fiacao/baixa_tensao.gpkg",
        in_dir / "fiacao/Linhares - Eletrica Secundaria.gpkg",
        in_dir / "fiacao/São Mateus - Tensão Baixa_gpkg_reproj_norm_merged_valid.gpkg",
        in_dir / "fiacao/Vitória - Tensão Baixa - dissolvido_gpkg_reproj_norm_merged_valid.gpkg",
        in_dir / "Colatina - Baixa Tensao_reproj_norm_merged_valid.gpkg"
    ])

    sources["fiacao_media_tensao"] = find_first_existing([
        in_dir / "fiacao/media_tensao.gpkg",
        in_dir / "fiacao/Linhares Primaria.gpkg",
        in_dir / "fiacao/São Mateus - Tensão Média_gpkg_reproj_norm_merged_valid.gpkg",
        in_dir / "fiacao/Vitória - Tensão Média - dissolvido_gpkg_reproj_norm_merged_valid.gpkg",
        in_dir / "São Mateus - Tensão Média_gpkg_reproj_norm_merged_valid.gpkg"
    ])

    # 5. Outputs mais recentes
    if latest_out:
        pv_list = list(latest_out.glob("01_Pixels_Vagos/pixels_vagos_*.gpkg"))
        sources["pixels_vagos"] = pv_list[0] if pv_list else None

        me_list = list(latest_out.glob("02_Metrica_Espacial/metrica_espacial_*.gpkg"))
        sources["metrica_aptidao"] = me_list[0] if me_list else None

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

        geom_type = gdf.geom_type.iloc[0] if len(gdf) > 0 else ""
        if "MultiPoint" in geom_type or layer_id in ["postes", "pixels_vagos", "metrica_aptidao", "especies_selecionadas"]:
            if "Multi" in geom_type:
                gdf = gdf.explode(index_parts=False).reset_index(drop=True)

        if gdf.crs is None:
            gdf.set_crs(epsg=31984, inplace=True)
        if gdf.crs.to_string() != "EPSG:4326":
            gdf = gdf.to_crs(epsg=4326)

        gdf = gdf[gdf.geometry.notnull() & gdf.geometry.is_valid]

        output_geojson_path.parent.mkdir(parents=True, exist_ok=True)
        gdf.to_file(output_geojson_path, driver="GeoJSON")
        print(f"  ✓ {layer_id}: {len(gdf)} feições [{gpkg_path.name}] -> {output_geojson_path.name}")
        return True
    except Exception as e:
        print(f"  [ERRO] Falha ao converter {gpkg_path.name}: {e}")
        return False

def convert_geotiff_to_png(tif_path: Path, output_png_path: Path, colormap_name: str = "viridis", is_rgb: bool = False):
    """Converte um GeoTIFF em PNG otimizado com transparência para o arbo-view."""
    if not RASTER_SUPPORT or not tif_path or not tif_path.exists():
        return False

    try:
        output_png_path.parent.mkdir(parents=True, exist_ok=True)
        with rasterio.open(tif_path) as src:
            if is_rgb or src.count >= 3:
                # Composição RGB colorida
                r = src.read(1)
                g = src.read(2)
                b = src.read(3)
                alpha = np.where((r == 0) & (g == 0) & (b == 0), 0, 255).astype(np.uint8)
                
                # Normalização linear 2%-98%
                def norm_band(band):
                    valid = band[band > 0]
                    if len(valid) == 0: return np.zeros_like(band, dtype=np.uint8)
                    p2, p98 = np.percentile(valid, 2), np.percentile(valid, 98)
                    scaled = np.clip((band - p2) / (p98 - p2 + 1e-6), 0, 1)
                    return (scaled * 255).astype(np.uint8)

                rgba = np.dstack([norm_band(r), norm_band(g), norm_band(b), alpha])
                img = Image.fromarray(rgba, mode="RGBA")
                img.save(output_png_path)
            else:
                # Índice de banda única (MSAVI / Prioridade)
                data = src.read(1)
                nodata = src.nodata
                mask = (data == nodata) | np.isnan(data) if nodata is not None else np.isnan(data)
                
                valid = data[~mask]
                if len(valid) == 0:
                    return False
                
                vmin, vmax = np.percentile(valid, 2), np.percentile(valid, 98)
                norm = np.clip((data - vmin) / (vmax - vmin + 1e-6), 0, 1)
                
                cmap = cm.get_cmap(colormap_name)
                colored = cmap(norm)
                colored[mask, 3] = 0.0 # Transparência total onde não houver dado
                
                uint8_img = (colored * 255).astype(np.uint8)
                img = Image.fromarray(uint8_img, mode="RGBA")
                img.save(output_png_path)

        print(f"  ✓ Raster exportado: {tif_path.name} -> {output_png_path.name}")
        return True
    except Exception as e:
        print(f"  [ERRO RASTER] Falha ao converter {tif_path.name}: {e}")
        return False

def sync_rasters(neighborhood: str):
    """Sincroniza e converte os rasters de cada bairro (RGB e MSAVI)."""
    target_raster_dir = PUBLIC_DATA_DIR / neighborhood / "raster"
    target_raster_dir.mkdir(parents=True, exist_ok=True)
    latest_out = find_latest_output_dir(neighborhood)
    in_dir = INPUT_BASE_DIR / neighborhood

    # 1. MSAVI (procura primeiro em data/{neighborhood}/raster/*.tif, depois em Outputs/ e 03_Dados_e_Bases)
    msavi_tif = find_first_existing([
        target_raster_dir / f"COL_PAN_CBERS_4A_WPM_20260611_196_138_L4_MSAVI.tif",
        target_raster_dir / "msavi_mascarado_colatina_saosilvano.tif",
        latest_out / "01_Pixels_Vagos" / f"msavi_mascarado_{neighborhood}.tif" if latest_out else None,
        in_dir / f"{neighborhood[:3].upper()}_PAN_CBERS_4A_WPM_20260207_195_136_L4_MSAVI.tif"
    ])
    
    # Se não encontrou específico, tentar glob
    if not msavi_tif:
        tifs = list(target_raster_dir.glob("*MSAVI*.tif")) or list(target_raster_dir.glob("*msavi*.tif"))
        if tifs: msavi_tif = tifs[0]

    if msavi_tif:
        convert_geotiff_to_png(msavi_tif, target_raster_dir / "msavi.png", colormap_name="YlGn")

    # 2. Imagem de Satélite RGB / Pancromática
    rgb_tif = find_first_existing([
        in_dir / "raster" / "COL_PAN_CBERS_4A_WPM_20260611_196_138_L4.tif",
        in_dir / f"VIX_PAN_CBERS_4A_WPM_20240502_195_139_L4.tif",
        in_dir / f"LIN_PAN_CBERS_4A_WPM_20240502_195_137_L4.tif",
        in_dir / f"SM_PAN_CBERS_4A_WPM_20240502_195_137_L4.tif"
    ])
    if rgb_tif:
        convert_geotiff_to_png(rgb_tif, target_raster_dir / "cbers_rgb.png", colormap_name="gray", is_rgb=False)

def run_conversion():
    """Itera sobre todos os bairros e realiza a conversão de vetores e rasters."""
    print("=" * 72)
    print("🔄 Sincronização Automática: GPKGs (Vetores) e TIFs (Rasters) -> arbo-view")
    print(f"📁 Diretório de Inputs: {INPUT_BASE_DIR.relative_to(MOMENTUM_ROOT)}")
    print(f"📁 Diretório de Outputs: {OUTPUT_BASE_DIR.relative_to(MOMENTUM_ROOT)}")
    print("=" * 72)

    total_vector_converted = 0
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
            "fiacao_baixa_tensao": "rede_baixa_tensao.geojson",
            "fiacao_media_tensao": "rede_media_tensao.geojson",
            "pixels_vagos": "pixels_vagos.geojson",
            "metrica_aptidao": "metrica_aptidao.geojson",
            "especies_selecionadas": "especies_selecionadas.geojson"
        }

        for layer_id, gpkg_file in sources.items():
            target_name = filename_map.get(layer_id, f"{layer_id}.geojson")
            out_path = dest_vector_dir / target_name
            if gpkg_file:
                if convert_single_gpkg(gpkg_file, out_path, layer_id):
                    total_vector_converted += 1
            else:
                print(f"  [PULADO] Nenhuma fonte GPKG disponível para '{layer_id}'")

        # Sincronizar também os rasters do bairro
        sync_rasters(neighborhood)

    print("\n" + "=" * 72)
    print(f"✅ Sincronização concluída com sucesso! Total de {total_vector_converted} camadas vetoriais e rasters atualizados.")
    print("=" * 72)

if __name__ == "__main__":
    run_conversion()
