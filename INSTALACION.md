# Instalación de Cartes.app

Instalación, actualización y desinstalación para el usuario actual.

## Requisitos

| Requisito | Detalle |
| --- | --- |
| Sistema | Fedora, o Ubuntu y derivados, con KDE Plasma |
| Red | Acceso a [cartes.app](https://cartes.app) |
| Programas | PyQt6 6.8 o posterior con QtWebEngine, comprobados por el instalador |

## Instalación y actualización

```bash
./instalar.sh
```

El instalador se ejecuta sin `sudo`. Si faltan dependencias, muestra la orden que las instala y pide confirmación. La aplicación queda en el menú con el nombre **Cartes.app**. Una aplicación en ejecución conserva la versión anterior hasta que se cierra y se abre de nuevo.

## Desinstalación

La copia instalada del instalador permite desinstalar sin el repositorio.

```bash
~/.local/share/cartes-app/instalar.sh --desinstalar
```

Con `--todo` se eliminan además los datos web (lugares guardados y preferencias), el zoom guardado y la caché.
