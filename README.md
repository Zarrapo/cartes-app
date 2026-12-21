# Cartes.app

Aplicación de escritorio para [cartes.app](https://cartes.app), en una ventana propia sin las barras del navegador.

## Instalación

Fedora, o Ubuntu y derivados, con `git`:

```bash
git clone git@rea.ordiales.lan:german/cartes-app.git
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
- `F1`: versión, commit, ayuda y repositorio. Atajos: [AYUDA.md](AYUDA.md).
- Zoom con `Ctrl` y la rueda, `+` o `-`, recordado entre sesiones.

## Documentación técnica

[docs/REFERENCIA.md](docs/REFERENCIA.md)
