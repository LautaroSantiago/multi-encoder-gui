"""
image_ocr.py
------------
Parte del Módulo 2 (extracción de texto): usa Tesseract OCR para leer el
texto que aparece dentro de una imagen (.jpg, .png, .webp, .bmp, etc.).
Requiere el binario del sistema 'tesseract-ocr' instalado (ver README).
"""

from PIL import Image
import pytesseract


def extraer_texto_de_imagen(ruta_imagen: str, idiomas: str = "spa+eng") -> str:
    """Aplica OCR sobre la imagen y devuelve el texto reconocido.
    idiomas="spa+eng" le pide a Tesseract que intente reconocer tanto
    español como inglés, que es lo más común en capturas de pantalla y
    fotos de documentos."""
    try:
        imagen = Image.open(ruta_imagen)
    except Exception as error:
        raise RuntimeError(f"No se pudo abrir la imagen: {error}")

    try:
        texto = pytesseract.image_to_string(imagen, lang=idiomas)
    except pytesseract.TesseractNotFoundError:
        raise RuntimeError(
            "No se encontró el binario 'tesseract'. Instalalo con: "
            "sudo apt install tesseract-ocr tesseract-ocr-spa"
        )

    texto = texto.strip()
    return texto if texto else "(No se detectó texto en la imagen)"
