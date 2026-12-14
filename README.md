# Herramienta PDF local

Herramienta en **un único archivo HTML** que funciona **100 % sin conexión** en Firefox. Ningún archivo sale de tu computadora.

| Función | Qué hace |
|---|---|
| **OCR** | Convierte PDFs escaneados en PDFs con texto seleccionable y buscable (modelo de español). |
| **Achicar para imprimir** | Reduce PDFs pesados convirtiendo cada página en una imagen optimizada, para que la impresora los procese más rápido. |
| **PDF a Excel (.xlsx)** | Reproduce las tablas con su formato: celdas combinadas, bordes, fondos, tipografía, colores, alineación, anchos y altos. Importes y fechas quedan como valores reales. |
| **PDF a CSV** | Exporta las tablas a renglones con columnas separadas (`;`, `,` o tabulación). |
| **Quitar marca de agua** | Saca marcas como «CONFIDENCIAL» o «COPIA» y sellos de fondo. En PDFs digitales el texto queda intacto; en escaneados se conservan tablas y colores. |

## Uso

1. Descargá `dist/Herramienta-PDF.html`.
2. Abrilo con Firefox (doble clic o arrastrándolo a una ventana).
3. Elegí la función, arrastrá tus PDFs y tocá **Procesar**.

No requiere instalación ni internet: las librerías, el motor de OCR y el modelo de idioma están embebidos en el HTML, y una política de seguridad (CSP) impide cualquier conexión de red.

## Estructura

```
├── build.py                  Genera dist/Herramienta-PDF.html (solo Python 3, sin dependencias)
├── src/template.html         Código propio: interfaz, detección de tablas, OCR, compresión
├── vendor/                   Librerías de terceros, sin modificar, con sus licencias
├── dist/Herramienta-PDF.html Archivo final listo para usar
└── docs/DOCUMENTACION.md     Librerías, versiones, autores, licencias, hashes y revisión de red
```

## Compilar

```bash
python3 build.py
```

El resultado es reproducible: con los mismos archivos genera exactamente el mismo HTML.

## Librerías de terceros

pdf.js 6.5.438 (Mozilla, Apache 2.0) · Tesseract.js 7.0.0 y tesseract.js-core 6.1.2 (Project Naptha, Apache 2.0) · modelo de español `spa` 4.0.0_best_int (Google tessdata, Apache 2.0) · pdf-lib 1.17.1 (Andrew Dillon, MIT). El .xlsx se genera con código propio (sin SheetJS desde la versión 2). La versión 3 mejora el OCR de tablas escaneadas , la 4 descarta texto sin sentido y firmas manuscritas, , la 5 une las tablas que siguen en otra página y la 6 mantiene las mismas columnas en todas las páginas.

El detalle completo está en [docs/DOCUMENTACION.md](docs/DOCUMENTACION.md).
