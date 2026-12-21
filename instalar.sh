#!/bin/sh
# Instala Cartes.app para el usuario actual.
#   ./instalar.sh                        instala o actualiza
#   ./instalar.sh --desinstalar          quita la aplicación y conserva sus datos
#   ./instalar.sh --desinstalar --todo   quita también lugares guardados, zoom y caché
set -eu

origen=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
datos=${XDG_DATA_HOME:-$HOME/.local/share}
config=${XDG_CONFIG_HOME:-$HOME/.config}
cache=${XDG_CACHE_HOME:-$HOME/.cache}
id=cartes-app
destino=$datos/cartes-app
programa=$destino/cartes_app.py
menu=$datos/applications/$id.desktop
icono=$datos/icons/hicolor/scalable/apps/cartes-app.svg

requisitos() {
    /usr/bin/python3 -c '
from PyQt6 import QtNetwork, QtWebEngineWidgets
from PyQt6.QtWebEngineCore import QWebEnginePermission' 2>/dev/null
}

comprobar() {
    requisitos && return
    if command -v dnf >/dev/null 2>&1; then
        orden="dnf install python3-pyqt6 python3-pyqt6-webengine"
    elif command -v apt >/dev/null 2>&1; then
        orden="apt install python3-pyqt6 python3-pyqt6.qtwebengine"
    elif command -v zypper >/dev/null 2>&1; then
        # En openSUSE el nombre del paquete lleva la versión de Python
        py=python$(/usr/bin/python3 -c 'import sys; print("%d%d" % sys.version_info[:2])')
        orden="zypper install $py-PyQt6 $py-PyQt6-WebEngine"
    else
        echo "Falta PyQt6 6.8 o posterior, con QtWebEngine." >&2
        exit 1
    fi
    echo "Faltan dependencias: sudo $orden"
    respuesta=n
    # Sin terminal donde responder no se instala nada
    if [ -t 0 ]; then
        printf '¿Instalarlas ahora? [S/n] '
        read -r respuesta || respuesta=n
    fi
    case "$respuesta" in
        "" | [sSyY]*) ;;
        *) echo "Instalación cancelada." >&2; exit 1 ;;
    esac
    # shellcheck disable=SC2086 # la orden debe separarse en palabras
    if ! sudo $orden || ! requisitos; then
        echo "Dependencias incompletas (se necesita PyQt6 6.8 o posterior)." >&2
        exit 1
    fi
}

entrada() {
    mkdir -p "$(dirname "$1")"
    cat > "$1" <<FIN
[Desktop Entry]
Type=Application
Name=Cartes.app
Comment=Mapas de cartes.app
Exec=/usr/bin/python3 "$programa" %u
Icon=cartes-app
Terminal=false
Categories=Network;Geography;
MimeType=x-scheme-handler/geo;
StartupWMClass=$id
FIN
}

actualizar_menu() {
    # La fecha de la carpeta invalida la caché de iconos del tema
    touch "$datos/icons/hicolor" 2>/dev/null || true
    command -v kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
}

# Enlaces geo: (por ejemplo, «Ubicación GPS» de Dolphin). Solo se asocian con
# confirmación; en cada instalación o actualización se pregunta mientras no lo estén
asociar_geo() {
    command -v xdg-mime >/dev/null 2>&1 || return 0
    actual=$(xdg-mime query default x-scheme-handler/geo 2>/dev/null || true)
    [ "$actual" = "$id.desktop" ] && return 0
    if [ ! -t 0 ]; then
        echo "Enlaces geo: sin asociar a Cartes.app (actual: ${actual:-ninguno})."
        return 0
    fi
    printf 'Abrir los enlaces geo: con Cartes.app (actual: %s)? [S/n] ' "${actual:-ninguno}"
    respuesta=n
    read -r respuesta || respuesta=n
    case "$respuesta" in
        "" | [sSyY]*) xdg-mime default "$id.desktop" x-scheme-handler/geo || true ;;
    esac
}

instalar() {
    comprobar
    install -Dm755 "$origen/bin/cartes_app.py" "$programa"
    install -Dm644 "$origen/recursos/icono/cartes-app.svg" "$destino/cartes-app.svg"
    # Si el usuario ya tiene un icono propio con ese nombre, se respeta
    [ -e "$icono" ] || install -Dm644 "$destino/cartes-app.svg" "$icono"
    # Copia para desinstalar aunque se borre el repositorio
    install -m755 "$origen/instalar.sh" "$destino/instalar.sh"
    # Commit instalado, que muestra «Acerca de». Sin Git no se anota
    rm -f "$destino/revision"
    if [ -e "$origen/.git" ]; then
        git -C "$origen" log -1 --format='%h %cs' >"$destino/revision" 2>/dev/null || true
    fi
    entrada "$menu"
    asociar_geo
    actualizar_menu

    echo "Cartes.app instalado en el menú de aplicaciones."
    echo "Desinstalación: $destino/instalar.sh --desinstalar"
}

desinstalar() {
    # El icono solo se borra si es el que instaló Cartes.app
    if [ -f "$destino/cartes-app.svg" ] && cmp -s "$destino/cartes-app.svg" "$icono"; then
        rm -f "$icono"
    fi
    # Solo se retira la asociación de geo: si apunta a esta aplicación
    mimeapps=$config/mimeapps.list
    if [ -f "$mimeapps" ]; then
        sed -i "\\#^x-scheme-handler/geo=$id.desktop\$#d" "$mimeapps"
    fi
    rm -f "$programa" "$destino/instalar.sh" "$destino/cartes-app.svg" "$destino/revision" "$menu"
    if [ "${1:-}" = "--todo" ]; then
        rm -rf "$destino" "$config/cartes-app" "$cache/cartes-app"
    fi
    actualizar_menu
    echo "Cartes.app desinstalado."
}

case "${1:-}:${2:-}" in
    :) instalar ;;
    --desinstalar:) desinstalar ;;
    --desinstalar:--todo) desinstalar --todo ;;
    *) echo "Uso: $0 [--desinstalar [--todo]]" >&2; exit 2 ;;
esac
