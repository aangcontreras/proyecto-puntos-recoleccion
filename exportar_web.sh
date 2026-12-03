#!/usr/bin/env bash
# Exporta el cuaderno (versión oscura) como app web interactiva que corre Python en el navegador (WebAssembly).
# --execute incrusta los resultados ya calculados: las diapositivas se ven al instante mientras Python carga.
# El resultado queda en web/ y se puede publicar tal cual en GitHub Pages, Netlify, etc.
# Para probarlo en local:  python -m http.server -d web 8000   y abrir http://localhost:8000
set -euo pipefail
cd "$(dirname "$0")"

rm -rf web
uv run marimo export html-wasm puntos_recoleccion_seul_xalapa.py -o web --mode run --execute --force

# Datos que el cuaderno lee en el navegador (se piden por HTTP a public/)
mkdir -p web/public/datos
cp -r datos/inegi datos/osm datos/seongdong_estaciones_reciclaje.csv datos/seongdong_reglas_basura.csv web/public/datos/
cp -r imagenes web/public/
touch web/.nojekyll  # GitHub Pages: servir los archivos tal cual
echo "Listo: web/  (prueba local: python -m http.server -d web 8000)"
