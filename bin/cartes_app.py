#!/usr/bin/env python3
"""Cartes.app para Fedora/KDE: ventana web del servicio."""

import re
import sys

from PyQt6.QtCore import QEvent, QSettings, Qt, QTimer, QUrl
from PyQt6.QtGui import QDesktopServices, QIcon, QKeySequence, QShortcut
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWebEngineCore import (QWebEnginePage, QWebEnginePermission,
                                   QWebEngineProfile)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication, QMainWindow

URL = "https://cartes.app"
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


class Page(QWebEnginePage):
    """Abre en el navegador del sistema los enlaces a otros sitios."""

    def acceptNavigationRequest(self, url, kind, is_main_frame):
        if (is_main_frame and url.host() != QUrl(URL).host()
                and kind == QWebEnginePage.NavigationType.NavigationTypeLinkClicked):
            QDesktopServices.openUrl(url)
            return False
        return super().acceptNavigationRequest(url, kind, is_main_frame)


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


def main():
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
