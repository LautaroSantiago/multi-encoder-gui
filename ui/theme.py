"""
theme.py
--------
Define la paleta de colores y el CSS que le da a la app la misma estética
que Arkhas / redshift-gui / nfs-gui / sysdoctor-gui / clipboard-gui / notes-gui:
fondo verde oscuro y acento verde brillante.
"""

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

# Colores base reutilizados en todos tus programas anteriores
COLOR_FONDO = "#11261E"
COLOR_FONDO_PANEL = "#16332A"
COLOR_ACENTO = "#3ea86b"
COLOR_ACENTO_HOVER = "#4fc784"
COLOR_TEXTO = "#e6f2ea"
COLOR_TEXTO_SECUNDARIO = "#9fc4ac"
COLOR_BORDE = "#2a4a3c"
COLOR_ERROR = "#e07a5f"

# CSS de GTK3 para toda la aplicación
CSS = f"""
window {{
    background-color: {COLOR_FONDO};
}}

.panel {{
    background-color: {COLOR_FONDO_PANEL};
    border: 1px solid {COLOR_BORDE};
    border-radius: 8px;
    padding: 10px;
}}

label {{
    color: {COLOR_TEXTO};
}}

.subtitulo {{
    color: {COLOR_TEXTO_SECUNDARIO};
    font-size: 11px;
}}

.zona-drop {{
    background-color: {COLOR_FONDO_PANEL};
    border: 2px dashed {COLOR_BORDE};
    border-radius: 10px;
}}

.zona-drop:hover {{
    border-color: {COLOR_ACENTO};
}}

button {{
    background-color: {COLOR_FONDO_PANEL};
    color: {COLOR_TEXTO};
    border: 1px solid {COLOR_BORDE};
    border-radius: 6px;
    padding: 6px 12px;
}}

button:hover {{
    background-color: {COLOR_BORDE};
    border-color: {COLOR_ACENTO};
}}

button.accion-principal {{
    background-color: {COLOR_ACENTO};
    color: {COLOR_FONDO};
    font-weight: bold;
}}

button.accion-principal:hover {{
    background-color: {COLOR_ACENTO_HOVER};
}}

textview, entry {{
    background-color: {COLOR_FONDO};
    color: {COLOR_TEXTO};
    border: 1px solid {COLOR_BORDE};
    border-radius: 6px;
    caret-color: {COLOR_ACENTO};
}}

notebook tab {{
    background-color: {COLOR_FONDO_PANEL};
    color: {COLOR_TEXTO_SECUNDARIO};
    padding: 6px 14px;
}}

notebook tab:checked {{
    background-color: {COLOR_ACENTO};
    color: {COLOR_FONDO};
}}

.mensaje-error {{
    color: {COLOR_ERROR};
}}
"""


def aplicar_tema():
    """Carga el CSS global y lo aplica a toda la pantalla (todas las ventanas)."""
    proveedor = Gtk.CssProvider()
    proveedor.load_from_data(CSS.encode("utf-8"))
    pantalla = Gdk.Screen.get_default()
    Gtk.StyleContext.add_provider_for_screen(
        pantalla, proveedor, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )
