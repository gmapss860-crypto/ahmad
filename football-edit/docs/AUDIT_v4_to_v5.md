# Audit v4 -> v5

| Tijd | Probleem in v4 | Oorzaak | Fix in v5 |
|---|---|---|---|
| 0:00-0:02.4 | Start traag/modderig | Portretclip 0.7x uitgerekt met minterpolate (smeer) | 0.95x, geen interpolatie; 3 beats |
| 0:02.4-3.6 (clip 2) | Lelijke zoom + blur | 0.6x + minterpolate, lineaire drift, zoom-afronding op even pixels (trillende zoom) | 0.72x met frame-duplicatie, eased (smoothstep) push-in 3.5%, zoom op 2x canvas en dan downscale (sub-pixel, geen jitter), bron-einde ingekort zodat geen flits-foto's mee komen |
| 0:00-0:05 | Hook-stapel bleef te lang over clip 2/3 | graphics dur 4.7 beats | 2.1 / 1.7 beats; korte witte flits op beat 3 naar de actie |
| overal | Zware blur | minterpolate op alle gerekte shots | alleen nog op de speed-ramps (korte staart) |
| Kaarten | Geen afgesneden tekst: `nonchalant`-kaart en titel gecontroleerd in frames | - | geen balk over letters |

Niet gedaan (eerlijk): RIFE/echte AI-interpolatie draait niet hier (geen GPU/Vulkan, geen netwerk naar de modelbestanden). Bronnen zijn 1080p/30fps; "4K" is een upscale.

# CapCut-overdracht
1. Importeer `output/olise_v5_1080x1920_120fps.mp4` en `input/music/song2.wav`.
2. Beat-markers: `work/beatmap.json` (beat = 0.604 s, 99.756 BPM). In CapCut: audio -> Beat -> Auto beat, of zet markers op elke 0.604 s vanaf 0.592 s in het nummer.
3. Shot-timecodes + bron: `output/SHOTLIST.md`.
4. Laatste keyframes: pas zoom (Scale 100->104%, Ease in/out) per clip aan; geen Gaussian blur laag.
5. Export 1080x1920, 120 fps (of 60), hoge bitrate.

# v7 (zelfde bestand, aanvulling)
- Pace: korte cuts (0.3–0.6 s) in bars 1–6, normaal daarna; grid animeert (gestaffelde pop, schaduw, langzame push) met witte flits naar de outro; SFX (whoosh/sub-thump/tick) gesynthetiseerd in `scripts/sfx.py`, beat-gelocked, limiter 0.9.
- Bekend: bronpool is op vanaf ca. 0:35, dus daar kan beeld herhalen. Geen lyrics (tekst ontbreekt), geen krantkaart/extra B-roll (geen extra bronbeelden aanwezig).
