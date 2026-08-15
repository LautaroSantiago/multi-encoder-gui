#!/usr/bin/env bash
# instalar_icono.sh
# ------------------
# Instala el icono de la app en el tema de iconos del usuario (hicolor)
# en todos los tamaños estándar, y crea el lanzador en el menú de
# aplicaciones de Linux Mint (MATE) apuntando a la ubicación real del
# proyecto en este equipo. Se puede correr las veces que haga falta.

set -e

RUTA_PROYECTO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CARPETA_ICONOS="$HOME/.local/share/icons/hicolor"
CARPETA_LANZADORES="$HOME/.local/share/applications"

echo "Instalando iconos en $CARPETA_ICONOS ..."
for tam in 16 24 32 48 64 128 256; do
    destino="$CARPETA_ICONOS/${tam}x${tam}/apps"
    mkdir -p "$destino"
    cp "$RUTA_PROYECTO/assets/icono-${tam}.png" "$destino/multi-encoder-gui.png"
done

echo "Creando lanzador en $CARPETA_LANZADORES ..."
mkdir -p "$CARPETA_LANZADORES"
sed "s#__RUTA_PROYECTO__#$RUTA_PROYECTO#g" \
    "$RUTA_PROYECTO/assets/multi-encoder-gui.desktop" \
    > "$CARPETA_LANZADORES/multi-encoder-gui.desktop"
chmod +x "$CARPETA_LANZADORES/multi-encoder-gui.desktop"

# Refrescamos las cachés para que el nuevo icono/lanzador aparezcan ya
# mismo, sin tener que cerrar sesión.
gtk-update-icon-cache -f -t "$CARPETA_ICONOS" 2>/dev/null || true
update-desktop-database "$CARPETA_LANZADORES" 2>/dev/null || true

echo "Listo. Buscá 'Codificador Multi-Formato' en el menú de aplicaciones."
