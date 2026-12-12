# Patrulla Avilés

Juego pixel art para preparar la oposición a **Policía Local en Asturias**: patrulla Avilés a pie, en coche o en moto, aprende el callejero y practica procedimientos (identificaciones, vehículos, ocupaciones de vía pública, K9, uso proporcionado de la fuerza…).

**Jugar:** abre `index.html` en el navegador, o publícalo con GitHub Pages.

## Publicar con GitHub Pages
1. Crea el repositorio en GitHub y sube esta carpeta (ver abajo).
2. En el repositorio: **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)`**.
3. En un par de minutos estará en `https://<tu-usuario>.github.io/<repositorio>/`.

## Empezar en local con Claude Code
```bash
# 1. Descomprime el zip y entra en la carpeta
cd patrulla-aviles

# 2. Repositorio git
git init
git add .
git commit -m "Patrulla Avilés: versión inicial"
git branch -M main
git remote add origin https://github.com/<tu-usuario>/patrulla-aviles.git
git push -u origin main

# 3. Entorno Python para regenerar mapa y sprites
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# 4. Claude Code
npm install -g @anthropic-ai/claude-code
claude
```
Ya hay un `CLAUDE.md` con todo el contexto del proyecto, así que **no hace falta `/init`**: Claude Code lo lee al arrancar. Si aun así ejecutas `/init`, dile que **mejore el `CLAUDE.md` existente sin borrar nada**.

Primer mensaje sugerido para Claude Code:
> Lee CLAUDE.md, ejecuta `python tools/fill.py` y comprueba que `index.html` se regenera sin errores.

## Regenerar
| Qué cambias | Ejecuta (desde la raíz) |
|---|---|
| Código del juego (`src/game_template.html`) | `python tools/fill.py` |
| Mapa | `python tools/build_rpg.py` · `python tools/signs_export.py` · `python tools/fill.py` |
| Sprites | `python tools/spritesN.py` · `python tools/fill.py` |

La build completa del mapa tarda ~1 minuto y necesita ~3 GB de RAM.

## Estructura
```
index.html              juego compilado (lo que se publica)
src/game_template.html  código del juego
tools/                  scripts de mapa, sprites y compilación
osm/                    datos OpenStreetMap y mapa generado
sprites/                hojas de sprites (PNG + JSON)
tests/                  pruebas Playwright
backups/                versión anterior del mapa
build/                  temporales y capturas (no se suben a git)
```

## Créditos
- Calles y comercios: © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright), licencia ODbL.
- Gráficos originales generados por código.
