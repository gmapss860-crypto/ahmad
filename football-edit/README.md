# Football edit pipeline (gratis, lokaal, geen AI-media)

Gebouwd rond jouw 9 referenties (6 genegeerd). Alleen **FFmpeg + Python (numpy, Pillow)**. Niets wordt gegenereerd: de pijplijn gebruikt uitsluitend jouw eigen muziek, clips, foto's en (optioneel) cutouts.

## Mappen
```
input/music/     1 track (mp3/wav/m4a)
input/footage/   jouw clips (mp4/mov)       - 1080p+ is sterk aanbevolen
input/photos/    jouw foto's (jpg/png)
input/cutouts/   <fotonaam>.png met transparantie (voor 3D-tekst achter de speler; maak in CapCut "Auto cutout" of lokaal met rembg)
assets/fonts/    jouw dikke font (.ttf/.otf), anders Inter Black
config/edit.json teksten, grade, start-bar/aantal bars  (geen tekst = geen tekst)
work/            tussenbestanden (beatmap.json, inventory.json, shotlist.json, segmenten)
output/          SHOTLIST.md + de mp4
docs/            shotlist-sjabloon, CapCut-bouwplan, voorbeeld
```

## Gebruik
```bash
./scripts/run_all.sh --preview        # snel 540x960 proefrender
./scripts/run_all.sh                  # 1080x1920 @ 60 fps, H.264 crf 16, max 60 Mbps
./scripts/run_all.sh --height 3840    # 4K (alleen zinvol met echte 4K-bronnen)
```
Stap voor stap: `analyze_music.py` → `probe_footage.py` → `prep_clips.py` → `make_shotlist.py` (lees/verander `output/SHOTLIST.md` of `work/shotlist.json`) → `render.py`.
Als de downbeat verkeerd staat: `analyze_music.py --downbeat 0..3` of `--bpm 128`. Andere delen van het nummer: `start_bar` / `bars` in de config.

## Eigen afgewerkte edits als bron (curated pool)
Gebruik je bestaande edits (bv. TikTok-downloads) als clipbron: `analyze_refs.py` detecteert de losse shots en transities, `find_watermarks.py`
(optioneel, `pip install scipy`) vindt vaste watermerken, en in `config/edit.json` kies je onder `"pool"` welke shotnummers gebruikt mogen worden
(`work/shots_<naam>.json`). `"delogo"` haalt namen/UI weg, `"bottom_crop"`, `"focus_by_clip"` en `"source_filter"` stemmen de bron af.
Volgorde/verhaal: `"intro"` en `"outro"` (handmatig geplaatste shots met `start`/`end`/`beats`/`speed`/`fx`, bv. fade-in en still met fade-out),
`"tags"` (calm/hype) sturen welke shots in rustige of drukke delen komen. Kleur: `"source_filter"` brengt elke bron naar dezelfde verzadiging.
`analyze_refs.py` levert naast `shots` ook `fine` (kleurhistogram, vangt zachte cuts); pool-items zijn oude shotnummers of `"f<n>"` (fijn segment).
4K: `render.py --height 3840` (Lanczos + lichte verscherping). Dat is een 4K-container: bronnen van 1080p (hier 4:3, uitgesneden naar 9:16) krijgen er geen echt detail bij.
De audio van de bronvideo's wordt nooit gebruikt: alleen jouw track in `input/music/`. Zie `docs/TRANSITIONS_LEARNED.md`.

## Wat is gemeten en getest (synthetische testtrack, 128 BPM, 30 s)
- Kick-/snare-tijden en beat-raster: mediane fout **0,7 ms**, max 1,2 ms t.o.v. de bekende waarheid.
- Elke gerenderde cut ligt op het geplande frame (0 frames afwijking) en binnen **7,9 ms** van een beat/halve beat/echte transient.
- Output: exact 1800 frames = 30,000 s, audio 30,000 s, 0 zwarte frames.
- Getest op *synthetische* footage; op jouw echte clips is dit nog niet gezien.

## Beperkingen (eerlijk)
- De "beste momenten" komen uit bewegingsanalyse (veel beweging = actie). Dat is een heuristiek: een doelpunt of gezicht herkent het niet. Bekijk de shotlist en wissel shots handmatig in `work/shotlist.json` (`src_name`, `src_in`).
- Automatische cutout (speler vrijstellen) zit er niet in; lever een PNG met transparantie aan.
- Clips <1080p worden gevuld naar 1080×1920 (geen AI-upscaling) en zien er daardoor zachter uit.
- Zoom is pixel-afgerond; bij zeer trage drifts kan dat een heel subtiel trillen geven.
