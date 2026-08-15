# Codificador Multi-Formato 🟢

Aplicación de escritorio para **Linux Mint (GTK3)**, hermana del [Convertidor Base64](https://github.com/LautaroSantiago/base64-toolkit-gui), con la misma función pero dejando **elegir entre varios formatos de codificación** en vez de estar atada solo a Base64. Mantiene la misma estética verde oscura (`#11261E` / `#3ea86b`) y la misma arquitectura modular que el resto de mis herramientas para Linux Mint MATE.

## ¿Qué hace?

### 🔢 Codificar
Convierte cualquier archivo, o texto/código/URL pegado, al formato de codificación que elijas en el selector:

| Formato | Detalle |
|---|---|
| **Base64** | Estándar, con prefijo Data URI (`data:mime;base64,...`) cuando es un archivo |
| **Base64 URL-safe** | Reemplaza `+`/`/` por `-`/`_`, listo para pegar en una URL |
| **Hexadecimal** | Cada byte como dos dígitos hex |
| **Base32** | Alfabeto de 32 símbolos, solo mayúsculas y números |
| **Base85 (RFC 1924)** | Más compacto que Base64 (~25% de overhead en vez de ~33%) |
| **Z85 (ZeroMQ)** | Base85 pensado para binarios pesados; si el archivo no es múltiplo de 4 bytes, se rellena con ceros y se avisa en el resultado |
| **ASCII85** | El formato Base85 de Adobe, usado internamente en PDF/PostScript |

Con URLs pegadas, elegís si querés descargar el contenido de la página o codificar solo el link, igual que en el Convertidor Base64.

### 📄 Extraer texto
Idéntico al Módulo 2 del Convertidor Base64 original: OCR para imágenes, `pdfplumber`/`python-docx`/`openpyxl`/`python-pptx`/`EbookLib` para documentos, recorrido de `.zip`/`.rar`, y descarga+limpieza a Markdown para URLs.

En ambas pestañas, el resultado se puede **copiar al portapapeles** o **descargar como `.md`**.

## Arquitectura del proyecto

```
multi-encoder-gui/
├── main.py                     # Punto de entrada
├── ui/
│   ├── main_window.py          # Ventana principal, pestañas y selector de formato
│   ├── widgets.py              # Zona de arrastrar/soltar y panel de resultado
│   └── theme.py                # Paleta de colores y CSS de la app
├── core/
│   ├── encoder.py              # Codificación multi-formato (Base64, Hex, Base32, Base85, Z85, ASCII85…)
│   ├── extractor.py            # Despachador de extracción según tipo de archivo
│   ├── image_ocr.py            # OCR de imágenes (Tesseract)
│   ├── document_extract.py     # PDF, Word, Excel, PowerPoint, ePub, texto plano
│   ├── archive_extract.py      # Recorrido de .zip y .rar
│   ├── url_extract.py          # Descarga y limpieza de páginas web
│   ├── clipboard_detect.py     # Detecta si lo pegado es URL, código o texto
│   └── mime_utils.py           # Detección de tipo MIME y categoría de archivo
├── assets/
│   ├── icono.svg                # Icono fuente (editable)
│   ├── icono-16.png … icono-256.png  # Icono renderizado en los tamaños estándar
│   └── multi-encoder-gui.desktop     # Plantilla del lanzador de menú
├── instalar_icono.sh           # Instala el icono y el lanzador en el sistema
├── requirements.txt
├── .gitignore
└── README.md
```

`core/encoder.py` es la única pieza que cambia de verdad respecto al Convertidor Base64: cada formato es una función independiente y todas están registradas en el diccionario `FORMATOS_DISPONIBLES`, así que agregar un formato nuevo el día de mañana es solo escribir la función y sumarla ahí.

## Instalación

### 1. Dependencias del sistema (apt)

```bash
sudo apt update
sudo apt install -y python3-gi gir1.2-gtk-3.0 python3-pip \
    tesseract-ocr tesseract-ocr-spa unrar libmagic1
```

### 2. Dependencias de Python (pip)

```bash
cd multi-encoder-gui
pip install -r requirements.txt --break-system-packages
```

> La codificación multi-formato en sí (Base64, Hex, Base32, Base85, Z85, ASCII85) usa solo la librería estándar de Python — no suma dependencias nuevas respecto al Convertidor Base64 original. Las dependencias del `requirements.txt` son las que necesita el Módulo de extracción.

## Uso

```bash
python3 main.py
```

- Elegí el **formato de codificación** en el desplegable de la pestaña "Codificar".
- Subí un archivo (arrastrándolo o con el selector) o pegá texto/código/una URL.
- Apretá "Codificar" (o "Extraer texto" en la otra pestaña).
- Copiá el resultado o descargalo como `.md`.

## Icono y lanzador en el menú

La app tiene su propio icono (`assets/icono.svg`, ya renderizado en PNG en `assets/icono-16.png` … `icono-256.png`), que se aplica automáticamente a la ventana al ejecutar `main.py`.

Para que además aparezca con su icono en el **menú de aplicaciones de Linux Mint** (buscable como "Codificador Multi-Formato"), corré una sola vez:

```bash
./instalar_icono.sh
```

Este script copia los PNG al tema de iconos `hicolor` de tu usuario y crea el lanzador en `~/.local/share/applications/`, apuntando a la ruta real donde tengas el proyecto. Se puede volver a correr sin problema si movés la carpeta del proyecto.

## Notas técnicas

- Z85 exige que el binario de entrada sea múltiplo de 4 bytes; si no lo es, se rellena con ceros al final y el resultado lo indica explícitamente.
- El prefijo Data URI (`data:mime;base64,...`) solo se agrega cuando el formato elegido es Base64 estándar, porque es el único de estos formatos reconocido como tal por HTML/navegadores.
- Mismo alcance y limitaciones del Módulo de extracción que el Convertidor Base64 original (ver su README para el detalle completo).

## Autor

**Lautaro Subeldia**
Estudiante de la Tecnicatura Universitaria en Programación — UTN, Facultad Regional Avellaneda (UTN FRA)

- GitHub: [@LautaroSantiago](https://github.com/LautaroSantiago)
- LinkedIn: [linkedin.com/in/lautaro-subeldia](https://www.linkedin.com/in/lautaro-subeldia/)

## Licencia

MIT — usalo, modificalo y compartilo libremente.
