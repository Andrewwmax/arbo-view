#!/usr/bin/env python3
"""
scripts/serve.py — Servidor HTTP para o Visualizador arbo-view
Suporta:
1. Servir arquivos estáticos da pasta public/ (HTML, JS, CSS, PNG).
2. Endpoint sob demanda /api/convert-gpkg para converter GPKG em GeoJSON em tempo real.
3. Conversão automática de inicialização se os arquivos GeoJSON ainda não existirem.
"""

import http.server
import socketserver
import os
import sys
import subprocess
from pathlib import Path

DEFAULT_PORT = 8000
BASE_DIR = Path(__file__).resolve().parent.parent.parent
PUBLIC_DIR = BASE_DIR / "public"
SCRIPTS_DIR = BASE_DIR / "src" / "scripts"


def ensure_gpkg_converted():
    """Garante que as camadas essenciais em GeoJSON existam; se não, roda o conversor."""
    vitoria_postes = PUBLIC_DIR / "data/vitoria_ilhadofrade/vector/postes.geojson"
    if not vitoria_postes.exists() or vitoria_postes.stat().st_size < 500:
        print(
            "⚡ Camadas GeoJSON não detectadas ou vazias. Disparando conversor automático..."
        )
        convert_script = SCRIPTS_DIR / "convert_gpkg_to_geojson.py"
        if convert_script.exists():
            subprocess.run(["/usr/bin/python3", str(convert_script)])


class ArboViewHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC_DIR), **kwargs)

    def end_headers(self):
        # Habilitar CORS e desabilitar cache durante desenvolvimento
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        # Endpoint para conversão sob demanda via interface web
        if self.path == "/api/convert-gpkg":
            print("🔄 Requisição de conversão GPKG recebida via API.")
            convert_script = SCRIPTS_DIR / "convert_gpkg_to_geojson.py"
            result = subprocess.run(
                ["/usr/bin/python3", str(convert_script)],
                capture_output=True,
                text=True,
            )

            self.send_response(200 if result.returncode == 0 else 500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            response_data = {
                "success": (result.returncode == 0),
                "message": "Conversão concluída com sucesso!"
                if result.returncode == 0
                else "Erro durante conversão",
                "output": result.stdout[-500:] if result.stdout else result.stderr,
            }
            self.wfile.write(str(response_data).replace("'", '"').encode("utf-8"))
            return

        super().do_POST()

    def guess_type(self, path):
        # Garantir tipos MIME corretos
        if path.endswith(".js") or path.endswith(".mjs"):
            return "application/javascript"
        if path.endswith(".json") or path.endswith(".geojson"):
            return "application/json"
        if path.endswith(".css"):
            return "text/css"
        if path.endswith(".svg"):
            return "image/svg+xml"
        if path.endswith(".gpkg"):
            return "application/geopackage+sqlite3"
        return super().guess_type(path)


def run_server(port=DEFAULT_PORT):
    ensure_gpkg_converted()
    socketserver.TCPServer.allow_reuse_address = True

    with socketserver.TCPServer(("", port), ArboViewHTTPRequestHandler) as httpd:
        print("=" * 68)
        print("🌿 Visualizador Geográfico — Arborização Urbana (arbo-view)")
        print(f"🚀 Servidor estático & API rodando em: http://localhost:{port}/")
        print(f"📁 Diretório servido: {PUBLIC_DIR}")
        print("🔄 Conversão GPKG -> GeoJSON automática habilitada")
        print("⌨️  Pressione Ctrl+C para encerrar o servidor.")
        print("=" * 68)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Servidor encerrado pelo usuário.")


if __name__ == "__main__":
    port = DEFAULT_PORT
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"Porta inválida: {sys.argv[1]}. Usando porta padrão {DEFAULT_PORT}.")
    run_server(port)
