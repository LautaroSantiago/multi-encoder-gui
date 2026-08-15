"""
document_extract.py
--------------------
Parte del Módulo 2 (extracción de texto): saca el texto plano de los
formatos de oficina más comunes. Cada función está aislada para que si
falta alguna dependencia, el resto de los formatos sigan funcionando.
"""

import os


def extraer_pdf(ruta_archivo: str) -> str:
    """Extrae el texto de cada página de un PDF usando pdfplumber."""
    import pdfplumber

    partes = []
    with pdfplumber.open(ruta_archivo) as pdf:
        for numero, pagina in enumerate(pdf.pages, start=1):
            texto_pagina = pagina.extract_text() or ""
            partes.append(f"--- Página {numero} ---\n{texto_pagina}")
    return "\n\n".join(partes).strip() or "(El PDF no tiene texto extraíble, puede ser escaneado)"


def extraer_docx(ruta_archivo: str) -> str:
    """Extrae párrafos y tablas de un .docx usando python-docx."""
    import docx

    documento = docx.Document(ruta_archivo)
    partes = [parrafo.text for parrafo in documento.paragraphs if parrafo.text.strip()]

    for tabla in documento.tables:
        for fila in tabla.rows:
            celdas = [celda.text.strip() for celda in fila.cells]
            partes.append(" | ".join(celdas))

    return "\n".join(partes).strip() or "(El documento no tiene texto)"


def extraer_xlsx(ruta_archivo: str) -> str:
    """Recorre todas las hojas y celdas de un Excel con openpyxl."""
    import openpyxl

    libro = openpyxl.load_workbook(ruta_archivo, data_only=True)
    partes = []
    for nombre_hoja in libro.sheetnames:
        hoja = libro[nombre_hoja]
        partes.append(f"--- Hoja: {nombre_hoja} ---")
        for fila in hoja.iter_rows(values_only=True):
            valores = [str(celda) for celda in fila if celda is not None]
            if valores:
                partes.append(" | ".join(valores))

    return "\n".join(partes).strip() or "(El Excel está vacío)"


def extraer_pptx(ruta_archivo: str) -> str:
    """Recorre todas las diapositivas y cajas de texto con python-pptx."""
    from pptx import Presentation

    presentacion = Presentation(ruta_archivo)
    partes = []
    for numero, diapositiva in enumerate(presentacion.slides, start=1):
        partes.append(f"--- Diapositiva {numero} ---")
        for forma in diapositiva.shapes:
            if forma.has_text_frame and forma.text_frame.text.strip():
                partes.append(forma.text_frame.text)

    return "\n".join(partes).strip() or "(La presentación no tiene texto)"


def extraer_epub(ruta_archivo: str) -> str:
    """Extrae el texto de un ePub, capítulo por capítulo, con ebooklib."""
    import ebooklib
    from ebooklib import epub
    from bs4 import BeautifulSoup

    libro = epub.read_epub(ruta_archivo)
    partes = []
    for item in libro.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            sopa = BeautifulSoup(item.get_content(), "html.parser")
            texto = sopa.get_text(separator="\n").strip()
            if texto:
                partes.append(texto)

    return "\n\n".join(partes).strip() or "(El ePub no tiene texto)"


def extraer_texto_plano(ruta_archivo: str) -> str:
    """Para .txt, .md, .csv, .rtf: los lee directamente como texto,
    probando primero UTF-8 y si falla, latin-1 (por archivos viejos)."""
    for codificacion in ("utf-8", "latin-1"):
        try:
            with open(ruta_archivo, "r", encoding=codificacion) as f:
                return f.read().strip()
        except UnicodeDecodeError:
            continue
    raise RuntimeError("No se pudo leer el archivo como texto")


# Mapa de extensión -> función extractora, usado por core/extractor.py
EXTRACTORES_POR_EXTENSION = {
    ".pdf": extraer_pdf,
    ".docx": extraer_docx,
    ".xlsx": extraer_xlsx,
    ".pptx": extraer_pptx,
    ".epub": extraer_epub,
    ".txt": extraer_texto_plano,
    ".md": extraer_texto_plano,
    ".csv": extraer_texto_plano,
}


def extraer_documento(ruta_archivo: str) -> str:
    """Punto de entrada único: elige la función correcta según la
    extensión del archivo."""
    extension = os.path.splitext(ruta_archivo)[1].lower()
    funcion = EXTRACTORES_POR_EXTENSION.get(extension)

    if funcion is None:
        # Si no reconocemos la extensión, probamos como texto plano
        # como último recurso antes de rendirnos.
        return extraer_texto_plano(ruta_archivo)

    return funcion(ruta_archivo)
