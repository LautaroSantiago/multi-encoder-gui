"""
clipboard_detect.py
--------------------
Detecta qué tipo de contenido pegó el usuario en la caja de texto:
una URL, un bloque de código (y de qué lenguaje), o texto plano/enunciado.
Esto se usa para decidir el flujo (¿hay que preguntar por el modo URL?
¿mostramos el lenguaje detectado?) antes de codificar/extraer.
"""

import re

PATRON_URL = re.compile(r"^\s*https?://\S+\s*$", re.IGNORECASE)


def es_url(texto: str) -> bool:
    """Devuelve True si el texto pegado es, de punta a punta, una sola URL."""
    return bool(PATRON_URL.match(texto.strip()))


def detectar_lenguaje_codigo(texto: str) -> str:
    """Intenta adivinar el lenguaje de un bloque de código pegado usando
    Pygments (el mismo motor que usa Highlight.js del lado del navegador).
    Si Pygments no está instalado, o no logra adivinar, devuelve 'texto'."""
    try:
        from pygments.lexers import guess_lexer
        from pygments.util import ClassNotFound
    except ImportError:
        return "texto"

    try:
        lexer = guess_lexer(texto)
        return lexer.name.lower()
    except ClassNotFound:
        return "texto"


def clasificar_contenido_pegado(texto: str) -> str:
    """Devuelve 'url', 'codigo' o 'texto' según lo que se haya pegado.
    Es una heurística simple: primero se descarta URL, después se le
    pregunta a Pygments si reconoce un lenguaje de programación distinto
    de texto plano genérico."""
    if not texto.strip():
        return "texto"

    if es_url(texto):
        return "url"

    lenguaje = detectar_lenguaje_codigo(texto)
    if lenguaje not in ("texto", "text only"):
        return "codigo"

    return "texto"
