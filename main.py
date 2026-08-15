#!/usr/bin/env python3
"""
main.py
-------
Punto de entrada del Codificador Multi-Formato. Aplica el tema visual y
lanza la ventana principal con las pestañas Codificar / Extraer texto.
"""

import os

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from ui.theme import aplicar_tema
from ui.main_window import VentanaPrincipal

# Ruta al icono de la app (assets/icono-256.png), calculada a partir de
# la ubicación de este archivo para que funcione sin importar desde
# dónde se ejecute el programa.
RUTA_ICONO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "icono-256.png")


def main():
    aplicar_tema()

    # set_default_icon aplica el icono a TODAS las ventanas de la app
    # (incluye los diálogos de "Elegir archivo" / "Guardar resultado").
    if os.path.exists(RUTA_ICONO):
        Gtk.Window.set_default_icon_from_file(RUTA_ICONO)

    ventana = VentanaPrincipal()
    ventana.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
