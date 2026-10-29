"""
export_data_to_web.py — Pipeline de Exportação de Dados do Momentum para o arbo-view

Converte dados geoespaciais dos 4 bairros de estudo para GeoJSON WGS 84 (EPSG:4326)
e gera a estrutura de diretórios em public/data/{neighborhood}/.
"""

from pathlib import Path
import json

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MOMENTUM_ROOT = REPO_ROOT.parent.parent.parent
PUBLIC_DATA_DIR = REPO_ROOT / "public" / "data"

NEIGHBORHOOD_DIRS = {
    "vitoria_ilhadofrade": "vitoria",
    "linhares_shell": "linhares",
    "colatina_saosilvano": "colatina",
    "saomateus_litoraneo": "saomateus",
}


def export_all_sample_data():
    """Gera diretórios de dados e exporta fixtures base para os 4 bairros de estudo."""
    print("Iniciando exportação de dados para o arbo-view...")
    coords_map = {
        "vitoria_ilhadofrade": [
            [
                [-40.2930, -20.3070],
                [-40.2830, -20.3070],
                [-40.2830, -20.2960],
                [-40.2930, -20.2960],
                [-40.2930, -20.3070],
            ]
        ],
        "linhares_shell": [
            [
                [-40.0750, -19.4000],
                [-40.0600, -19.4000],
                [-40.0600, -19.3850],
                [-40.0750, -19.3850],
                [-40.0750, -19.4000],
            ]
        ],
        "colatina_saosilvano": [
            [
                [-40.6380, -19.5420],
                [-40.6220, -19.5420],
                [-40.6220, -19.5280],
                [-40.6380, -19.5280],
                [-40.6380, -19.5420],
            ]
        ],
        "saomateus_litoraneo": [
            [
                [-39.8700, -18.7280],
                [-39.8500, -18.7280],
                [-39.8500, -18.7120],
                [-39.8700, -18.7120],
                [-39.8700, -18.7280],
            ]
        ],
    }

    for n_id, folder_name in NEIGHBORHOOD_DIRS.items():
        target_dir = PUBLIC_DATA_DIR / n_id
        target_vec = target_dir / "vector"
        target_ras = target_dir / "raster"
        target_vec.mkdir(parents=True, exist_ok=True)
        target_ras.mkdir(parents=True, exist_ok=True)

        limite_path = target_vec / "bairro_limite.geojson"
        if not limite_path.exists():
            limite_geojson = {
                "type": "FeatureCollection",
                "name": f"{n_id}_limite",
                "features": [
                    {
                        "type": "Feature",
                        "properties": {"id": n_id, "status": "area_de_estudo"},
                        "geometry": {
                            "type": "Polygon",
                            "coordinates": coords_map[n_id],
                        },
                    }
                ],
            }
            limite_path.write_text(
                json.dumps(limite_geojson, indent=2), encoding="utf-8"
            )
            print(f"✓ Delimitação territorial gerada para {n_id}")

    print("Pipeline de exportação concluído com sucesso.")


if __name__ == "__main__":
    export_all_sample_data()
