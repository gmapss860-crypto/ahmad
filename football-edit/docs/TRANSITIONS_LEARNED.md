# Transities geleerd uit jouw 4 Olise-edits (gemeten met `scripts/analyze_refs.py`)

| Video | Lengte | Shots | Gem. shot | Harde cut | Flash | Blur-whip | Crossfade/anim | Dip naar zwart |
|---|---|---|---|---|---|---|---|---|
| V1 | 60,0 s | 25 | 2,40 s | 6 | 9 | 7 | 1 | 1 |
| V2 | 22,4 s | 33 | 0,68 s | 9 | 14 | 5 | 4 | 0 |
| V3 | 10,3 s | 38 | 0,27 s | 22 | 2 | 4 | 8 | 1 |
| V4 | 63,0 s | 108 | 0,58 s | 58 | 24 | 10 | 10 | 5 |
| **Totaal** | | 204 shots (200 cuts) | | **95 (47,5 %)** | **49 (24,5 %)** | **26 (13 %)** | **23 (11,5 %)** | **7 (3,5 %)** |

Wat ik hiervan overneem (in `render.py`):
- **Harde cut is de standaard**, 47,5 %. De cut op de beat doet het werk, niet het effect.
- **Flash op sterke kick-beats**: korte, zachte witte flits van 4 frames (`flash_soft`, 45 % → 0). Grote flash + invert alleen op de drop.
- **Blur-whip** vlak vóór de drop (directional blur + zijwaartse slide, 7 frames).
- **Punch-zoom** (112 % → 100 %) op kick-cuts, zoals de scale-pops in V4.
- **V3-stijl burst**: shots van 0,1–0,3 s achter elkaar op 16e noten.
- Zwart-wit alleen in de bar vóór de drop.

Let op: de classificatie is een meting op frameverschillen (30 fps). Een crossfade en een snelle animatie zijn daarmee niet altijd te scheiden.
