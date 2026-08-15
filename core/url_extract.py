"""
url_extract.py
---------------
Parte del Módulo 2 (extracción de texto), y también usado en Módulo 1
cuando el usuario elige "descargar el contenido" de una URL pegada.
Descarga el HTML de una URL, saca scripts/estilos y lo convierte a
Markdown legible.
"""

import requests
from bs4 import BeautifulSoup
import html2text


def descargar_pagina_como_markdown(url: str, tiempo_limite: int = 10) -> str:
    """Descarga la URL, limpia el HTML (saca <script> y <style>) y lo
    convierte a texto Markdown estructurado con html2text."""
    encabezados = {"User-Agent": "Mozilla/5.0 (compatible; ConvertidorBase64/1.0)"}

    try:
        respuesta = requests.get(url, timeout=tiempo_limite, headers=encabezados)
        respuesta.raise_for_status()
    except requests.RequestException as error:
        raise RuntimeError(f"No se pudo descargar la URL: {error}")

    sopa = BeautifulSoup(respuesta.text, "html.parser")

    # Sacamos scripts y estilos para que no ensucien el texto final
    for etiqueta in sopa(["script", "style"]):
        etiqueta.decompose()

    conversor = html2text.HTML2Text()
    conversor.ignore_links = False
    conversor.ignore_images = True
    conversor.body_width = 0  # no cortar líneas artificialmente

    markdown = conversor.handle(str(sopa))
    return markdown.strip() or "(La página no tiene contenido de texto)"


def descargar_pagina_como_bytes(url: str, tiempo_limite: int = 10) -> bytes:
    """Descarga la URL en crudo (bytes), para cuando en Módulo 1 se
    quiere convertir el contenido descargado directamente a Base64
    (por ejemplo si la URL apunta a una imagen o un PDF)."""
    encabezados = {"User-Agent": "Mozilla/5.0 (compatible; ConvertidorBase64/1.0)"}
    try:
        respuesta = requests.get(url, timeout=tiempo_limite, headers=encabezados)
        respuesta.raise_for_status()
    except requests.RequestException as error:
        raise RuntimeError(f"No se pudo descargar la URL: {error}")
    return respuesta.content
