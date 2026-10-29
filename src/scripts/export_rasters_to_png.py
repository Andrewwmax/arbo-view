"""
Script utilitário para exportar GeoTIFFs calculados (SIRGAS 2000 UTM 24S)
para imagens PNG georreferenciadas (WGS 84 / Leaflet ImageOverlay)
ou para visualização na web do arbo-view.
"""

from pathlib import Path
import json
import numpy as np

try:
    import rasterio
    from rasterio.warp import calculate_default_transform, reproject, Resampling
    from PIL import Image
    import matplotlib.cm as cm
except ImportError:
    pass


def export_geotiff_to_png(
    tif_path: Path, output_png_path: Path, colormap_name: str = "viridis"
):
    """Lê um GeoTIFF, normaliza seus valores e exporta para PNG com colormap e canal alfa."""
    output_png_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(tif_path) as src:
        data = src.read(1)
        nodata = src.nodata

        # Mascarar no-data
        if nodata is not None:
            mask = data == nodata
        else:
            mask = np.isnan(data)

        # Normalização min-max
        valid_data = data[~mask]
        if len(valid_data) == 0:
            norm_data = np.zeros_like(data)
        else:
            vmin, vmax = np.percentile(valid_data, 2), np.percentile(valid_data, 98)
            norm_data = np.clip((data - vmin) / (vmax - vmin + 1e-6), 0, 1)

        cmap = cm.get_cmap(colormap_name)
        colored = cmap(norm_data)  # RGBA (0-1)
        colored[mask, 3] = 0.0  # Transparência onde for máscara/nodata

        uint8_img = (colored * 255).astype(np.uint8)
        img = Image.fromarray(uint8_img, mode="RGBA")
        img.save(output_png_path)
        print(f"Exportado com sucesso: {output_png_path}")


if __name__ == "__main__":
    print("Módulo de conversão raster para web.")
