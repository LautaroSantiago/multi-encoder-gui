"""
mime_utils.py
-------------
Utilidades para detectar el tipo MIME de un archivo y clasificarlo en una
categoría interna (imagen, documento, comprimido, etc.) que usan tanto el
Módulo 1 (codificación) como el Módulo 2 (extracción).
"""

import mimetypes
import os

# Intentamos usar python-magic (más preciso, lee la cabecera real del
# archivo). Si no está instalado, caemos al módulo mimetypes de la
# librería estándar, que solo mira la extensión.
try:
    import magic  # python-magic

    _TIENE_MAGIC = True
    _DETECTOR = magic.Magic(mime=True)
except ImportError:
    _TIENE_MAGIC = False
    _DETECTOR = None

# Extensiones que consideramos "documento de oficina / texto estructurado"
EXTENSIONES_DOCUMENTO = {
    ".pdf", ".docx", ".doc", ".odt", ".xlsx", ".xls", ".ods",
    ".pptx", ".ppt", ".odp", ".txt", ".md", ".csv", ".epub", ".rtf",
}

# Extensiones de imagen soportadas para OCR
EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".gif"}

# Extensiones de archivos comprimidos
EXTENSIONES_COMPRIMIDO = {".zip", ".rar", ".7z"}


def detectar_mime(ruta_archivo: str) -> str:
    """Devuelve el tipo MIME de un archivo, usando python-magic si está
    disponible y si no, adivinando por la extensión."""
    if _TIENE_MAGIC:
        try:
            return _DETECTOR.from_file(ruta_archivo)
        except Exception:
            pass  # si magic falla por algún motivo, seguimos con el fallback

    tipo, _ = mimetypes.guess_type(ruta_archivo)
    return tipo or "application/octet-stream"


def categoria_de_archivo(ruta_archivo: str) -> str:
    """Clasifica el archivo en una categoría interna simple, usada para
    decidir qué extractor de texto aplicarle en el Módulo 2."""
    extension = os.path.splitext(ruta_archivo)[1].lower()

    if extension in EXTENSIONES_IMAGEN:
        return "imagen"
    if extension == ".zip":
        return "zip"
    if extension == ".rar":
        return "rar"
    if extension in EXTENSIONES_DOCUMENTO:
        return "documento"
    return "binario_generico"
