# ARA 1806 · Walking Route Planner

[English](README.md) · [Português](README.pt-BR.md) · **Español**

![ARA 1806 Walking Route Planner demo](assets/demo.gif)

<img src="assets/logo.svg" alt="ARA 1806 logo" width="96" align="left">

**Una ruta contada en huellas: sombra, iluminación, aceras y descansos puntuados tramo a tramo.**

<br clear="left">

![ARA 1806 page](assets/print.png)

## Qué hace

- **Ruta tramo a tramo** — describe cada tramo (distancia, sombra, iluminación, acera, pendiente, descanso) y recibe el tiempo de caminata ajustado por las subidas.
- **Puntuaciones de sombra y seguridad** — sombra ponderada por distancia e índice de seguridad de iluminación, aceras y sombra, además de la nota general de la ruta.
- **Avisos de distancia sin descanso** — señala tramos largos sin banco, poca sombra, subidas empinadas, tramos oscuros y falta de acera antes de salir.
- **Página de huellas trilingüe** — interfaz completa en inglés, portugués y español, con la elección guardada en esta máquina.

## Demo

Demo determinista sin conexión (datos ficticios fijos). Ejecútala con:

```sh
./bin/ara1806 demo
```

```text
ARA 1806 Walking Route Planner — demo (5 segments)
Elm Street          600 m    7.7 min  shade 70%
Market Square       450 m    5.6 min  shade 35%
Riverside Path     1100 m   14.6 min  shade 85%
Hill Steps          380 m    6.5 min  shade 55%
Old Town Lane       520 m    7.1 min  shade 60%
total 3.05 km in 42 min, shade 67%, safety 74, route score 64
warnings: long_no_rest, steep, no_sidewalk
```

Gráfico generado por la propia herramienta (comando `grafico`, determinista byte a byte):

![ARA 1806 chart](assets/grafico.svg)

## Cómo ejecutarlo

Cero dependencias — solo la biblioteca estándar de Python. La página sirve únicamente en `127.0.0.1:18060`:

```sh
./bin/ara1806 serve   # http://127.0.0.1:18060
```

CLI: `demo`, `plan exemplo/route.json`, `grafico [ruta]`, `serve`, `--version`. La `demo` acepta `--lang en|pt|es` en el encabezado.

## API

`GET /api/health` → JSON de salud · `GET /api/demo` → resultado de la demo · `POST /api/plan` con cuerpo JSON como `exemplo/route.json` → JSON de resultado.

## Pruebas

```sh
make check
```

Las pruebas cubren las matemáticas del dominio, la API HTTP y los tres idiomas (mismo conjunto de claves i18n en EN/PT/ES, selector de idioma, tres README enlazados).

## Privacidad

Todo se ejecuta en tu máquina. Sin cuenta, sin telemetría, sin red externa, sin CDN. La única preferencia guardada es el idioma, en el localStorage del navegador.

## Límites honestos

Límites honestos: las puntuaciones vienen solo de los tramos que describes — este planificador no tiene mapa ni condiciones en vivo y no puede juzgar si una calle es realmente segura. Trata los avisos como invitaciones a revisar la ruta tú mismo, sobre todo de noche.

## Licencia

MIT © 2026 allyxzs. Ver [LICENSE](LICENSE).
