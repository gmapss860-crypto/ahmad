# Asset- & laagplan (v3) — 120 fps, 41 s, 68 beats @ 99.76 BPM (1 beat = 0.604 s)

**Bronnen (alleen jouw eigen media):** `v1`–`v4` (jouw 4 edits) en `song2.wav`. Er staan **geen losse foto's of cutouts** in `input/photos` / `input/cutouts`.
Daarom komen alle "foto's" uit **stilstaande frames (stills) van jouw eigen clips**; cutouts kan ik alleen maken als je zelf foto's uploadt
(achtergrond verwijderen zonder AI-model is niet netjes; ik maak geen AI-beelden). Geen verzonnen krantenartikel of statistieken: kaarten bevatten alleen wat zichtbaar is (naam, rugnummer 17, club op het shirt).

| Laag | Wat | Referentie | Tracks |
|---|---|---|---|
| T1 | hoofdclip (dissolves rustig, harde beat-cuts + split-wipe/flash bij high) | alle | V1 |
| T2 | foto-stapel: still + 2–3 schuine foto's met drop-shadow, lichte zoom | video_1 / video_10 | V2 |
| T3 | editorial profielkaart met gele marker-highlight (alleen naam / #17 / Bayern) | video_8 | V3 |
| T4 | sticker/icoon + ingekaderde still midden in tekstregel | video_5 | V4 |
| T5 | contrast-clips: zwart-wit, invert-flits, kleur-dip | video_6 | V1 (tussen) |
| T6 | tekst-accent: cursor `|`, 1 rood woord, poster-tekst | video_7 / video_10 | V5 |
| T7 | grain, glow, lichtlek | alle | FX |

## Per seconde (beat → tijd)
| Tijd | Beat | Laag |
|---|---|---|
| 0.0–1.2 | 0–2 | T1 intro-clip fade-in |
| 1.2–3.0 | 2–5 | T2 foto-stapel: still 1 → +still 2 (schuin, rechts) → +still 3 (links), zoom; T6 "MICHAEL OLISE" lockup |
| 3.0–5.4 | 5–9 | T1 dissolves, rustig |
| 5.4–8.2 | 9–13.5 | T3 profielkaart (crème) + gele marker onder "nonchalant" |
| 8.2–14.5 | 13.5–24 | T1 dissolves; T4 sticker bij 10.9 s + ingekaderde still bij 12.1 s |
| 14.5–17.5 | 24–29 | lichtlek + T6 MICHAEL (wit) / OLISE (rood) |
| 17.5–26.5 | 29–44 | T1 sneller; T5 zwart-wit shot 19.3 s + invert-flits 22.1 s |
| 26.5–29.4 | 44–48.5 | T6 "17" met cirkel |
| 29.4–38.0 | 48.5–63 | T1 harde cuts, split-wipes (wit) op 4 snares |
| 38.0–41.0 | 63–68 | outro-lockup + fade |

## Techniek 120 fps (gratis)
- Alle cuts/effecten op 120-fps raster (frame = 1/120 s). Slow-mo & speed-ramps met `minterpolate` (optical flow, gratis ffmpeg). RIFE vraagt GPU + modeldownload: niet beschikbaar hier.
- Bronnen zijn 30 fps: 120 fps maakt overgangen/tekst/zoom veel vloeiender, maar de beweging van de spelers zelf wordt "gesimuleerd".
- 4K×120 fps = 2× zoveel frames: renderen duurt ~20–30 min en het bestand wordt groot (~1 GB). Eerst 1080p120-preview, daarna 4K.
