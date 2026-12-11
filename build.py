#!/usr/bin/env python3
"""Genera dist/Herramienta-PDF.html: un único HTML con todas las librerías embebidas.

Uso:  python3 build.py
Requiere solo Python 3 (biblioteca estándar). No usa internet.
"""
import base64, gzip, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(ROOT, "vendor")
assets = {
    "pdfjs": "pdfjs/pdf.min.mjs",
    "pdfjsworker": "pdfjs/pdf.worker.min.mjs",
    "pdflib": "pdf-lib/pdf-lib.min.js",
    "xlsx": "sheetjs/xlsx.mini.min.js",
    "tesseract": "tesseract.js/tesseract.min.js",
    "tessworker": "tesseract.js/worker.min.js",
    "tesscore": "tesseract.js-core/tesseract-core-simd-lstm.wasm.js",
}
manifest = {"standardFontDataUrl": {}, "wasmUrl": {}}
for fn in sorted(os.listdir(os.path.join(V, "pdfjs/standard_fonts"))):
    if fn.startswith("LICENSE"):
        continue
    aid = "sf-" + fn.replace(".", "_")
    assets[aid] = "pdfjs/standard_fonts/" + fn
    manifest["standardFontDataUrl"][fn] = aid
for fn in ["openjpeg.wasm", "jbig2.wasm"]:
    aid = "wasm-" + fn.replace(".", "_")
    assets[aid] = "pdfjs/wasm/" + fn
    manifest["wasmUrl"][fn] = aid


def b64lines(b):
    s = base64.b64encode(b).decode()
    return "\n".join(s[i:i + 120] for i in range(0, len(s), 120))


parts = []
for aid, rel in assets.items():
    data = open(os.path.join(V, rel), "rb").read()
    gz = gzip.compress(data, 9, mtime=0)
    parts.append(f'<script type="application/octet-stream" id="asset-{aid}">\n{b64lines(gz)}\n</script>')
# El modelo de español ya viene comprimido con gzip
spa = open(os.path.join(V, "tessdata-spa/spa.traineddata.gz"), "rb").read()
parts.append(f'<script type="application/octet-stream" id="asset-spa">\n{b64lines(spa)}\n</script>')

tpl = open(os.path.join(ROOT, "src/template.html"), encoding="utf-8").read()
out = tpl.replace("<!--ASSETS-->", "\n".join(parts)).replace("/*MANIFEST*/{}", json.dumps(manifest))
dest = os.path.join(ROOT, "dist/Herramienta-PDF.html")
os.makedirs(os.path.dirname(dest), exist_ok=True)
with open(dest, "w", encoding="utf-8") as f:
    f.write(out)
print(dest, round(len(out.encode()) / 1048576, 1), "MB")
