"""
encoder.py
----------
Módulo 1: codificación binaria, pero a diferencia del Convertidor Base64
original, acá el usuario puede elegir ENTRE VARIOS FORMATOS de
codificación, no solo Base64. Cada formato tiene su propia función de
codificación, y todas reciben bytes y devuelven un string.
"""

import base64

from core.mime_utils import detectar_mime

# Alfabeto oficial de Z85 (el que usa ZeroMQ). No es el mismo que el
# "Base85" de la librería estándar de Python (ese es RFC 1924).
_ALFABETO_Z85 = (
    "0123456789abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?&<>()[]{}@%$#"
)


def codificar_base64(datos: bytes) -> str:
    """Base64 estándar (el mismo formato del Convertidor Base64 original)."""
    return base64.b64encode(datos).decode("ascii")


def codificar_base64_url_safe(datos: bytes) -> str:
    """Base64 URL-safe: reemplaza '+' y '/' por '-' y '_' para que el
    resultado se pueda pegar directo en una URL sin escapar caracteres."""
    return base64.urlsafe_b64encode(datos).decode("ascii")


def codificar_hexadecimal(datos: bytes) -> str:
    """Cada byte como dos dígitos hexadecimales, en minúscula."""
    return datos.hex()


def codificar_base32(datos: bytes) -> str:
    """Base32: alfabeto de 32 símbolos, más largo que Base64 pero solo
    usa mayúsculas y números (útil cuando el sistema destino no distingue
    mayúsculas de minúsculas, por ejemplo algunos lectores de códigos)."""
    return base64.b32encode(datos).decode("ascii")


def codificar_ascii85(datos: bytes) -> str:
    """ASCII85 (Adobe): más compacto que Base64 (~25% de overhead en vez
    de ~33%). Es el formato que usa internamente PostScript/PDF."""
    return base64.a85encode(datos).decode("ascii")


def codificar_base85(datos: bytes) -> str:
    """Base85 según RFC 1924 (el que trae la librería estándar de Python
    como base64.b85encode). Distinto alfabeto al Z85 de abajo."""
    return base64.b85encode(datos).decode("ascii")


def codificar_z85(datos: bytes) -> str:
    """Z85, el formato Base85 definido por ZeroMQ, pensado para
    transmitir binarios pesados de forma más compacta que Base64.
    Z85 exige que la cantidad de bytes sea múltiplo de 4: si no lo es,
    se rellena con ceros al final y se avisa en el resultado (el
    relleno no forma parte del contenido original)."""
    relleno = (-len(datos)) % 4
    datos_con_relleno = datos + b"\x00" * relleno

    grupos = []
    for inicio in range(0, len(datos_con_relleno), 4):
        bloque = datos_con_relleno[inicio:inicio + 4]
        valor = int.from_bytes(bloque, byteorder="big")

        caracteres_grupo = ""
        for _ in range(5):
            caracteres_grupo = _ALFABETO_Z85[valor % 85] + caracteres_grupo
            valor //= 85
        grupos.append(caracteres_grupo)

    resultado = "".join(grupos)
    if relleno:
        resultado += f"\n\n_(se agregaron {relleno} bytes de relleno en 0 para completar múltiplos de 4 requeridos por Z85)_"
    return resultado


# Mapa central: nombre visible en el selector de la interfaz -> función
# de codificación. Todo lo demás (combo box, lógica de "cuál está
# elegida") se arma dinámicamente a partir de este diccionario.
FORMATOS_DISPONIBLES = {
    "Base64": codificar_base64,
    "Base64 URL-safe": codificar_base64_url_safe,
    "Hexadecimal": codificar_hexadecimal,
    "Base32": codificar_base32,
    "Base85 (RFC 1924)": codificar_base85,
    "Z85 (ZeroMQ)": codificar_z85,
    "ASCII85": codificar_ascii85,
}


def codificar(datos: bytes, nombre_formato: str) -> str:
    """Punto de entrada único: codifica los bytes con el formato elegido
    por nombre visible (la clave de FORMATOS_DISPONIBLES)."""
    funcion = FORMATOS_DISPONIBLES.get(nombre_formato)
    if funcion is None:
        raise ValueError(f"Formato de codificación desconocido: {nombre_formato}")
    return funcion(datos)


def archivo_a_texto_codificado(ruta_archivo: str, nombre_formato: str) -> str:
    """Lee un archivo y lo codifica en el formato elegido. Para Base64 y
    Base64 URL-safe se antepone el prefijo Data URI (data:mime;base64,...)
    igual que en el Convertidor Base64 original; para el resto de los
    formatos no aplica ese prefijo porque no es un estándar reconocido
    por navegadores/HTML."""
    with open(ruta_archivo, "rb") as f:
        contenido_binario = f.read()

    resultado = codificar(contenido_binario, nombre_formato)

    if nombre_formato == "Base64":
        mime = detectar_mime(ruta_archivo)
        return f"data:{mime};base64,{resultado}"

    return resultado


def texto_a_texto_codificado(texto: str, nombre_formato: str) -> str:
    """Codifica un texto/código/URL pegado (UTF-8) en el formato elegido."""
    return codificar(texto.encode("utf-8"), nombre_formato)
