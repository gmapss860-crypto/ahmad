# 2) CapCut-bouwplan (handmatig, zelfde look als het script)

Alle getallen zijn dezelfde als in `scripts/render.py`, dus CapCut-versie en scriptversie zien er gelijk uit.
Frames bij 60 fps: 1 f = 16,7 ms · 4 f = 67 ms · 8 f = 133 ms.

## 0. Project
- Canvas **9:16**, 1080×1920 (4K 2160×3840 alleen als je bronnen echt ≥1080p zijn; opschalen maakt het niet scherper).
- Frame rate **60**. Audio op Track 1 (muziek), niets anders eronder.
- Knip van schermopnames alles weg wat UI is. Geen TikTok-outro, logo of username in beeld.

## 1. Beat-markers (altijd eerst)
1. Muziek op de tijdlijn → **Beat → Auto beat** (desktop: `M` voor handmatige marker).
2. Zet daarna zelf markers op **elke bar-1** (kleur rood) en op de **drop** (kleur geel). Auto-beat mist vaak de downbeat.
3. Alle cuts, tekst en flashes snappen op een marker. Zoom in tot frame-niveau en controleer een cut nooit "ongeveer".
4. Tempo ritme: laag = 1 cut/bar · midden = elke 2 beats · build = elke 2 beats, laatste bar ½ beat · drop = elke beat (elke 4e bar 2 beats).

## 2. Lagen (onder → boven)
| Laag | Inhoud | Opmerking |
|---|---|---|
| Audio | track | fade-out 0,08 s op het einde |
| V1 | footage / foto-achtergrond | 1 clip per cut |
| V2 | cutout (alleen voor 3D-tekst) | duplicaat van V1-clip → Cutout → Auto cutout |
| V3 | tekst | per woord een eigen laag |
| V4 | flash-laag (wit/zwart) | 4 frames |
| Adjustment | kleur + glow + grain | over de héle tijdlijn |

## 3. Shot-effecten (keyframes)
| Effect | Wanneer | Keyframes |
|---|---|---|
| **Punch** | cut op kick | Scale 112 % → 100 %, 8 f, Ease out (cubic) |
| **Opener punch** | eerste shot | Scale 125 % → 100 %, 18 f, Ease out |
| **Drift** | rustige shots | Scale 100 % → 105 % over de hele clip, Linear |
| **Whip** | laatste 2 bars van build | Clip 113 % schalen; Position X −/+ 130 px → 0 in 7 f, Ease out; Effects → *Blur → Directional/Motion blur* 80 → 30 → 0 over eerste 6 f |
| **Shake** (drop) | eerste 27 f | Position X ±14 px, Y ±10 px, 2 keyframes per 2 f, afnemend |
| **Invert** | drop, beat 1 | Effects → *Invert* op 2 frames (1e en 2e frame van de drop) |
| **Chromatic** | drop, 7 f | Effects → *RGB Split* ±6 px |
| **Slow-mo** | laag-energie close-ups | Speed → Normal **50 %**, Optical flow aan |
| **B/W dip** | bar vóór de drop | Adjust → Saturation −100, Contrast +15, Brightness −2 |

## 4. Flash-transitie (Track V4)
- Wit solid, **4 frames** (3 f bij ½-beat cuts), Opacity 85 % → 0 %, Ease out. Begin precies op de cut.
- Drop: 5 f. Einde: laatste 4 f van de edit opacity 0 → 92 %, dan hard einde.

## 5. 3D-tekst achter de speler (ref 1)
1. Dupliceer de foto/clip op V2 → **Cutout → Auto cutout** (of Customize cutout).
2. Tekst op V1.5 *tussen* achtergrond en cutout: dikke font (Anton/Bebas/Inter Black), wit, Stroke zwart 6 px, Shadow blur 12 / afstand 8 / 45 %.
3. Pseudo-3D: dupliceer de tekstlaag 8× met 1 px offset (X+0,8 · Y+1) en grijstint 120→220; of gebruik *Text → Effects → 3D*.
4. Keyframes Scale 118 % → 100 %, 18 f, Ease out. Rotatie −3° tot +3°.

## 6. Kinetische tekst (ref 4, 8, 9)
- Per laag **1–3 woorden**, nooit alinea's. Elk woord landt op een beat, blijft tot de volgende.
- **Impact/rood**: wit (rood #E10600 voor het accent) met zwarte stroke 5,5 % van de lettergrootte, Scale 130 % → 100 % in 7 f (Ease out), Position Y +2 % → 0, Rotation −3…+3°.
- **Lyric (ref 8)**: kleine witte tekst op 78 % hoogte, geen stroke, zachte schaduw, geen rotatie.
- Gebruik alleen jouw eigen tekst en juiste spelersnamen.

## 7. Collage / editorial (ref 1, 5)
- Achtergrond: dezelfde foto, **Blur 40**, Brightness −60 %.
- Foto's als Overlay: breedte 74 %, witte rand 1,4 %, Shadow blur 30 / afstand 22 / 60 %, Rotation ±3° (+5°/−6° per extra laag).
- Elke bar komt er één laag bij (offsets: +17 %/−15 % en −18 %/+17 % van breedte/hoogte), Mask (Rectangle) voor split-screens.
- Drift 100 → 105 % over de bar.

## 8. Adjustment layer (heel de tijdlijn)
| Instelling | Waarde |
|---|---|
| Contrast | +7 |
| Highlights | −8 |
| Shadows | +4 (niet dichtdrukken) |
| Saturation | +4 (warm/amber ref 2) · −25 voor ref 7/8-secties |
| Temperature | +10 · Tint +2 |
| Highlights kleur | amber (R+10, B−10) |
| Glow (Effects → *Glow*) | 15 % |
| Vignette | 25–30 % |
| Film grain | 15–20 % (laag) |
| Sharpen | 10 % |

## 9. Export
1080p of 4K (alleen echte bron), **60 fps**, bitrate *Recommended → Higher*, codec H.264 of HEVC, audio AAC 320 kbps. Controleer de eerste en laatste 2 s op zwarte frames.
