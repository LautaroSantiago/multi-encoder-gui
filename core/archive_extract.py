"""
archive_extract.py
-------------------
Parte del Módulo 2 (extracción de texto): abre .zip y .rar, y por cada
archivo interno que reconozca (imagen, documento, texto) le aplica el
extractor correspondiente, devolviendo todo concatenado con un
encabezado que indica de qué archivo interno salió cada bloque de texto.
"""

import os
import tempfile
import zipfile

from core.mime_utils import categoria_de_archivo


def _extraer_de_archivo_interno(ruta_temporal: str) -> str:
    """Aplica el extractor que corresponda (imagen -> OCR, documento ->
    extractor de documentos) a un archivo ya extraído a disco temporal."""
    # Import acá adentro (y no arriba del archivo) para evitar
    # dependencias circulares entre extractor.py y archive_extract.py.
    from core.extractor import extraer_texto

    return extraer_texto(ruta_temporal)


def extraer_zip(ruta_archivo: str) -> str:
    """Lee el índice del .zip con zipfile (librería estándar, sin
    dependencias externas) y extrae el texto de cada archivo interno
    soportado, uno por uno, en una carpeta temporal."""
    partes = []

    with zipfile.ZipFile(ruta_archivo, "r") as zip_abierto:
        with tempfile.TemporaryDirectory() as carpeta_temporal:
            for nombre_interno in zip_abierto.namelist():
                if nombre_interno.endswith("/"):
                    continue  # es una carpeta, no un archivo

                categoria = categoria_de_archivo(nombre_interno)
                if categoria == "binario_generico":
                    # Extensión no reconocida: la salteamos para no
                    # perder tiempo/errores con binarios sin texto.
                    continue

                ruta_extraida = zip_abierto.extract(nombre_interno, carpeta_temporal)
                try:
                    texto = _extraer_de_archivo_interno(ruta_extraida)
                    partes.append(f"=== {nombre_interno} ===\n{texto}")
                except Exception as error:
                    partes.append(f"=== {nombre_interno} ===\n(No se pudo extraer: {error})")

    return "\n\n".join(partes).strip() or "(El .zip no tiene archivos con texto reconocible)"


def extraer_rar(ruta_archivo: str) -> str:
    """Igual que extraer_zip pero para .rar, usando la librería rarfile
    (requiere el binario 'unrar' o 'unar' instalado en el sistema)."""
    try:
        import rarfile
    except ImportError:
        raise RuntimeError(
            "Falta la librería rarfile. Instalala con: pip install rarfile "
            "--break-system-packages, y además: sudo apt install unrar"
        )

    partes = []

    try:
        with rarfile.RarFile(ruta_archivo) as rar_abierto:
            with tempfile.TemporaryDirectory() as carpeta_temporal:
                for nombre_interno in rar_abierto.namelist():
                    if nombre_interno.endswith("/"):
                        continue

                    categoria = categoria_de_archivo(nombre_interno)
                    if categoria == "binario_generico":
                        continue

                    rar_abierto.extract(nombre_interno, carpeta_temporal)
                    ruta_extraida = os.path.join(carpeta_temporal, nombre_interno)
                    try:
                        texto = _extraer_de_archivo_interno(ruta_extraida)
                        partes.append(f"=== {nombre_interno} ===\n{texto}")
                    except Exception as error:
                        partes.append(f"=== {nombre_interno} ===\n(No se pudo extraer: {error})")
    except rarfile.RarCannotExec:
        raise RuntimeError(
            "No se encontró el binario 'unrar'. Instalalo con: sudo apt install unrar"
        )

    return "\n\n".join(partes).strip() or "(El .rar no tiene archivos con texto reconocible)"
