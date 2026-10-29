#!/usr/bin/env python3
"""
convert_gpkg_to_geojson.py — Conversor e Sincronizador de Vetores (GPKG -> GeoJSON) e Rasters (TIF -> PNG WGS84)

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

2. Rasters & Bounds Dinâmicos:
   - Extrai bounds e centróide reais da camada de limite do bairro (bairro_limite.geojson).
   - Reprojeta e converte TIFs originais para PNG WGS84 mantendo referência cartográfica milimétrica
     e exportando metadados de bounds exatos em public/data/{neighborhood}/raster/metadata.json.
"""

import sys
import os
import json
from pathlib import Path
import numpy as np

try:
    import geopandas as gpd
    import pandas as pd
    import shapely
    import fiona
except ImportError:
    print(
        "[ERRO] geopandas, pandas, shapely e fiona são necessários para a conversão de vetores."
    )
    print("Execute com: /usr/bin/python3 src/scripts/convert_gpkg_to_geojson.py")
    sys.exit(1)

try:
    import rasterio
    from rasterio.warp import calculate_default_transform, reproject, Resampling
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
    "vitoria_ilhadofrade",
]


def find_latest_output_dir(neighborhood: str) -> Path | None:
    """Encontra a pasta de output mais recente do bairro ordenada por data/prefixo."""
    if not OUTPUT_BASE_DIR.exists():
        return None
    matching_dirs = sorted(
        [
            d
            for d in OUTPUT_BASE_DIR.iterdir()
            if d.is_dir() and d.name.endswith(neighborhood)
        ]
    )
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
    sources["bairro_limite"] = find_first_existing(
        [
            in_dir / "bairro/bairro_real.gpkg",
            in_dir / "aoi" / f"aoi_{short_name}.gpkg",
            in_dir / "aoi" / f"aoi_sao_mateus.gpkg",
            in_dir / f"aoi_{short_name}.gpkg",
            in_dir / "bairro" / f"{short_name.capitalize()} Bairro.gpkg",
        ]
    )

    # 2. Calçadas
    sources["calcadas"] = find_first_existing(
        [
            in_dir / "calcada/calcada_real.gpkg",
            latest_out / "01_Pixels_Vagos/largura_poligono_calcada_real.gpkg"
            if latest_out
            else None,
            in_dir / "calcada/calcada_real_dissolve.gpkg",
            in_dir / "calcada" / "Vitória - Calcadas - new melhor op.gpkg",
            in_dir / "calcada" / "Linhares Calçada Final.gpkg",
        ]
    )

    # 3. Postes
    sources["postes"] = find_first_existing(
        [
            in_dir / "postes/postes_real.gpkg",
            in_dir / "postes" / f"{short_name.capitalize()} Postes.gpkg",
            in_dir / "Vitoria - Postes_reproj_norm_merged_valid.gpkg",
            in_dir / "Linhares Postes.gpkg",
        ]
    )

    # 4. Fiação Aérea: Baixa Tensão e Média Tensão SEPARADAS
    sources["fiacao_baixa_tensao"] = find_first_existing(
        [
            in_dir / "fiacao/baixa_tensao.gpkg",
            in_dir / "fiacao/Linhares - Eletrica Secundaria.gpkg",
            in_dir
            / "fiacao/São Mateus - Tensão Baixa_gpkg_reproj_norm_merged_valid.gpkg",
            in_dir
            / "fiacao/Vitória - Tensão Baixa - dissolvido_gpkg_reproj_norm_merged_valid.gpkg",
            in_dir / "Colatina - Baixa Tensao_reproj_norm_merged_valid.gpkg",
        ]
    )

    sources["fiacao_media_tensao"] = find_first_existing(
        [
            in_dir / "fiacao/media_tensao.gpkg",
            in_dir / "fiacao/Linhares Primaria.gpkg",
            in_dir
            / "fiacao/São Mateus - Tensão Média_gpkg_reproj_norm_merged_valid.gpkg",
            in_dir
            / "fiacao/Vitória - Tensão Média - dissolvido_gpkg_reproj_norm_merged_valid.gpkg",
            in_dir / "São Mateus - Tensão Média_gpkg_reproj_norm_merged_valid.gpkg",
        ]
    )

    # 5. Redes Subterrâneas Hidrossanitárias (Água e Esgoto)
    sources["rede_agua"] = find_first_existing(
        [
            in_dir / "agua/agua_real.gpkg",
            in_dir / "agua" / f"{short_name.capitalize()} Agua.gpkg",
            in_dir / f"agua_{short_name}.gpkg",
        ]
    )

    sources["rede_esgoto"] = find_first_existing(
        [
            in_dir / "esgoto/esgoto_real.gpkg",
            in_dir / "esgoto" / f"{short_name.capitalize()} Esgoto.gpkg",
            in_dir / f"esgoto_{short_name}.gpkg",
        ]
    )

    # 6. Outputs mais recentes
    if latest_out:
        pv_list = list(latest_out.glob("01_Pixels_Vagos/pixels_vagos_*.gpkg"))
        sources["pixels_vagos"] = pv_list[0] if pv_list else None

        me_list = list(latest_out.glob("02_Metrica_Espacial/metrica_espacial_*.gpkg"))
        sources["metrica_aptidao"] = me_list[0] if me_list else None

        es_list = list(
            latest_out.glob("04_Selecao_Especies/especies_selecionadas_*.gpkg")
        )
        sources["especies_selecionadas"] = es_list[0] if es_list else None

        md_list = list(latest_out.glob("03_Matriz_Decisao/matriz_decisao_*.gpkg"))
        sources["matriz_decisao"] = md_list[0] if md_list else None
    else:
        sources["pixels_vagos"] = None
        sources["metrica_aptidao"] = None
        sources["especies_selecionadas"] = None
        sources["matriz_decisao"] = None

    return sources


def convert_single_gpkg(
    gpkg_path: Path, output_geojson_path: Path, layer_id: str
) -> bool:
    """Lê um GPKG, reprojeta para WGS 84 e salva GeoJSON limpo."""
    if not gpkg_path or not gpkg_path.exists():
        return False

    try:
        gdf = gpd.read_file(gpkg_path)
        if len(gdf) == 0:
            print(f"  [VAZIO] Nenhuma feição em {gpkg_path.name}")
            return False

        geom_type = gdf.geom_type.iloc[0] if len(gdf) > 0 else ""
        if "MultiPoint" in geom_type or layer_id in [
            "postes",
            "pixels_vagos",
            "metrica_aptidao",
            "especies_selecionadas",
        ]:
            if "Multi" in geom_type:
                gdf = gdf.explode(index_parts=False).reset_index(drop=True)

        if gdf.crs is None:
            gdf.set_crs(epsg=31984, inplace=True)
        if gdf.crs.to_string() != "EPSG:4326":
            gdf = gdf.to_crs(epsg=4326)

        gdf = gdf[gdf.geometry.notnull() & gdf.geometry.is_valid]

        output_geojson_path.parent.mkdir(parents=True, exist_ok=True)
        gdf.to_file(output_geojson_path, driver="GeoJSON")
        print(
            f"  ✓ {layer_id}: {len(gdf)} feições [{gpkg_path.name}] -> {output_geojson_path.name}"
        )
        return True
    except Exception as e:
        print(f"  [ERRO] Falha ao converter {gpkg_path.name}: {e}")
        return False


def extract_and_convert_buffers(
    matriz_gpkg_path: Path, output_geojson_path: Path
) -> bool:
    """Extrai todas as camadas de buffer (buffer_*) do GPKG da Matriz de Decisão, unifica e salva como GeoJSON WGS 84."""
    if not matriz_gpkg_path or not matriz_gpkg_path.exists():
        return False

    try:
        layers = fiona.listlayers(matriz_gpkg_path)
        buffer_layers = [l for l in layers if l.startswith("buffer_")]
        if not buffer_layers:
            print(
                f"  [VAZIO] Nenhuma camada de buffer encontrada em {matriz_gpkg_path.name}"
            )
            return False

        gdfs = []
        for bl in buffer_layers:
            sub_gdf = gpd.read_file(matriz_gpkg_path, layer=bl)
            if not sub_gdf.empty:
                # Rotular o tipo de buffer para o painel de inspeção
                tipo_clean = bl.replace("buffer_", "").replace("_", " ").title()
                sub_gdf["tipo_buffer"] = tipo_clean
                sub_gdf["descricao"] = f"Zona de Exclusão Física: {tipo_clean}"
                if sub_gdf.crs is None:
                    sub_gdf.set_crs(epsg=31984, inplace=True)
                if sub_gdf.crs.to_string() != "EPSG:4326":
                    sub_gdf = sub_gdf.to_crs(epsg=4326)
                gdfs.append(sub_gdf)

        if not gdfs:
            return False

        combined = pd.concat(gdfs, ignore_index=True)
        combined = combined[combined.geometry.notnull() & combined.geometry.is_valid]
        if len(combined) == 0:
            return False

        output_geojson_path.parent.mkdir(parents=True, exist_ok=True)
        combined.to_file(output_geojson_path, driver="GeoJSON")
        print(
            f"  ✓ buffers_exclusao: {len(combined)} feições ({', '.join(buffer_layers)}) -> {output_geojson_path.name}"
        )
        return True
    except Exception as e:
        print(
            f"  [ERRO BUFFERS] Falha ao extrair buffers de {matriz_gpkg_path.name}: {e}"
        )
        return False


def convert_geotiff_to_wgs84_png(
    tif_path: Path,
    output_png_path: Path,
    colormap_name: str = "YlGn",
    is_rgb: bool = False,
):
    """
    Reprojeta o GeoTIFF para EPSG:4326 preservando referência geográfica milimétrica
    e gera PNG com canal alfa transparente. Retorna os bounds exatos [[latMin, lonMin], [latMax, lonMax]].
    """
    if not RASTER_SUPPORT or not tif_path or not tif_path.exists():
        return None

    try:
        output_png_path.parent.mkdir(parents=True, exist_ok=True)
        with rasterio.open(tif_path) as src:
            transform, width, height = calculate_default_transform(
                src.crs, "EPSG:4326", src.width, src.height, *src.bounds
            )
            left, bottom, right, top = rasterio.transform.array_bounds(
                height, width, transform
            )
            exact_bounds = [
                [round(bottom, 6), round(left, 6)],
                [round(top, 6), round(right, 6)],
            ]

            if is_rgb or src.count >= 3:
                dest_bands = []
                for b_idx in [1, 2, 3]:
                    dest_b = np.zeros((height, width), dtype=np.float32)
                    reproject(
                        source=rasterio.band(src, b_idx),
                        destination=dest_b,
                        src_transform=src.transform,
                        src_crs=src.crs,
                        dst_transform=transform,
                        dst_crs="EPSG:4326",
                        resampling=Resampling.bilinear,
                        src_nodata=src.nodata,
                        dst_nodata=0,
                    )
                    dest_bands.append(dest_b)

                r, g, b = dest_bands
                alpha = np.where((r <= 0) & (g <= 0) & (b <= 0), 0, 255).astype(
                    np.uint8
                )

                def norm(arr):
                    valid = arr[arr > 0]
                    if len(valid) == 0:
                        return np.zeros_like(arr, dtype=np.uint8)
                    p2, p98 = np.percentile(valid, 2), np.percentile(valid, 98)
                    return (np.clip((arr - p2) / (p98 - p2 + 1e-6), 0, 1) * 255).astype(
                        np.uint8
                    )

                rgba = np.dstack([norm(r), norm(g), norm(b), alpha])
                Image.fromarray(rgba, mode="RGBA").save(output_png_path)
            else:
                dest = np.zeros((height, width), dtype=np.float32)
                reproject(
                    source=rasterio.band(src, 1),
                    destination=dest,
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs="EPSG:4326",
                    resampling=Resampling.bilinear,
                    src_nodata=src.nodata,
                    dst_nodata=np.nan,
                )
                mask = np.isnan(dest) | (dest == -9999.0) | (dest <= -900)
                valid = dest[~mask]
                if len(valid) == 0:
                    return exact_bounds

                p2, p98 = np.percentile(valid, 2), np.percentile(valid, 98)
                norm_arr = np.clip((dest - p2) / (p98 - p2 + 1e-6), 0, 1)

                if colormap_name == "gray":
                    uint8_gray = (norm_arr * 255).astype(np.uint8)
                    alpha = np.where(mask, 0, 255).astype(np.uint8)
                    rgba = np.dstack([uint8_gray, uint8_gray, uint8_gray, alpha])
                    Image.fromarray(rgba, mode="RGBA").save(output_png_path)
                else:
                    cmap = cm.get_cmap(colormap_name)
                    colored = cmap(norm_arr)
                    colored[mask, 3] = 0.0
                    Image.fromarray((colored * 255).astype(np.uint8), mode="RGBA").save(
                        output_png_path
                    )

            print(
                f"  ✓ Raster reprojetado WGS84: {tif_path.name} -> {output_png_path.name}"
            )
            return exact_bounds
    except Exception as e:
        print(f"  [ERRO RASTER] Falha ao converter {tif_path.name}: {e}")
        return None


def sync_rasters(neighborhood: str) -> dict:
    """Sincroniza os rasters (RGB e MSAVI) e salva metadados de bounds geográficos exatos."""
    target_raster_dir = PUBLIC_DATA_DIR / neighborhood / "raster"
    target_raster_dir.mkdir(parents=True, exist_ok=True)
    latest_out = find_latest_output_dir(neighborhood)
    in_dir = INPUT_BASE_DIR / neighborhood
    bounds_info = {}

    # 1. MSAVI
    msavi_tif = find_first_existing(
        [
            target_raster_dir / "COL_PAN_CBERS_4A_WPM_20260611_196_138_L4_MSAVI.tif",
            target_raster_dir / "msavi_mascarado_colatina_saosilvano.tif",
            latest_out / "01_Pixels_Vagos" / f"msavi_mascarado_{neighborhood}.tif"
            if latest_out
            else None,
            in_dir
            / f"{neighborhood[:3].upper()}_PAN_CBERS_4A_WPM_20260207_195_136_L4_MSAVI.tif",
        ]
    )
    if not msavi_tif:
        tifs = list(target_raster_dir.glob("*MSAVI*.tif")) or list(
            target_raster_dir.glob("*msavi*.tif")
        )
        if tifs:
            msavi_tif = tifs[0]

    if msavi_tif:
        b = convert_geotiff_to_wgs84_png(
            msavi_tif, target_raster_dir / "msavi.png", colormap_name="YlGn"
        )
        if b:
            bounds_info["msavi_raster"] = b

    # 2. Imagem de Satélite RGB
    rgb_tif = find_first_existing(
        [
            in_dir / "raster" / "COL_PAN_CBERS_4A_WPM_20260611_196_138_L4.tif",
            in_dir / f"VIX_PAN_CBERS_4A_WPM_20240502_195_139_L4.tif",
            in_dir / f"LIN_PAN_CBERS_4A_WPM_20240502_195_137_L4.tif",
            in_dir / f"SM_PAN_CBERS_4A_WPM_20240502_195_137_L4.tif",
        ]
    )
    if rgb_tif:
        b = convert_geotiff_to_wgs84_png(
            rgb_tif,
            target_raster_dir / "cbers_rgb.png",
            colormap_name="gray",
            is_rgb=False,
        )
        if b:
            bounds_info["satelite_rgb"] = b

    # Salvar bounds específicos em metadata.json
    meta_path = target_raster_dir / "metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(bounds_info, f, indent=2)

    return bounds_info


def compute_neighborhood_bounds_from_limits():
    """Calcula centróide e bounds dinâmicos a partir de bairro_limite.geojson de cada bairro."""
    neighborhood_meta = {}
    name_map = {
        "colatina_saosilvano": "Colatina — São Silvano",
        "linhares_shell": "Linhares — Shell",
        "saomateus_litoraneo": "São Mateus — Litorâneo",
        "vitoria_ilhadofrade": "Vitória — Ilha do Frade",
    }

    for n in NEIGHBORHOODS:
        limite_path = PUBLIC_DATA_DIR / n / "vector/bairro_limite.geojson"
        if limite_path.exists():
            with open(limite_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                coords = []
                for feat in data.get("features", []):
                    geom = feat.get("geometry", {})

                    def extract(c):
                        if isinstance(c[0], (int, float)):
                            coords.append(c)
                        else:
                            for sub in c:
                                extract(sub)

                    if geom and "coordinates" in geom:
                        extract(geom["coordinates"])
                if coords:
                    lons = [c[0] for c in coords]
                    lats = [c[1] for c in coords]
                    min_lat, max_lat = min(lats), max(lats)
                    min_lon, max_lon = min(lons), max(lons)
                    center_lat = (min_lat + max_lat) / 2
                    center_lon = (min_lon + max_lon) / 2
                    neighborhood_meta[n] = {
                        "id": n,
                        "name": name_map.get(n, n),
                        "center": [round(center_lat, 6), round(center_lon, 6)],
                        "zoom": 16,
                        "bounds": [
                            [round(min_lat, 6), round(min_lon, 6)],
                            [round(max_lat, 6), round(max_lon, 6)],
                        ],
                    }

    # Salvar em public/config/neighborhood_bounds.json
    out_file = REPO_ROOT / "public" / "config" / "neighborhood_bounds.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(neighborhood_meta, f, indent=2)

    # Também atualizar layers.json para manter sincronizado
    layers_json_path = REPO_ROOT / "public" / "config" / "layers.json"
    if layers_json_path.exists():
        with open(layers_json_path, "r", encoding="utf-8") as f:
            layers_data = json.load(f)

        layers_data["neighborhoods"] = list(neighborhood_meta.values())
        with open(layers_json_path, "w", encoding="utf-8") as f:
            json.dump(layers_data, f, indent=2)

        # Sincronizar em src/config/layers.json
        src_layers_json = REPO_ROOT / "src" / "config" / "layers.json"
        if src_layers_json.parent.exists():
            with open(src_layers_json, "w", encoding="utf-8") as f:
                json.dump(layers_data, f, indent=2)

    print(
        f"✓ Bounds dinâmicos calculados a partir dos limites para os {len(neighborhood_meta)} bairros."
    )


def run_conversion():
    """Itera sobre todos os bairros e realiza a conversão de vetores, rasters e bounds dinâmicos."""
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
            "rede_agua": "rede_agua.geojson",
            "rede_esgoto": "rede_esgoto.geojson",
            "pixels_vagos": "pixels_vagos.geojson",
            "metrica_aptidao": "metrica_aptidao.geojson",
            "especies_selecionadas": "especies_selecionadas.geojson",
        }

        for layer_id, gpkg_file in sources.items():
            if layer_id == "matriz_decisao":
                # Conversão multi-camada especializada para buffers de exclusão
                buf_out_path = dest_vector_dir / "buffers_exclusao.geojson"
                if gpkg_file and extract_and_convert_buffers(gpkg_file, buf_out_path):
                    total_vector_converted += 1
                elif not gpkg_file:
                    print(
                        "  [PULADO] Nenhuma fonte GPKG disponível para 'buffers_exclusao'"
                    )
                continue

            target_name = filename_map.get(layer_id, f"{layer_id}.geojson")
            out_path = dest_vector_dir / target_name
            if gpkg_file:
                if convert_single_gpkg(gpkg_file, out_path, layer_id):
                    total_vector_converted += 1
            else:
                print(f"  [PULADO] Nenhuma fonte GPKG disponível para '{layer_id}'")

        # Sincronizar também os rasters do bairro com bounds WGS84 milimétricos
        sync_rasters(neighborhood)

    # Calcular dinamicamente centróide e bounds dos limites do bairro
    compute_neighborhood_bounds_from_limits()

    print("\n" + "=" * 72)
    print(
        f"✅ Sincronização concluída com sucesso! Total de {total_vector_converted} camadas vetoriais e rasters atualizados."
    )
    print("=" * 72)


if __name__ == "__main__":
    run_conversion()
