# CLAUDE.md — Patrulla Avilés

Contexto para Claude Code. Responde siempre **en español**.

## Qué es
Juego web pixel art (vista cenital 3/4 estilo RPG, original) para **opositores a Policía Local en Asturias**: aprender el callejero de Avilés y practicar procedimientos policiales. El usuario prepara la oposición; prioriza el valor didáctico (normativa, procedimientos) y la claridad en móvil.

## Cómo está montado
- `index.html`: el juego **compilado**, autocontenido (mapa, sprites y datos embebidos en base64). Es lo que sirve GitHub Pages. **No se edita a mano**: se regenera.
- `src/game_template.html`: el código real del juego (HTML + CSS + JS en un solo archivo) con marcadores `__TILES__`, `__MAPSMALL__`, `__TILEPX__`, `__SHEETS__`, `__ROADS__`, `__SIGNMETA__`, `__URBMETA__`, `__FXMETA__`, `__ICONS__`, `__DATA__`.
- `tools/fill.py`: rellena la plantilla → `index.html`. Ejecutar siempre tras cambiar la plantilla, el mapa o los sprites.
- Todos los comandos se lanzan **desde la raíz del repo**.

### Flujo de trabajo
| Cambio | Comandos |
|---|---|
| Solo lógica/UI del juego | editar `src/game_template.html` → `python tools/fill.py` |
| Mapa (calles, casas, render) | `python tools/build_rpg.py` → `python tools/signs_export.py` → `python tools/fill.py` |
| Solo aspecto del mapa | `python tools/render_hd.py` (usa `build/layout.pkl` de la última build) → `python tools/fill.py` |
| Sprites | el script `tools/spritesN.py` correspondiente → `python tools/fill.py` |

### Pipeline del mapa
1. `tools/build_map.py` (lo ejecuta `build_rpg.py`): parsea `osm/map.osm` (OpenStreetMap, ODbL), proyecta a **2 px/m** (`PPM`), filtra y simplifica calles con `tools/schematize.py` (solo horizontales/verticales, menos calles), raster de clases `C` (GROUND, GRASS, WATER, PITCH, PARK, PLAZA, ROAD, PATH, BUILD, RAIL, COURT, HARD, STAND), áreas cuantizadas a bloques de 8 px, rejilla de nombres de calle, POIs, comercios.
2. `tools/build_rpg.py`: estadio con gradas y puertas, casas escalonadas en rejilla (16×26 px) en los frentes de calle, landmarks (iglesia Santo Tomás de Canterbury, Ayuntamiento recto, polideportivo), colisión (celda 4 px), grafo de tráfico `osm/roads.json`, `osm/data.json`. Guarda `build/layout.pkl` y llama a `render_hd.py`.
3. `tools/render_hd.py`: dibuja el mapa a **2×** (4 px/m, `SS=2`) con delineado oscuro → `osm/map_rpg.png` (11670×6908, paleta 256). Las coordenadas del mundo del juego siguen siendo las de 2 px/m; `fill.py` corta el PNG en teselas de 1024 px y las coloca a escala ½.
4. `tools/signs_export.py`: señales (ceda, stop, semáforo, paso de peatones) desde nodos OSM, ajustadas a las calles simplificadas → `data.json`.
- Coordenadas fijas de landmarks (en px del mundo, 2 px/m): iglesia ~x 1677–1742, y 158–304; Ayuntamiento `TH[850:894, 2084:2197]`; estadio "Román Suárez Puerta"; Las Meanas = "Aparcamiento La Exposición" (suelo rosa, pistas pintadas, parking subterráneo; acceso/depósito de grúa).

### Sprites (`sprites/`, generados con Pillow, 32 px por fotograma, escala ½ en el mundo)
- `sprites2.py`: personajes (policía, señora, ejecutivo, joven, niña, repartidor), animales, coches, equipamiento. **Si se vuelve a ejecutar, después hay que ejecutar `sprites11.py`** (añade a `policia.png` las filas 11–14: porra/disparo de frente y de espaldas; filas 9–10 son de lado).
- `sprites3.py` furgón de atestados, grúa, manchas · `sprites4.py` señales · `sprites5.py` motos e iconos de inventario (**después: `sprites6.py` y `sprites10.py`**, que añaden los iconos k9 y pistola) · `sprites6.py` perro K9 · `sprites7.py` bicis y VMP · `sprites8.py` contenedores y obras · `sprites9.py` efectos (salpicaduras, explosión, humo, fuego, electrocución, chispas, etc.).

## Sistemas del juego (en `src/game_template.html`)
Misiones con aceptar/rechazar (Y/N) y patrulla libre; dificultad (fácil con flecha permanente … experto); mapa con zoom/búsqueda (M); inventario/equipo (I) con ranuras; hablar/identificar/consultas a la central; revisión de vehículos (matrícula, permiso, ITV, seguro); ocupaciones de vía pública (licencia, superficie, señalización, paso peatonal ≥1,2 m orientativo); lector de microchip; K9 que marca a ciudadanos; uso de la fuerza (porra F, disparo G, 8 direcciones) con puntuación según proporcionalidad (LO 2/1986) y detención (art. 520 LECrim); efectos visuales; tráfico por el grafo de calles; **vehículos del jugador solo por la calzada** (`roadOk`; la lista `OFFROAD` guarda las zonas donde el coche policial podrá salir, el usuario las irá indicando); guardar/continuar en `localStorage` (`patrulla_save`, `patrulla_inv`, `patrulla_opt`, `patrulla_best`).

Convenciones: textos de juego en español; el móvil importa (botones táctiles, tarjetas con scroll); los `toast` no deben bloquear toques; ignorar atajos de teclado cuando el foco está en un `INPUT`.

## Pruebas
`tests/*.py` con Playwright (Chromium headless, viewports 1000×700 y 390×760 táctil). En headless `requestAnimationFrame` va limitado: las pruebas llaman a funciones del juego vía `page.evaluate`. Capturas en `build/`.
```
pip install playwright && playwright install chromium
python tests/test30.py
```

## Copias
`backups/mapa_v1/`: el juego y los scripts del mapa anterior (calles reales, sin simplificar). `backups/mapa_v*_vista.png`: vistas generales para comparar.

## Licencias / cuidado
- Datos de calles y comercios © colaboradores de OpenStreetMap (ODbL): mantener la atribución visible en el juego y el README.
- Todo el arte es original. No copiar personajes, logos ni sprites de juegos existentes (las referencias de estilo son solo inspiración).
