"""
widgets.py
----------
Widgets reutilizables de la interfaz:
- ZonaDrop: área donde el usuario puede arrastrar y soltar un archivo,
  o hacer clic para abrir el selector de archivos tradicional.
- PanelResultado: caja de texto de solo lectura con los botones
  "Copiar al portapapeles" y "Descargar como .md", pedidos los dos.
"""

import os

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib


class ZonaDrop(Gtk.EventBox):
    """Área de arrastrar-y-soltar + botón de selección manual de archivo.
    Llama a on_archivo_elegido(ruta) apenas el usuario elige un archivo,
    ya sea soltándolo o mediante el diálogo de selección."""

    def __init__(self, on_archivo_elegido):
        super().__init__()
        self.on_archivo_elegido = on_archivo_elegido
        self.get_style_context().add_class("zona-drop")

        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        caja.set_margin_top(20)
        caja.set_margin_bottom(20)

        self.etiqueta_ruta = Gtk.Label(label="Arrastrá un archivo acá, o hacé clic para elegirlo")
        self.etiqueta_ruta.get_style_context().add_class("subtitulo")

        boton_elegir = Gtk.Button(label="Elegir archivo…")
        boton_elegir.connect("clicked", self._abrir_selector)

        caja.pack_start(self.etiqueta_ruta, False, False, 0)
        caja.pack_start(boton_elegir, False, False, 0)
        caja.set_halign(Gtk.Align.CENTER)
        self.add(caja)

        # Habilitamos que este widget reciba archivos soltados (drag & drop)
        self.drag_dest_set(
            Gtk.DestDefaults.ALL, [], Gdk.DragAction.COPY
        )
        self.drag_dest_add_uri_targets()
        self.connect("drag-data-received", self._al_soltar_archivo)

    def _abrir_selector(self, _boton):
        dialogo = Gtk.FileChooserDialog(
            title="Elegir archivo",
            parent=self.get_toplevel(),
            action=Gtk.FileChooserAction.OPEN,
        )
        dialogo.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN, Gtk.ResponseType.OK,
        )
        if dialogo.run() == Gtk.ResponseType.OK:
            self._notificar_archivo(dialogo.get_filename())
        dialogo.destroy()

    def _al_soltar_archivo(self, _widget, _contexto, _x, _y, datos, _info, tiempo):
        uris = datos.get_uris()
        if uris:
            ruta = GLib.filename_from_uri(uris[0])[0]
            self._notificar_archivo(ruta)

    def _notificar_archivo(self, ruta_archivo):
        self.etiqueta_ruta.set_text(os.path.basename(ruta_archivo))
        self.on_archivo_elegido(ruta_archivo)


class PanelResultado(Gtk.Box):
    """Caja de texto de solo lectura con el resultado final, más los
    botones de Copiar y Descargar que pediste como salida obligatoria."""

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.get_style_context().add_class("panel")

        self._vista_texto = Gtk.TextView()
        self._vista_texto.set_editable(False)
        self._vista_texto.set_wrap_mode(Gtk.WrapMode.CHAR)
        self._buffer = self._vista_texto.get_buffer()

        desplazamiento = Gtk.ScrolledWindow()
        desplazamiento.set_min_content_height(220)
        desplazamiento.add(self._vista_texto)

        fila_botones = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

        self.boton_copiar = Gtk.Button(label="Copiar al portapapeles")
        self.boton_copiar.connect("clicked", self._copiar_resultado)

        self.boton_descargar = Gtk.Button(label="Descargar como .md")
        self.boton_descargar.get_style_context().add_class("accion-principal")
        self.boton_descargar.connect("clicked", self._descargar_resultado)

        fila_botones.pack_start(self.boton_copiar, False, False, 0)
        fila_botones.pack_start(self.boton_descargar, False, False, 0)

        self.pack_start(desplazamiento, True, True, 0)
        self.pack_start(fila_botones, False, False, 0)

    def mostrar_texto(self, texto: str):
        self._buffer.set_text(texto)

    def obtener_texto(self) -> str:
        inicio, fin = self._buffer.get_bounds()
        return self._buffer.get_text(inicio, fin, True)

    def _copiar_resultado(self, _boton):
        texto = self.obtener_texto()
        portapapeles = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        portapapeles.set_text(texto, -1)
        portapapeles.store()

    def _descargar_resultado(self, _boton):
        texto = self.obtener_texto()
        if not texto:
            return

        dialogo = Gtk.FileChooserDialog(
            title="Guardar resultado",
            parent=self.get_toplevel(),
            action=Gtk.FileChooserAction.SAVE,
        )
        dialogo.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_SAVE, Gtk.ResponseType.OK,
        )
        dialogo.set_current_name("resultado.md")
        dialogo.set_do_overwrite_confirmation(True)

        if dialogo.run() == Gtk.ResponseType.OK:
            ruta_destino = dialogo.get_filename()
            with open(ruta_destino, "w", encoding="utf-8") as f:
                f.write(texto)
        dialogo.destroy()
