"""
main_window.py
---------------
Arma la ventana principal: dos pestañas (Codificar / Extraer texto).
La pestaña Codificar ahora tiene un selector (combo box) para elegir
entre varios formatos de codificación, no solo Base64. La pestaña
Extraer texto funciona exactamente igual que en el Convertidor Base64
original.
"""

import base64

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from ui.widgets import ZonaDrop, PanelResultado
from core import encoder
from core.extractor import extraer_texto
from core.url_extract import descargar_pagina_como_markdown, descargar_pagina_como_bytes
from core.clipboard_detect import clasificar_contenido_pegado


class PestanaBase(Gtk.Box):
    """Contiene lo común a ambas pestañas: zona de archivo, caja de
    pegado con selector de modo para URLs, botón de procesar y el
    panel de resultado. Las subclases definen qué hacer al procesar."""

    def __init__(self, texto_boton_procesar: str):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.set_margin_top(12)
        self.set_margin_bottom(12)
        self.set_margin_start(12)
        self.set_margin_end(12)

        self._ruta_archivo_actual = None

        # --- Zona de archivo ---
        self.zona_drop = ZonaDrop(self._al_elegir_archivo)
        self.pack_start(self.zona_drop, False, False, 0)

        # --- Caja de pegado (texto / código / URL) ---
        etiqueta_pegado = Gtk.Label(label="…o pegá texto, código o una URL:")
        etiqueta_pegado.set_halign(Gtk.Align.START)
        etiqueta_pegado.get_style_context().add_class("subtitulo")
        self.pack_start(etiqueta_pegado, False, False, 0)

        self._vista_pegado = Gtk.TextView()
        self._vista_pegado.set_wrap_mode(Gtk.WrapMode.CHAR)
        self._buffer_pegado = self._vista_pegado.get_buffer()
        self._buffer_pegado.connect("changed", self._al_cambiar_pegado)

        desplazamiento_pegado = Gtk.ScrolledWindow()
        desplazamiento_pegado.set_min_content_height(90)
        desplazamiento_pegado.add(self._vista_pegado)
        self.pack_start(desplazamiento_pegado, False, False, 0)

        # --- Selector de modo para URL (solo aparece si se pegó una URL) ---
        self._caja_modo_url = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        etiqueta_modo_url = Gtk.Label(label="Se detectó una URL. ¿Qué querés hacer?")
        etiqueta_modo_url.get_style_context().add_class("subtitulo")

        self._radio_descargar = Gtk.RadioButton.new_with_label(None, "Descargar el contenido de la página")
        self._radio_solo_texto = Gtk.RadioButton.new_with_label_from_widget(
            self._radio_descargar, "Usar solo el texto del link"
        )

        self._caja_modo_url.pack_start(etiqueta_modo_url, False, False, 0)
        self._caja_modo_url.pack_start(self._radio_descargar, False, False, 0)
        self._caja_modo_url.pack_start(self._radio_solo_texto, False, False, 0)
        self._caja_modo_url.set_no_show_all(True)
        self._caja_modo_url.hide()
        self.pack_start(self._caja_modo_url, False, False, 0)

        # --- Widgets extra que cada subclase quiera agregar antes del botón ---
        self.agregar_controles_extra()

        # --- Botón de procesar ---
        self.boton_procesar = Gtk.Button(label=texto_boton_procesar)
        self.boton_procesar.get_style_context().add_class("accion-principal")
        self.boton_procesar.connect("clicked", self._al_procesar)
        self.pack_start(self.boton_procesar, False, False, 0)

        # --- Etiqueta de error (oculta salvo que algo falle) ---
        self._etiqueta_error = Gtk.Label(label="")
        self._etiqueta_error.get_style_context().add_class("mensaje-error")
        self._etiqueta_error.set_no_show_all(True)
        self._etiqueta_error.hide()
        self.pack_start(self._etiqueta_error, False, False, 0)

        # --- Resultado ---
        self.panel_resultado = PanelResultado()
        self.pack_start(self.panel_resultado, True, True, 0)

    def agregar_controles_extra(self):
        """Hook para que las subclases agreguen widgets propios (por
        ejemplo, el selector de formato en la pestaña Codificar) sin
        tener que reescribir todo __init__. Por defecto no hace nada."""
        pass

    def _al_elegir_archivo(self, ruta_archivo):
        self._ruta_archivo_actual = ruta_archivo
        self._buffer_pegado.set_text("")

    def _al_cambiar_pegado(self, _buffer):
        if self._obtener_texto_pegado():
            self._ruta_archivo_actual = None

        tipo = clasificar_contenido_pegado(self._obtener_texto_pegado())
        if tipo == "url":
            self._caja_modo_url.show()
        else:
            self._caja_modo_url.hide()

    def _obtener_texto_pegado(self) -> str:
        inicio, fin = self._buffer_pegado.get_bounds()
        return self._buffer_pegado.get_text(inicio, fin, True)

    def _mostrar_error(self, mensaje: str):
        self._etiqueta_error.set_text(mensaje)
        self._etiqueta_error.show()

    def _limpiar_error(self):
        self._etiqueta_error.set_text("")
        self._etiqueta_error.hide()

    def _al_procesar(self, _boton):
        self._limpiar_error()
        texto_pegado = self._obtener_texto_pegado()

        try:
            if self._ruta_archivo_actual:
                resultado = self.procesar_archivo(self._ruta_archivo_actual)
            elif texto_pegado.strip():
                tipo = clasificar_contenido_pegado(texto_pegado)
                if tipo == "url":
                    usar_descarga = self._radio_descargar.get_active()
                    resultado = self.procesar_url(texto_pegado.strip(), usar_descarga)
                else:
                    resultado = self.procesar_texto(texto_pegado)
            else:
                self._mostrar_error("Elegí un archivo o pegá texto/código/una URL antes de procesar.")
                return

            self.panel_resultado.mostrar_texto(resultado)

        except Exception as error:
            self._mostrar_error(f"Error: {error}")

    def procesar_archivo(self, ruta_archivo: str) -> str:
        raise NotImplementedError

    def procesar_texto(self, texto: str) -> str:
        raise NotImplementedError

    def procesar_url(self, url: str, usar_descarga: bool) -> str:
        raise NotImplementedError


class PestanaCodificar(PestanaBase):
    """Módulo 1: convierte lo que entra al formato de codificación que
    el usuario haya elegido en el selector (Base64, Base64 URL-safe,
    Hexadecimal, Base32, Base85, Z85 o ASCII85)."""

    def __init__(self):
        super().__init__(texto_boton_procesar="Codificar")

    def agregar_controles_extra(self):
        """Agrega el combo box de formato, arriba del botón de procesar."""
        caja_formato = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        etiqueta_formato = Gtk.Label(label="Formato de codificación:")
        etiqueta_formato.get_style_context().add_class("subtitulo")

        self._combo_formato = Gtk.ComboBoxText()
        for nombre_formato in encoder.FORMATOS_DISPONIBLES:
            self._combo_formato.append_text(nombre_formato)
        self._combo_formato.set_active(0)  # Base64 por defecto

        caja_formato.pack_start(etiqueta_formato, False, False, 0)
        caja_formato.pack_start(self._combo_formato, False, False, 0)
        self.pack_start(caja_formato, False, False, 0)

    def _formato_elegido(self) -> str:
        return self._combo_formato.get_active_text()

    def procesar_archivo(self, ruta_archivo: str) -> str:
        return encoder.archivo_a_texto_codificado(ruta_archivo, self._formato_elegido())

    def procesar_texto(self, texto: str) -> str:
        return encoder.texto_a_texto_codificado(texto, self._formato_elegido())

    def procesar_url(self, url: str, usar_descarga: bool) -> str:
        formato = self._formato_elegido()
        if usar_descarga:
            contenido = descargar_pagina_como_bytes(url)
            return encoder.codificar(contenido, formato)
        return encoder.texto_a_texto_codificado(url, formato)


class PestanaExtraer(PestanaBase):
    """Módulo 2: exactamente igual que en el Convertidor Base64 original,
    no cambia nada acá porque la extracción de texto es independiente
    del formato de codificación."""

    def __init__(self):
        super().__init__(texto_boton_procesar="Extraer texto")

    def procesar_archivo(self, ruta_archivo: str) -> str:
        return extraer_texto(ruta_archivo)

    def procesar_texto(self, texto: str) -> str:
        return texto.strip()

    def procesar_url(self, url: str, usar_descarga: bool) -> str:
        if usar_descarga:
            return descargar_pagina_como_markdown(url)
        return url


class VentanaPrincipal(Gtk.Window):
    def __init__(self):
        super().__init__(title="Codificador Multi-Formato")
        self.set_default_size(640, 640)
        self.set_border_width(0)

        cuaderno = Gtk.Notebook()
        cuaderno.append_page(PestanaCodificar(), Gtk.Label(label="Codificar"))
        cuaderno.append_page(PestanaExtraer(), Gtk.Label(label="Extraer texto"))

        self.add(cuaderno)
        self.connect("destroy", Gtk.main_quit)
