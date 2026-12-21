#!/usr/bin/env python3
"""Cartes.app para Fedora/KDE: ventana web del servicio."""

import os
import re
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QEvent, QSettings, Qt, QTimer, QUrl
from PyQt6.QtGui import (QDesktopServices, QGuiApplication, QIcon, QKeySequence,
                         QShortcut)
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWebEngineCore import (QWebEnginePage, QWebEnginePermission,
                                   QWebEngineProfile)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (QApplication, QDialog, QLabel, QMainWindow,
                             QVBoxLayout)

VERSION = "1.0.0"
URL = "https://cartes.app"
REPOSITORIO = "github.com/Zarrapo/cartes-app"
APP_ID = "cartes-app"             # nombre del .desktop
APP_NAME = "cartes-app"           # dominio y aplicación de QSettings
ICON_NAME = "cartes-app"              # icono instalado en hicolor


GEO = re.compile(r"geo:(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)")


def geo_url(uri):
    """Convierte un enlace geo:lat,lon en la dirección que sitúa el punto en el mapa."""
    match = GEO.match(uri)
    if not match:
        return None
    lat, lon = float(match[1]), float(match[2])
    if abs(lat) > 90 or abs(lon) > 180:
        return None
    return f"{URL}/?clic={lat}%7C{lon}"


def revision():
    """(commit, fecha), o None si no consta."""
    anotada = Path(__file__).with_name("revision")  # la escribe instalar.sh
    raiz = Path(__file__).resolve().parents[1]
    try:
        if anotada.is_file():
            texto = anotada.read_text(encoding="utf-8")
        elif (raiz / ".git").exists():  # ejecutado desde el repositorio
            texto = subprocess.run(
                ["git", "-C", str(raiz), "log", "-1", "--format=%h %cs"],
                capture_output=True, text=True, timeout=2, check=True).stdout
        else:
            return None
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return None
    partes = texto.split()
    return tuple(partes) if len(partes) == 2 else None


# Colores del cuadro «Acerca de», en el tema claro u oscuro del sistema
OSCURO = {"fondo": "#1a1b1d", "texto": "#ececec", "enlace": "#7aa8f0"}
CLARO = {"fondo": "#ffffff", "texto": "#1f2023", "enlace": "#1f5fbf"}


class Acerca(QDialog):
    """Cuadro «Acerca de»: versión y repositorio."""

    def __init__(self, window):
        super().__init__(window, objectName="acerca")
        self.setWindowTitle("Acerca de Cartes.app")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        tipo = Qt.WindowType
        self.setWindowFlags(tipo.Dialog | tipo.CustomizeWindowHint
                            | tipo.WindowTitleHint | tipo.WindowCloseButtonHint)
        column = QVBoxLayout(self)
        column.setContentsMargins(36, 26, 36, 26)
        column.setSpacing(6)
        commit, fecha = revision() or ("", "")
        version = f"Versión {VERSION}" + (f" ({commit})<br>{fecha}" if commit else "")
        self.labels = {}
        for name, texto in (("nombre", "Cartes.app"), ("version", version),
                            ("ayuda", None), ("licencia", None),
                            ("repositorio", None)):
            label = QLabel(texto or "", objectName=name)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setOpenExternalLinks(True)  # en el navegador del sistema
            column.addWidget(label)
            self.labels[name] = label
        # De tamaño fijo: KWin no ofrece maximizar
        column.setSizeConstraint(QVBoxLayout.SizeConstraint.SetFixedSize)
        self.apply_theme()
        QGuiApplication.styleHints().colorSchemeChanged.connect(self.apply_theme)

    def apply_theme(self):
        oscuro = QGuiApplication.styleHints().colorScheme() != Qt.ColorScheme.Light
        c = OSCURO if oscuro else CLARO
        self.setStyleSheet(
            f"QDialog#acerca {{ background: {c['fondo']}; }}"
            f"QDialog#acerca QLabel {{ color: {c['texto']}; }}"
            "QDialog#acerca QLabel#nombre { font-size: 19px; font-weight: 600; }")
        for name, ruta, texto in (("ayuda", "/blob/main/AYUDA.md", "Ayuda"),
                                  ("licencia", "/blob/main/LICENSE", "Licencia MIT"),
                                  ("repositorio", "", REPOSITORIO)):
            self.labels[name].setText(
                f'<a href="https://{REPOSITORIO}{ruta}" '
                f'style="color:{c["enlace"]}">{texto}</a>')


class Popup(QWebEnginePage):
    """Página de una ventana nueva: su destino se abre en el navegador del sistema."""

    def acceptNavigationRequest(self, url, kind, is_main_frame):
        if url.scheme() in ("http", "https"):
            QDesktopServices.openUrl(url)
            QTimer.singleShot(0, self.deleteLater)
        return False


class Page(QWebEnginePage):
    """Los enlaces de la misma ventana se abren aquí, para que los inicios de
    sesión queden en el perfil; los que piden ventana nueva, en el navegador."""

    def createWindow(self, kind):
        return Popup(self.profile(), self)


class Window(QMainWindow):
    def __init__(self, profile, start=URL):
        super().__init__()
        self.setWindowTitle("Cartes.app")
        self.resize(1200, 800)
        self.settings = QSettings(APP_NAME, APP_NAME)
        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        self.zoom = self.settings.value("zoom", 1.0, type=float)

        self.view = QWebEngineView()
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.page = Page(profile, self.view)
        self.page.permissionRequested.connect(self._grant)
        self.page.fullScreenRequested.connect(self._fullscreen)
        self.view.setPage(self.page)
        self.view.loadFinished.connect(self._loaded)
        self.setCentralWidget(self.view)
        self.view.load(QUrl(start))

        QShortcut(QKeySequence("F1"), self, self.about)
        for keys, action in (("Alt+Left", QWebEnginePage.WebAction.Back),
                             ("Alt+Right", QWebEnginePage.WebAction.Forward)):
            QShortcut(QKeySequence(keys), self,
                      lambda action=action: self.page.triggerAction(action))
        for keys, step in (("Ctrl++", 0.1), ("Ctrl+=", 0.1), ("Ctrl+-", -0.1)):
            QShortcut(QKeySequence(keys), self,
                      lambda step=step: self.change_zoom(step))

    def _grant(self, permission):
        wanted = QWebEnginePermission.PermissionType.Geolocation
        if (permission.permissionType() == wanted
                and permission.origin().host() == QUrl(URL).host()):
            permission.grant()
        else:
            permission.deny()

    def _fullscreen(self, request):
        request.accept()
        if request.toggleOn():
            self.showFullScreen()
        else:
            self.showNormal()

    def _loaded(self, ok):
        if ok:
            self.view.setZoomFactor(self.zoom)
        else:
            # Al iniciar sesión la red puede no estar lista todavía.
            QTimer.singleShot(10_000, lambda: self.view.load(QUrl(URL)))

    def change_zoom(self, step):
        self.zoom = round(min(3.0, max(0.3, self.zoom + step)), 2)
        self.view.setZoomFactor(self.zoom)
        self.settings.setValue("zoom", self.zoom)

    def eventFilter(self, obj, event):
        if (event.type() == QEvent.Type.Wheel
                and event.modifiers() & Qt.KeyboardModifier.ControlModifier
                and isinstance(obj, type(self.view.focusProxy()))
                and obj.window() is self):
            delta = event.angleDelta().y()
            if delta:
                self.change_zoom(0.1 if delta > 0 else -0.1)
            return True
        return super().eventFilter(obj, event)

    def about(self):
        Acerca(self).show()

    def open_geo(self, uri):
        url = geo_url(uri)
        if url:
            self.view.load(QUrl(url))
        self.reveal()

    def reveal(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        if not self.isFullScreen():
            self.settings.setValue("geometry", self.saveGeometry())
        super().closeEvent(event)


def already_running(message):
    """Si hay otra instancia, le envía el mensaje y devuelve True."""
    socket = QLocalSocket()
    socket.connectToServer(APP_ID)
    if not socket.waitForConnected(500):
        return False
    socket.write(message)
    socket.waitForBytesWritten(500)
    socket.disconnectFromServer()
    return True


def listen(window):
    QLocalServer.removeServer(APP_ID)  # restos de un cierre brusco
    server = QLocalServer(window)
    server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    server.listen(APP_ID)

    def accept():
        connection = server.nextPendingConnection()

        def read():
            message = bytes(connection.readAll()).decode(errors="replace")
            if message.startswith("geo:"):
                window.open_geo(message)
            elif message == "show":
                window.reveal()

        connection.readyRead.connect(read)
        connection.disconnected.connect(connection.deleteLater)
        read()

    server.newConnection.connect(accept)


# El mapa exige WebGL: sin GPU compatible (máquinas virtuales, controladores
# excluidos por Chromium) se recurre al renderizado por software.
CHROMIUM_FLAGS = "--ignore-gpu-blocklist --enable-unsafe-swiftshader"


def main():
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", CHROMIUM_FLAGS)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName("Cartes.app")
    app.setDesktopFileName(APP_ID)

    uri = next((a for a in sys.argv[1:] if a.startswith("geo:")), None)
    if already_running(uri.encode() if uri else b"show"):
        return 0

    app.setWindowIcon(QIcon.fromTheme(ICON_NAME))
    profile = QWebEngineProfile("cartes", app)  # persistente: lugares y preferencias
    window = Window(profile, (uri and geo_url(uri)) or URL)
    app.installEventFilter(window)
    listen(window)
    window.show()
    code = app.exec()
    # La página debe destruirse antes que el perfil.
    window.view.setPage(None)
    window.page.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
    return code


if __name__ == "__main__":
    sys.exit(main())
