# Referencia técnica de Cartes.app

Aplicación de escritorio que muestra [cartes.app](https://cartes.app) en una ventana propia. Python, PyQt6 y QtWebEngine.

## Componentes

| Componente | Función |
| --- | --- |
| `bin/cartes_app.py` | Aplicación |
| `recursos/icono/cartes-app.svg` | Icono |
| `LICENSE` | Licencia MIT |
| `AYUDA.md` | Atajos y funcionamiento, enlazada desde «Acerca de» |
| `instalar.sh` | Instalación y desinstalación ([INSTALACION.md](../INSTALACION.md)) |

Dentro de la aplicación:

| Elemento | Responsabilidad |
| --- | --- |
| `Page`, `Popup` | Enlaces de la misma ventana en la aplicación; los de ventana nueva, en el navegador del sistema |
| `Acerca` | Cuadro «Acerca de» (`F1`): versión, commit, ayuda, licencia y repositorio |
| `Window` | Vista web, permisos, pantalla completa, zoom y geometría |
| `already_running`, `listen` | Instancia única mediante un socket local |
| `main` | Perfil web y arranque |

## Funcionamiento

- El perfil `cartes` es persistente y conserva los datos web de la página.
- El permiso de geolocalización se concede únicamente al host de cartes.app; los demás permisos se deniegan.
- Una carga fallida se reintenta cada 10 segundos.
- La instancia única usa un `QLocalServer`: las siguientes instancias envían `show` y terminan.
- Cerrar la ventana termina la aplicación.
- El commit de «Acerca de» procede del archivo `revision`, que escribe el instalador junto al programa, o de `git log` si se ejecuta desde el repositorio. La versión es `VERSION` en `bin/cartes_app.py`.
- En un equipo de desarrollo, el lanzador puede ejecutar `bin/cartes_app.py` del repositorio en lugar de la copia instalada (`Exec=python3 <repositorio>/bin/cartes_app.py %u`). «Acerca de» muestra entonces siempre el commit actual, sin un archivo `revision` que pueda quedar desactualizado. El perfil y los ajustes mantienen su ubicación. Una nueva instalación sustituye ese lanzador por el de la copia instalada, y la desinstalación lo elimina.
- Enlaces `geo:lat,lon` (por ejemplo, «Ubicación GPS» en las propiedades de Dolphin): el lanzador declara el esquema `x-scheme-handler/geo` y el instalador lo asocia a la aplicación solo con confirmación del usuario y vuelve a preguntar en cada instalación mientras no esté asociado. El punto se abre con `?clic=lat|lon`, que sitúa un marcador y centra el mapa. Con la aplicación abierta, el enlace llega a esa instancia por el socket local. El manejador `geo` del sistema (`kde-geo-uri-handler`, de KDE) usa `?geo=`, que cartes.app no interpreta según su código fuente.
- La desinstalación elimina la asociación de `geo` solo si apunta a esta aplicación.

## Criterios de diseño

- La web no se modifica: sin scripts inyectados.
- Sin bandeja ni avisos: cartes.app no emite notificaciones y la aplicación no queda residente.
- Chromium se inicia con `--ignore-gpu-blocklist --enable-unsafe-swiftshader` (`CHROMIUM_FLAGS`), salvo que `QTWEBENGINE_CHROMIUM_FLAGS` ya esté definida: el mapa requiere WebGL y sin ellas no funciona en equipos sin GPU compatible, como las máquinas virtuales. Sin GPU, el renderizado por software es más lento.
- La instalación es por usuario; `sudo` solo interviene en las dependencias.
- El icono es el favicon de cartes.app, incluido en el repositorio sin descarga del servidor.
- Un icono del usuario con el mismo nombre en `hicolor` se respeta: el instalador no lo sustituye y la desinstalación solo borra el que coincide con la copia instalada.
- Tras instalar o desinstalar, el instalador actualiza la fecha de la carpeta `hicolor` del usuario y regenera la caché del menú, para que el icono se muestre sin reiniciar la sesión.

## Limitaciones

- Sin descarga de archivos.
- La geolocalización depende de los servicios de ubicación del sistema.
- Comportamiento de la geolocalización y de la pantalla completa: no verificado.

## Implementación actual

| Dato | Valor |
| --- | --- |
| Sitio | `URL` en `bin/cartes_app.py` |
| Repositorio mostrado | `REPOSITORIO` en `bin/cartes_app.py` |
| Identificadores | `APP_ID`, `APP_NAME` e `ICON_NAME` en `bin/cartes_app.py` |
| Programa instalado | `~/.local/share/cartes-app/` |
| Datos web | `~/.local/share/cartes-app/QtWebEngine/` |
| Ajustes | `~/.config/cartes-app/cartes-app.conf` |
