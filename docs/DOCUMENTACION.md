# Herramienta PDF local: documentación técnica

**Archivo:** `Herramienta-PDF.html` (6,5 MB, un solo archivo) · **Versión 7**
**Fecha:** 11/12/2026
**Navegador:** Firefox de los últimos años (necesita `DecompressionStream`, disponible desde Firefox 113)

---

## 1. Resumen

La herramienta es **un único archivo HTML autocontenido**. Todo el código de terceros, el motor de OCR, el modelo de idioma español y las tipografías van **dentro del propio HTML**. Mientras se usa no descarga nada ni carga ninguna librería desde internet.

| Función | Qué hace |
|---|---|
| 1. OCR | Reconoce el texto de PDFs escaneados y lo agrega como capa invisible sobre la imagen original. |
| 2. Achicar para imprimir | Convierte cada página en una imagen JPEG optimizada (100 a 300 ppp, en color o grises). Opcionalmente agrega OCR. |
| 3. PDF a Excel | Reproduce cada tabla del PDF: mismas filas y columnas, celdas combinadas, bordes (grosor y color), colores de fondo, tipografía, tamaño, negrita/cursiva, color del texto, alineación, ancho de columnas y alto de filas. Importes y fechas quedan como valores reales de Excel. |
| 4. PDF a CSV | Usa la misma detección de tablas. Separador `;` (o `,` o tabulación), en UTF-8 con BOM para que Excel lo abra bien. |
| 5. Quitar marca de agua | Saca marcas como «CONFIDENCIAL», «COPIA», logos o sellos de fondo. En PDFs digitales las quita del contenido sin tocar el texto. En escaneados las borra de la imagen conservando texto, tablas y rellenos de color. |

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

Desde la versión 2 **ya no se usa SheetJS**: el archivo .xlsx (con estilos, bordes y celdas combinadas) lo genera código propio incluido en el HTML, que comprime el archivo con `CompressionStream`, una función que ya trae Firefox. Así hay una librería de terceros menos.

El resto del código (interfaz, detección de tablas por líneas y fondos, lectura de tipografías y colores, generador de Excel, conversión de números y fechas, corrección de orientación, limpieza de manchas y armado del PDF) lo escribí yo para esta herramienta y está en el mismo HTML, sin ofuscar. El código fuente está en `src/template.html` y `build.py`.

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

### 4.2 Bloqueo de red a nivel navegador (Content-Security-Policy)

El HTML trae esta regla de seguridad, que Firefox obliga a cumplir:

```
default-src 'none'; connect-src blob: data:; script-src 'unsafe-inline' 'wasm-unsafe-eval' blob:; worker-src blob:; img-src blob: data:; font-src blob: data:; ...
```

Con ella, Firefox **bloquea cualquier conexión a internet** que intente hacer la página o sus hilos de trabajo: `fetch`, imágenes, tipografías, scripts externos, formularios. Solo permite direcciones `blob:` y `data:`, que son internas del navegador. Aunque alguna librería intentara conectarse, Firefox no se lo permitiría.

### 4.3 Prueba real en Firefox

Con tu autorización, ejecuté la herramienta en un Firefox aislado en mi entorno, nunca en tu equipo. Probé las 4 funciones con PDFs de prueba: un escaneo con páginas giradas, un resumen bancario digital, tablas con formato (celdas combinadas, fondos de color, bordes, distintas tipografías) generadas con ReportLab y con LibreOffice, y una versión escaneada de esas tablas. Abrí los .xlsx generados con LibreOffice para verificar que el archivo sea válido. Registré **todas** las solicitudes de red de la página.

**Resultado: 0 solicitudes a internet.** Solo hubo accesos `file:` (el propio HTML) y `blob:` (memoria interna).

---

## 5. Observaciones de seguridad

- **SheetJS** se quitó en la versión 2, junto con sus dos fallas conocidas de lectura (CVE-2023-30533 y CVE-2024-22363), que de todas formas no afectaban a la herramienta.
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

## 8. Cómo se reproduce el formato de las tablas (versión 2)

1. Cada página se dibuja como imagen en memoria y se buscan **líneas horizontales y verticales** (incluso líneas claras sobre fondos oscuros) y **cambios de color de fondo**.
2. Las líneas que se cruzan forman la **cuadrícula** de la tabla. Donde falta una línea entre dos celdas, esas celdas se **combinan**, igual que en el original.
3. De cada celda se toman el **color de fondo**, los **bordes** de cada lado (fino, medio o grueso, con su color) y la **alineación** horizontal y vertical del texto.
4. Del PDF se lee la **tipografía** de cada palabra (nombre, tamaño, negrita y cursiva). El **color del texto** se mide sobre la imagen. Las fuentes que no existen en Windows se reemplazan por su equivalente: Helvetica por Arial, Times por Times New Roman y Courier por Courier New.
5. Las tablas **sin líneas** se detectan por la alineación de las columnas, y se conservan las líneas horizontales y los fondos alternados que tengan.
6. En la hoja, cada tabla empieza en la columna A con los **anchos de columna y altos de fila** del PDF. Las líneas de cuadrícula de Excel quedan ocultas para que se vea como el original (se pueden activar en las opciones). La hoja queda configurada para imprimirse en el ancho de una página.
7. En **PDFs escaneados**, antes del OCR se borran las líneas de la tabla y se invierten las celdas oscuras, para que el texto claro sobre fondo oscuro se pueda leer. El tamaño de letra y los colores se estiman a partir de la imagen.

**Límites:** en tablas escaneadas, una línea muy tenue puede no detectarse y dos celdas pueden quedar combinadas. El OCR también puede confundir algún número, y en ese caso la celda queda como texto. Revisá siempre los totales. La versión 3 (sección 9) reduce mucho estos casos.


## 9. OCR mejorado para tablas escaneadas (versión 3)

En la versión 2 los errores del Excel venían sobre todo del OCR: un carácter mal leído rompía un número o hacía que dos columnas se juntaran. La versión 3 cambia la forma de leer las páginas escaneadas:

1. **Enderezado:** se mide la inclinación del escaneo (hasta ±5°) y se endereza la página antes de leerla.
2. **Fondo parejo:** se corrige la luz despareja, el papel amarillento y las sombras, para que el papel quede blanco y el texto negro.
3. **Celdas oscuras:** las celdas con fondo oscuro se invierten y se les estira el contraste, para que el texto blanco se lea como texto negro sobre blanco.
4. **Lectura celda por celda:** después de una primera lectura de la página entera, cada celda de la tabla se vuelve a leer sola, ampliada al doble si la letra es chica. Antes se limpian los restos de líneas del borde. En las columnas de importes solo se aceptan dígitos y signos (`0-9 . , - $ ( ) %`), así una "O" no se confunde con un "0" ni una "l" con un "1". Se queda la lectura que dé un número con formato válido o la de mayor confianza.
5. **Limpieza de ruido:** se descartan las marcas sueltas que deja el escaneo ("—", "«", "_", letras sueltas de muy baja confianza) sin tocar comas, puntos ni signos de los importes.
6. **Encabezados de dos niveles:** si el encabezado tiene dos filas de texto sin una línea visible entre ellas, se separan igual y se arman las celdas combinadas ("Primer trimestre" sobre "Unidades" e "Importe").
7. **Formato:** el tamaño de letra se calcula por el alto real de los caracteres, la **negrita** se detecta por el grosor del trazo (fila por fila en las tablas), el texto claro sobre fondo oscuro queda blanco, y los fondos se comparan con el color del papel de esa zona de la página, para no confundir una sombra del escaneo con un fondo de celda.

**Resultados medidos** con escaneos de prueba (150 y 300 ppp, torcidos, con ruido, compresión JPEG fuerte y luz despareja), comparando celda por celda con el contenido real:

| Prueba | Versión 2 | Versión 3 |
|---|---|---|
| Tablas con formato, escaneo degradado (torcido 0,8°, ruido, luz despareja) | 57,5 % de celdas exactas, 11,9 % de caracteres errados | **100 %**, 0 % |
| Tablas con formato, escaneo limpio | 93,2 %, 0,6 % | **100 %**, 0 % |
| Resumen bancario, escaneo degradado | 100 %, 0 % | **100 %**, 0 % |

**Límites que siguen:** el OCR no puede saber la tipografía original (se usa Arial) ni la cursiva. En escaneos en blanco y negro, un fondo gris muy claro puede no detectarse o aparecer en alguna celda que no lo tiene. El tiempo por página escaneada es mayor (cada celda se lee dos veces): unos segundos por tabla.


## 10. Limpieza de texto sin sentido y de firmas (versión 4)

En las páginas escaneadas, antes de armar el Excel o el CSV:

1. **Cada palabra leída se evalúa:** se conserva si puede ser una palabra real (con vocales, sin cinco consonantes seguidas, con mayúsculas normales), una sigla, un número, un importe, una fecha, un código (A100) o un signo habitual ($, %, N°), y si el OCR tiene una confianza razonable. Las letras sueltas necesitan confianza alta.
2. **Líneas, filas y tablas:** se quitan los renglones de texto sin al menos una palabra de 3 letras o un número de 2 cifras, o con baja confianza. Las "tablas" casi vacías y llenas de signos (manchas, fotos o sellos leídos como texto) se descartan enteras.
3. **Hojas:** si una página escaneada queda sin texto legible, no se crea su hoja ni sus renglones en el CSV, y la herramienta avisa qué página omitió.
4. **Firmas manuscritas:** se busca el rótulo "Firma", "Aclaración", "Sello" o "Firma y aclaración". Se descartan el garabato y la línea de firma de arriba, el rótulo, la aclaración (el nombre del firmante) en el mismo renglón y el nombre impreso debajo de "Firma". En las tablas que tienen una columna "Firma" o "Aclaración", esa columna queda vacía y se conserva el encabezado.
5. Lo que no se toca: las páginas con texto digital (no escaneadas) y las tablas cuyas celdas tienen datos legibles.

**Pruebas:** un acta escaneada con tabla y columna de firmas, dos firmas con aclaración manuscrita y un sello, más una página de manchas y garabatos. En el resultado no quedó ninguna firma, aclaración ni signo suelto, y la página de manchas se omitió. Las pruebas de la versión 3 siguen en 100 % de celdas exactas.

**Límites:** una firma sin rótulo "Firma"/"Aclaración" cerca se descarta solo si el OCR la lee como texto sin sentido, que es lo habitual. Si una aclaración se escribió con letra de imprenta muy clara y sin rótulo, puede quedar como texto.


## 11. Tablas que siguen en otra página y limpieza más estricta (versión 5)

**Tablas partidas entre páginas.** Si una tabla termina al pie de una página y la siguiente página empieza con una tabla igual, se unen en una sola. Se consideran la misma tabla cuando:
- entre las dos partes solo hay pies o encabezados de página ("Página 1 de 2", el membrete o el título repetido),
- tienen la misma cantidad de columnas, y
- las columnas están alineadas o la segunda parte repite el mismo encabezado.

El encabezado repetido se quita, y también los números de página que quedaban en medio. Si la página siguiente solo tenía la continuación y el membrete, no genera una hoja aparte. Funciona en PDFs digitales y escaneados, y también si la tabla ocupa tres o más páginas. La herramienta avisa cuántas tablas unió.

**Limpieza más estricta:**
- En cada columna de una tabla, las celdas que solo tienen letras o signos sueltos se vacían. Se conservan los números, las fechas y el guion "-". Si toda la columna es de marcas (por ejemplo "X" o "S/N"), se respeta.
- Las palabras que no pueden ser reales se descartan aunque el OCR diga que está seguro, salvo que tengan 4 o más letras y una confianza muy alta.
- En PDFs digitales se quitan los caracteres de control, los de uso privado (íconos y casillas de la fuente) y el carácter "�".
- **Capa de texto mala:** algunos PDFs escaneados ya traen un OCR viejo de mala calidad, o una fuente sin tabla de caracteres, y por eso el texto que contienen es basura. Si la mayoría del texto de una página no forma palabras ni números, la herramienta lo ignora y vuelve a leer la página con su propio OCR.

**Pruebas:** una nómina de 70 filas en 3 páginas (digital) que quedó en una tabla de 71 filas, la misma nómina escaneada en 2 páginas (59 filas, todas iguales a la digital) y un resumen bancario de 2 páginas. También un escaneo con una capa de texto basura invisible: la herramienta la detectó, volvió a leer la página y obtuvo 98,6 % de celdas exactas. Las pruebas anteriores siguen en 100 %.


## 12. Columnas firmes y tablas iguales entre páginas (versión 6)

Motivo: en un informe real, la página 1 salía con 8 columnas y la página 2 con 6, así que los importes quedaban en columnas distintas y la tabla no se unía.

1. **No se inventan columnas.** Antes, si dentro de una celda había un espacio grande (por ejemplo "500 MG + CLAVULA..."), a veces se creaba una columna extra. Ahora una columna nueva sin línea solo se crea si la separación se repite en la mayoría de las filas, ningún texto la cruza y no está junto a "+", "/", "&", "=" o "-".
2. **Texto que cruza una línea.** Si el PDF guarda dos valores de celdas vecinas como un solo texto ("340,00 6.800.000,00"), se corta en la línea de la tabla y cada valor va a su celda.
3. **Importes en su columna.** En una fila combinada ("TOTAL ...... 26.571.025,50"), el importe va a la columna en la que termina, la misma de los demás totales. Un importe alineado a la derecha que pisa la línea de la izquierda queda en la columna donde termina.
4. **Trazos de letras que parecían líneas.** Se ignoran las "líneas" que en realidad son parte de un texto (XXXX, guiones bajos), que partían una fila en dos.
5. **Tablas iguales en distintas páginas.** Cuando una tabla tiene la misma posición y ancho que otra de una página anterior, se usan las mismas columnas, aunque falte alguna línea. En los escaneos se iguala también el grosor de los bordes, la alineación, el alto de las filas y el tamaño de letra.
6. **Notas al pie.** Si la última página solo tiene el final de la tabla y una nota, la nota queda debajo de la tabla unida y no genera una hoja aparte.
7. **Ancho para los números.** Cada columna se ensancha lo necesario para que los importes no se vean como "###".
8. **Signos.** El OCR conserva "+", "=", "/", "&", "%" y "($)", y quitar una marca suelta ya no parte la frase en dos columnas ("Agua + luz + gas" queda en una sola celda).

**Prueba:** un informe de preadjudicación armado con la misma estructura del ejemplo (encabezado en dos niveles, descripciones en varias líneas con "+", 33 renglones en 3 páginas, fila TOTAL y nota al pie). En la versión digital y en la escaneada sale una sola tabla de 6 columnas, con Unitario y Total siempre en la misma columna. Las pruebas anteriores siguen en 100 %.

## 13. Quitar marcas de agua (versión 7)

Nueva pestaña **5. Quitar marca de agua**. Genera `<nombre>_sin_marca.pdf` y muestra la página 1 antes y después.

**PDFs digitales (método automático).** La marca se quita del contenido del PDF y el resto queda idéntico: el texto sigue siendo texto y el archivo no se convierte en imagen. Se considera marca de agua:

1. lo que el programa que creó el PDF declaró como marca: anotaciones `/Watermark`, contenido marcado `/Artifact` con subtipo `Watermark`, o capas llamadas "Watermark" / "Marca de agua";
2. textos grandes inclinados, semitransparentes o enormes, e imágenes o formularios semitransparentes de gran tamaño, siempre que se repitan en la mayoría de las páginas (o si el PDF tiene una sola página). Así no se borra un título grande que aparece una sola vez.

Si no encuentra nada, lo avisa y sugiere el método «Por imagen».

**PDFs escaneados (o método «Por imagen»).** La marca es parte de la imagen. Cada página se procesa así:

1. Se toma el tono del papel. Todo lo bastante oscuro se considera texto y no se toca.
2. Se calcula el fondo de cada zona con un "cierre" morfológico en horizontal y en vertical. Los rellenos de las tablas (filas grises, total en amarillo, encabezado azul) son anchos y sobreviven. Los trazos de la marca, inclinados y angostos, no sobreviven.
3. Cada píxel más oscuro que ese fondo, pero más claro que el texto, se devuelve al color del fondo. Sobre papel queda blanco y sobre una celda pintada recupera el color de la celda.
4. Opcional: los sellos de color claro (por ejemplo un «PAGADO» rosado) también se borran. El texto de color oscuro, como los importes en rojo, se conserva.
5. Opcional: se aplica OCR para que la página limpia tenga texto seleccionable.

**Intensidad:** *Suave* sirve para marcas claras y finas, *Normal* para la mayoría y *Fuerte* para marcas más oscuras o de letras gruesas. Donde la marca pasa por encima de una letra, esa parte de la letra puede quedar un poco más oscura, porque ahí no se puede separar la tinta del texto de la de la marca.

**Pruebas:** PDFs digitales con marca diagonal semitransparente, con marca dentro de un formulario y con marca declarada como artefacto. En los tres se quitó en todas las páginas y el texto quedó igual (pdftotext). En PDFs sin marca (tablas, informe, varias páginas) no se tocó nada. En un escaneo con «CONFIDENCIAL» gris en diagonal y sello «PAGADO» rosado sobre dos tablas con encabezado azul, filas alternadas y total en amarillo, la marca y el sello desaparecieron y se conservaron encabezados, rellenos y el texto en rojo. Todas las pestañas siguen sin hacer conexiones de red.
