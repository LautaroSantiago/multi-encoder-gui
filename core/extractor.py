"""
extractor.py
------------
Módulo 2 del programa: punto de entrada único para "extraer texto plano"
de un archivo, sin importar su tipo. Decide, según la categoría del
archivo (ver mime_utils.py), a qué extractor especializado mandarlo.
"""

from core.mime_utils import categoria_de_archivo
from core.image_ocr import extraer_texto_de_imagen
from core.document_extract import extraer_documento
from core.archive_extract import extraer_zip, extraer_rar


def extraer_texto(ruta_archivo: str) -> str:
    """Recibe la ruta de un archivo cualquiera y devuelve su texto plano,
    aplicando OCR, parsers de documentos o recorrido de comprimidos según
    corresponda. Es la función que llama la interfaz gráfica."""
    categoria = categoria_de_archivo(ruta_archivo)

    if categoria == "imagen":
        return extraer_texto_de_imagen(ruta_archivo)

    if categoria == "documento":
        return extraer_documento(ruta_archivo)

    if categoria == "zip":
        return extraer_zip(ruta_archivo)

    if categoria == "rar":
        return extraer_rar(ruta_archivo)

    # Último recurso: si no reconocemos el tipo, probamos leerlo como
    # texto plano por si es algún formato de texto sin extensión típica.
    from core.document_extract import extraer_texto_plano

    return extraer_texto_plano(ruta_archivo)
