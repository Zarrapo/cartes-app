# Instalación de Cartes.app

Instalación, actualización y desinstalación para el usuario actual.

## Requisitos

| Requisito | Detalle |
| --- | --- |
| Sistema | Fedora, openSUSE, o Ubuntu y derivados, con KDE Plasma |
| Red | Acceso a [cartes.app](https://cartes.app) |
| Programas | `git`; PyQt6 6.8 o posterior con QtWebEngine, que el instalador comprueba |

## Instalación

```bash
git clone https://github.com/Zarrapo/cartes-app.git
cd cartes-app
./instalar.sh
```

El instalador se ejecuta sin `sudo`. Si faltan dependencias, muestra la orden que las instala y pide confirmación. La aplicación queda en el menú con el nombre **Cartes.app**.

## Actualización

Desde la carpeta del repositorio:

```bash
git pull && ./instalar.sh
```

Una aplicación en ejecución conserva la versión anterior hasta que se cierra y se abre de nuevo.

## Desinstalación

La copia instalada del instalador permite desinstalar sin el repositorio.

```bash
~/.local/share/cartes-app/instalar.sh --desinstalar
```

Con `--todo` se eliminan además los datos web (lugares guardados y preferencias), el zoom guardado y la caché.

### Efecto sobre los ajustes del usuario

| Elemento | Instalación | Desinstalación |
| --- | --- | --- |
| Enlaces `geo:` | Con confirmación del usuario, Cartes.app pasa a ser el manejador predeterminado en `~/.config/mimeapps.list` | Se eliminan las líneas de Cartes.app |
| Icono en `hicolor` | Un icono del usuario con el mismo nombre se respeta | Se elimina solo si coincide con el instalado |
| Datos, zoom y caché | Se crean al usar la aplicación | Se conservan; `--todo` los elimina |

Sin una asociación previa de `geo:` en `mimeapps.list`, la desinstalación deja el archivo como estaba. Con una asociación previa propia del usuario y la confirmación afirmativa, la instalación la sustituye y la desinstalación no la repone: el manejador pasa a ser el predeterminado del sistema.

La asociación de `geo:` nunca se modifica sin confirmación. El instalador pregunta, mostrando el manejador actual, en cada instalación o actualización mientras Cartes.app no sea el manejador. Sin terminal, o con respuesta negativa, no cambia nada.
