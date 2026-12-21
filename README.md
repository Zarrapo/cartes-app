# Cartes.app

Aplicación de escritorio para [cartes.app](https://cartes.app), en una ventana propia sin las barras del navegador.

## Instalación

Fedora, openSUSE, o Ubuntu y derivados, con `git`:

```bash
git clone https://github.com/Zarrapo/cartes-app.git
cd cartes-app
./instalar.sh
```

Requisitos, actualización y desinstalación: [INSTALACION.md](INSTALACION.md).

## Funciones

- Ventana sin barras ni menús del navegador.
- Instancia única.
- Geolocalización permitida solo a cartes.app.
- Enlaces de la misma ventana abiertos en ella, con los inicios de sesión guardados en el perfil; los de ventana nueva, en el navegador del sistema. `Alt+Izquierda` y `Alt+Derecha` retroceden y avanzan.
- Enlaces `geo:` (como «Ubicación GPS» de Dolphin) abiertos en el mapa.
- Tamaño y posición de la ventana recordados.
- `F1`: versión, commit, ayuda, licencia y repositorio. Atajos: [AYUDA.md](AYUDA.md).
- Zoom con `Ctrl` y la rueda, `+` o `-`, recordado entre sesiones.

## Financiación de cartes.app

Cartes.app es una aplicación independiente que muestra el sitio [cartes.app](https://cartes.app). El servicio, sus servidores y su desarrollo los sostiene el proyecto cartes.app mediante suscripciones voluntarias de 1 € al mes o 10 € al año, que desbloquean funciones adicionales (navegación, satélite y sincronización). La suscripción se gestiona en el propio sitio, desde la ventana de la aplicación.

Se recomienda considerar la suscripción para apoyar el proyecto.

## Créditos y licencia

Licencia [MIT](LICENSE), que cubre el código de este repositorio. El icono es el favicon de cartes.app; su licencia es la que fije el proyecto cartes.app. El sitio web mostrado no forma parte de este repositorio.

## Documentación técnica

[docs/REFERENCIA.md](docs/REFERENCIA.md)
