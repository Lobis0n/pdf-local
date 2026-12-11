# Herramienta PDF local: documentación técnica

**Archivo:** `Herramienta-PDF.html` (6,6 MB, un solo archivo)
**Fecha:** 11/12/2026
**Navegador:** Firefox de los últimos años (necesita `DecompressionStream`, disponible desde Firefox 113)

---

## 1. Resumen

La herramienta es **un único archivo HTML autocontenido**. Todo el código de terceros, el motor de OCR, el modelo de idioma español y las tipografías van **dentro del propio HTML**. Mientras se usa no descarga nada ni carga ninguna librería desde internet.

| Función | Qué hace |
|---|---|
| 1. OCR | Reconoce el texto de PDFs escaneados y lo agrega como capa invisible sobre la imagen original. |
| 2. Achicar para imprimir | Convierte cada página en una imagen JPEG optimizada (100 a 300 ppp, en color o grises). Opcionalmente agrega OCR. |
| 3. PDF a Excel | Detecta renglones y columnas a partir de la posición de cada palabra. Guarda importes y fechas como valores reales de Excel. |
| 4. PDF a CSV | Usa la misma detección de tablas. Separador `;` (o `,` o tabulación), en UTF-8 con BOM para que Excel lo abra bien. |

---

## 2. Librerías utilizadas

Todas son **de terceros y de código abierto**. Las descargué del registro oficial de npm (`registry.npmjs.org`) sin ejecutar scripts de instalación, y las incluí sin modificarlas.

| Librería | Versión | Creada y mantenida por | Licencia | Para qué se usa | Archivo incluido |
|---|---|---|---|---|---|
| **pdf.js** (`pdfjs-dist`) | 6.5.438 (versión *legacy*, para Firefox más antiguos) | **Mozilla Foundation** (es el visor de PDF que trae el propio Firefox) | Apache 2.0 | Abrir y dibujar páginas PDF, y leer el texto con su posición | `legacy/build/pdf.min.mjs`, `legacy/build/pdf.worker.min.mjs` |
| ↳ recursos de pdf.js | 6.5.438 | Mozilla. Las tipografías son Foxit (licencia BSD) y Liberation (Red Hat, licencia OFL) | Apache 2.0 / BSD / OFL | Tipografías estándar de PDF y decodificadores JPEG2000 y JBIG2 (formatos comunes en escaneos) | `standard_fonts/*`, `wasm/openjpeg.wasm`, `wasm/jbig2.wasm` |
| ↳ core-js (dentro de pdf.js *legacy*) | 3.51.0 | Denis Pushkarev (zloirock) | MIT | Compatibilidad con navegadores más viejos. Mozilla ya lo trae incluido | (incluido en pdf.js) |
| **Tesseract.js** | 7.0.0 | **Project Naptha**: Kevin Kwok y Guillermo Webster, con mantenimiento actual de Balearica | Apache 2.0 | Coordinar el OCR en varios hilos | `dist/tesseract.min.js`, `dist/worker.min.js` |
| **tesseract.js-core** | 6.1.2 | Project Naptha. Es el motor **Tesseract OCR**, creado por HP y desarrollado por **Google**, compilado a WebAssembly | Apache 2.0 | El motor de reconocimiento | `tesseract-core-simd-lstm.wasm.js` |
| **Modelo de español** (`@tesseract.js-data/spa`) | 1.0.0 (modelo `4.0.0_best_int`) | Modelo entrenado por **Google** (proyecto tessdata) y empaquetado por Balearica / Project Naptha | Apache 2.0 (modelo), MIT (paquete) | Reconocer texto en español con la red LSTM más precisa disponible | `4.0.0_best_int/spa.traineddata.gz` |
| **pdf-lib** | 1.17.1 | **Andrew Dillon** (Hopding) | MIT | Crear y modificar el PDF de salida (capa de texto e imágenes) | `dist/pdf-lib.min.js` |
| **SheetJS Community Edition** (`xlsx`) | 0.18.5 | **SheetJS LLC** | Apache 2.0 | Generar el archivo .xlsx | `dist/xlsx.mini.min.js` |

El resto del código (interfaz, detección de tablas, conversión de números y fechas, corrección de orientación, limpieza de manchas y armado del PDF) lo escribí yo para esta herramienta y está en el mismo HTML, sin ofuscar. El código fuente está en `src/template.html` y `build.py`.

### Huellas SHA-256 de los archivos incluidos

Sirven para comparar con los paquetes publicados en npm.

```
522ad2c83bc8a0010e7f0cc60d0892b77c8d2bf2c9702dc12288311d94270f42  pdf.js     pdf.min.mjs (legacy)
b4c8353ded0d88d2e2009574a29eb4e0c3ff7e942ecdf51ef5f71566a9667f31  pdf.js     pdf.worker.min.mjs (legacy)
7ea4b2b04613370ad4e9c1162da750cc88b4b176eac0d0c164b3caff23fc0a46  pdf.js     openjpeg.wasm
466f45c2a61a698152fb5400c27e56ff2ceb73dcb71fde3fc366a502308eaab0  pdf.js     jbig2.wasm
000c27d9cd0def655f77b36c72a389c0ab13793aa31cb4d7aab56d09c0afbc7e  tesseract.js  tesseract.min.js
576b7df7e3393e137e51849357c9adb53fe7ac1bb69bfa06cf3d61520f182c6d  tesseract.js  worker.min.js
9d7c43fb206dc9f48475228b46bf35f888fa9e6259da2e67d5a75c77049f2dc7  tesseract.js-core  tesseract-core-simd-lstm.wasm.js
40be52f97b5d4eb7460073dc1f94cd546b27150333c0bf854ed7e7132db6bceb  modelo spa  spa.traineddata.gz
0f9a5cad07941f0826586c94e089d89b918c46e5c17cf2d5a3c6f666e3bc694f  pdf-lib    pdf-lib.min.js
3120abba1fd0ea031f25ab22ac93e726f6f63467da1a6349b82e82f3df5d775c  SheetJS    xlsx.mini.min.js
```

---

## 3. Cómo van embebidas (nada se descarga al usarla)

- Cada librería está **dentro del HTML**, comprimida con gzip y codificada en base64, en bloques `<script type="application/octet-stream">`. Ese tipo de bloque el navegador **no lo ejecuta ni lo descarga**: solo lo guarda como texto.
- Cuando hace falta una función, la herramienta descomprime ese texto en memoria con `DecompressionStream`, que viene en Firefox, y lo carga como `blob:`, que es una dirección interna del navegador y no de internet.
- El HTML **no tiene ningún `<script src="http…">`, `<link href="http…">` ni imágenes o tipografías externas**. Lo verifiqué buscando en el archivo final y encontré 0 referencias.
- El motor de OCR, el modelo de español, las tipografías de PDF y los decodificadores de imagen también salen del HTML, no de la red.

**Respuesta directa:** sí, tomé ese recaudo desde el principio. Ninguna librería se "llama" desde internet: todas están contenidas en el mismo HTML.

---

## 4. Revisión de conexiones de red

Hice tres controles independientes.

### 4.1 Revisión del código de cada librería

Busqué en cada archivo incluido funciones capaces de conectarse a la red (`fetch`, `XMLHttpRequest`, `WebSocket`, `sendBeacon`, `EventSource`, `importScripts`, `serviceWorker`, `RTCPeerConnection`) y direcciones web escritas en el código.

| Librería | Funciones de red presentes | Direcciones web en el código | Conclusión |
|---|---|---|---|
| pdf.js | `fetch` y `XMLHttpRequest` | Solo ejemplos internos de validación de URL (`https://a`, `example.com`), espacios de nombres XML/SVG y el enlace a la licencia de core-js | Esas funciones sirven para abrir un PDF desde una dirección web. La herramienta **nunca** usa esa vía: le pasa los bytes del archivo que elegís. Para tipografías y decodificadores, le di un "proveedor" propio que lee del HTML (`useWorkerFetch: false`). |
| Tesseract.js | `fetch` (1) e `importScripts` (1) | `cdn.jsdelivr.net` (3 menciones) | **Atención:** de fábrica, Tesseract.js descarga el motor y el modelo desde el CDN jsDelivr. Lo neutralicé así: (1) el motor ya va cargado dentro del mismo hilo, así que nunca llega a pedirlo; (2) la descarga del modelo se intercepta y se responde con el modelo embebido; (3) las rutas apuntan a nombres internos, no al CDN. Además, la regla de seguridad del punto 4.2 bloquearía cualquier intento. |
| tesseract.js-core | `fetch` y `XMLHttpRequest` | Ninguna | Es código generado por Emscripten para cargar el módulo WebAssembly. En esta versión, el WebAssembly ya viene dentro del archivo, así que no descarga nada. |
| pdf-lib | Ninguna | Solo el enlace al repositorio y a la licencia, dentro de comentarios | Sin acceso a la red. |
| SheetJS | Ninguna | Solo espacios de nombres XML del formato de Office (`schemas.openxmlformats.org`, `w3.org`), que son identificadores de texto y no conexiones | Sin acceso a la red. |

### 4.2 Bloqueo de red a nivel navegador (Content-Security-Policy)

El HTML trae esta regla de seguridad, que Firefox obliga a cumplir:

```
default-src 'none'; connect-src blob: data:; script-src 'unsafe-inline' 'wasm-unsafe-eval' blob:; worker-src blob:; img-src blob: data:; font-src blob: data:; ...
```

Con ella, Firefox **bloquea cualquier conexión a internet** que intente hacer la página o sus hilos de trabajo: `fetch`, imágenes, tipografías, scripts externos, formularios. Solo permite direcciones `blob:` y `data:`, que son internas del navegador. Aunque alguna librería intentara conectarse, Firefox no se lo permitiría.

### 4.3 Prueba real en Firefox

Con tu autorización, ejecuté la herramienta en un Firefox aislado en mi entorno, nunca en tu equipo. Probé las 4 funciones con PDFs de prueba: un escaneo con páginas giradas, un resumen bancario digital y una tabla escaneada. Registré **todas** las solicitudes de red de la página.

**Resultado: 0 solicitudes a internet.** Solo hubo accesos `file:` (el propio HTML) y `blob:` (memoria interna).

---

## 5. Observaciones de seguridad

- **SheetJS 0.18.5:** es la última versión publicada en npm. Las más nuevas, SheetJS las distribuye solo desde su propio servidor. Esta versión tiene dos fallas conocidas (CVE-2023-30533 y CVE-2024-22363), y **las dos afectan únicamente a la lectura** de planillas maliciosas. La herramienta solo **escribe** archivos .xlsx, nunca los lee, así que no la afectan.
- **pdf.js 6.5.438** ya incluye la corrección de la falla CVE-2024-4367 (corregida en la 4.2.67). Además, la desactivé por configuración (`isEvalSupported: false`).
- Los PDFs que procesás se leen solo en la memoria de Firefox. No se guardan ni se envían a ningún lado, y al cerrar la pestaña desaparecen.

---

## 6. Uso

1. Abrí `Herramienta-PDF.html` con Firefox: doble clic o arrastrarlo a una ventana.
2. Elegí la pestaña de la función que necesites.
3. Arrastrá uno o varios PDFs (o hacé clic para elegirlos) y ajustá las opciones.
4. Tocá **Procesar** y después **Descargar**.

La primera vez que usás OCR en cada sesión tarda unos segundos más, porque descomprime el motor en memoria. El OCR procesa unos 3 segundos por página. En documentos escaneados, revisá siempre los números antes de usarlos.

## 7. Cómo regenerar el archivo

`build.py` toma `src/template.html` y las librerías de `vendor/`, y genera `dist/Herramienta-PDF.html` con `python3 build.py`. No necesita conexión una vez que tenés las librerías.
