# Referencia técnica de Cartes.app

Aplicación de escritorio que muestra [cartes.app](https://cartes.app) en una ventana propia. Python, PyQt6 y QtWebEngine.

## Componentes

| Componente | Función |
| --- | --- |
| `bin/cartes_app.py` | Aplicación |
| `recursos/icono/cartes-app.svg` | Icono |
| `instalar.sh` | Instalación y desinstalación ([INSTALACION.md](../INSTALACION.md)) |

Dentro de la aplicación:

| Elemento | Responsabilidad |
| --- | --- |
| `Page` | Apertura de enlaces externos en el navegador del sistema |
| `Window` | Vista web, permisos, pantalla completa, zoom y geometría |
| `already_running`, `listen` | Instancia única mediante un socket local |
| `main` | Perfil web y arranque |

## Funcionamiento

- El perfil `cartes` es persistente y conserva los datos web de la página.
- El permiso de geolocalización se concede únicamente al host de cartes.app; los demás permisos se deniegan.
- Una carga fallida se reintenta cada 10 segundos.
- La instancia única usa un `QLocalServer`: las siguientes instancias envían `show` y terminan.
- Cerrar la ventana termina la aplicación.

## Criterios de diseño

- La web no se modifica: sin scripts inyectados.
- Sin bandeja ni avisos: cartes.app no emite notificaciones y la aplicación no queda residente.
- La instalación es por usuario; `sudo` solo interviene en las dependencias.
- El icono es propio del repositorio, sin descarga del servidor.

## Limitaciones

- Sin descarga de archivos.
- La geolocalización depende de los servicios de ubicación del sistema.
- Comportamiento de la geolocalización y de la pantalla completa: no verificado.

## Implementación actual

| Dato | Valor |
| --- | --- |
| Sitio | `URL` en `bin/cartes_app.py` |
| Identificadores | `APP_ID`, `APP_NAME` e `ICON_NAME` en `bin/cartes_app.py` |
| Programa instalado | `~/.local/share/cartes-app/` |
| Datos web | `~/.local/share/cartes-app/QtWebEngine/` |
| Ajustes | `~/.config/cartes-app/cartes-app.conf` |
