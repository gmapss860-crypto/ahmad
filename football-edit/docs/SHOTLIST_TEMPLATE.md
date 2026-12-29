# 1) Beat-gesynchroniseerde shotlist (sjabloon, tot je muziek er is)

**Eerlijk vooraf:** exacte tijdcodes bestaan pas als ik jouw track kan analyseren. Bij de upload zaten alleen de 10 referentievideo's (geen muziek, footage of foto's). Dit sjabloon staat daarom in **bars/beats**; de tijd volgt uit het tempo:

```
beat = 60 / BPM        bar = 4 × beat        tijd(bar n, beat k) = ((n-1)·4 + (k-1)) × beat
frame = round(tijd × 60)
```

Zodra je een track in `input/music/` zet, vult `scripts/make_shotlist.py` dit automatisch in als `output/SHOTLIST.md` met echte tijdcodes (mm:ss:frame), gesnapt op de gemeten kick/snare (zie `docs/EXAMPLE_generated_shotlist_synthetic_test.md` voor een volledig voorbeeld op een testtrack).

## Structuur (16 bars ≈ 30 s bij 128 BPM; bij ander tempo schuift alles mee)

Tijden hieronder zijn **voorbeeld bij 128 BPM** (beat 0,469 s · bar 1,875 s). Ze zijn een aanname, geen meting.

| Bars | Tijd @128 BPM | Energie | Snijritme | Wat je ziet | Stuurt referentie |
|---|---|---|---|---|---|
| 1 | 0:00,0 – 0:01,9 | laag | 1 shot/bar | **Opener** met punch-zoom 125 %→100 % op beat 1. Speler-foto of cutout met 3D-woord *achter* de speler | **1** (3D-tekst), 9 (rust), 5 (cutout) |
| 2–4 | 0:01,9 – 0:07,5 | laag | 1 shot/bar | Foto-collage bouwt op: 1 foto → 2 → 3 lagen (elke bar komt er één bij), tilt ±3–6°, zachte schaduw, trage drift 100→105 % | **1, 5** (collage/editorial), 2 (warm amber) |
| 5–6 | 0:07,5 – 0:11,2 | midden | elke 2 beats | Echte wedstrijdclips, rustige actie, lichte punch op kick-beats | **3** (precieze cuts), 9 |
| 7–8 | 0:11,2 – 0:15,0 | **build** | elke 2 beats → laatste bar elke ½ beat | Whip-pan + directional blur op elke cut. **Laatste bar zwart-wit** (contrast ↑) | **3** (motion blur), **7/8** (B/W dip) |
| **9 beat 1** | **0:15,0** | **DROP** | – | Witte flash (3–4 f, 85 %→0), **2 frames inverted**, camera shake, chromatic aberration 3 f, grootste zoom-punch. Eerste tekstwoord valt hier | **3, 7, 4** |
| 9–14 | 0:15,0 – 0:26,3 | hoog | elke beat (elke 4e bar: 2 beats = adem) | Beste actie/viering. Kinetische woorden (1–3 woorden, rood accent) op de beat | **4** (typografie), 3, 2 (glow) |
| 15–16 | 0:26,3 – 0:30,0 | laag | 1 shot/bar | Foto/cutout of slow-mo close-up (50 %), tekst rustig (lyric) | **8, 9** |
| einde | 0:30,0 | – | – | Laatste 4 frames flash naar wit, harde cut op de downbeat, audio 80 ms fade (geen klik) | 3 |

## Regels die het script volgt (zodat het niet één snelheid blijft)
- Energie per bar komt uit de track (dB-niveau in 3 klassen), een **drop** = eerste "hoge" bar na een duidelijke sprong.
- Een cut valt op de dichtstbijzijnde echte kick/snare als die ≤ 35 ms van het raster ligt, anders op het raster. Daarna afgerond op een 60 fps-frame (max. fout ≤ 8 ms).
- Geen cut korter dan 4 frames; niet elke beat krijgt een effect.
- Tekst komt **alleen** uit `config/edit.json`. Staat er niets, dan is er geen tekst.

## Welke referentie stuurt wat
| Ref | Gebruikt voor |
|---|---|
| 1 | 3D-tekst achter speler, collage/editorial, flash-uit |
| 2 | warme amber glow/halation (grade + glow) |
| 3 | beat-precieze cuts, whip/motion blur, flash-transities, impact-shake |
| 4 | kinetische woorden, scale-pop 130 %→100 %, rode accenten |
| 5 | gelaagde foto's met witte rand + schaduw, cutouts |
| 7 | zwart-wit dip, inversie, donkere contrastlook |
| 8 | minimalistische lyric-tekst, ontverzadigd, rustige shake |
| 9 | filmische rust, subtiele glow, elegante tekst-drops |
| 6 | **niet gebruikt** |
