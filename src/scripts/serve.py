#!/usr/bin/env python3
"""
scripts/serve.py — Servidor HTTP Estático Local para o Visualizador arbo-view
Executa um servidor leve e confiável sem dependências externas.
"""

import http.server
import socketserver
import os
import sys

DEFAULT_PORT = 8000
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIRECTORY = os.path.join(BASE_DIR, "public")

class ArboViewHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        # Habilitar CORS e desabilitar cache agressivo durante desenvolvimento
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def guess_type(self, path):
        # Garantir tipos MIME corretos para módulos ES6 e formatos geoespaciais
        if path.endswith(".js") or path.endswith(".mjs"):
            return "application/javascript"
        if path.endswith(".json") or path.endswith(".geojson"):
            return "application/json"
        if path.endswith(".css"):
            return "text/css"
        if path.endswith(".svg"):
            return "image/svg+xml"
        return super().guess_type(path)


def run_server(port=DEFAULT_PORT):
    handler = ArboViewHTTPRequestHandler
    # Permitir reuso imediato do socket para evitar erro de Address already in use
    socketserver.TCPServer.allow_reuse_address = True
    
    with socketserver.TCPServer(("", port), handler) as httpd:
        print("=" * 68)
        print("🌿 Visualizador Geográfico — Arborização Urbana (arbo-view)")
        print(f"🚀 Servidor estático rodando em: http://localhost:{port}/")
        print(f"📁 Diretório raiz servido: {DIRECTORY}")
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
