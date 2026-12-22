# Olise-edit v7: plan

## Bronnen (gemeten, niet geschat)
59 unieke bestanden bekeken: 29 video's, 28 foto's, 1 geluidsopname en 1 systeembestand. Geen enkele bron is 4K-video of 120 fps.

| Groep | Bestanden | Echt formaat | Gebruik |
|---|---|---|---|
| Beste clips | zwaaien (Bayern), wijzen (Frankrijk) | 1920x1080, 60 fps, 2,0 s en 1,5 s | openingsovergang, close-ups |
| Goede clips | hoofd omlaag (Bayern) | 1280x720, 60 fps, 4,1 s | rustmoment, slow motion |
| Man United | 3 doelpunt- en juichclips, 1 vrije trap | 1280x720, 30 fps | doelpunt, juichen (watermerk onderin wegsnijden) |
| Bayern-actie | verzamelclip van 90 s | 1280x720, 60 fps | dribbels, schoten (zachtste beeld) |
| Bayern 0-0 | armen over elkaar | 1280x720, 30 fps | portret |
| Beste foto's | schaal, stil-gebaar rood, zijkant rood, cremekleurig shirt, actie op gras, blik | 1170x1451 tot 1920x1080 | Orbit, Frame Break, Glass Type |
| Collagefoto's | 9 stuks | tot 1920x2560 | alleen losse vakken zonder tekstbalk |
| Niet gebruiken als beeld | TikTok-referenties 576p, schermopnames, pinguins, Incredibles | - | alleen inspiratie |

## Uit de referenties
- 1 (zwart-wit / split-lijn): split-lijn en 1 korte omkeerflits, hooguit 2 zwart-witshots.
- 2 (schilderij-intro): geschilderde achtergrond met losse foto's; hier van je eigen clipbeeld gemaakt.
- 3 (collage): asymmetrisch vierluik, 1 keer.
- 4 (lifestyle): straatfoto met pet, juichen en portretten tussen het voetbal.
- Extra video (auto's en voetbal): alleen het tempo.

## Muziek
99,756 BPM, 1 beat = 0,601 s. Voorstel: **64 beats = 38,5 s** (16 hele maten), zodat beeld en geluid op een maat lussen.
Hardste momenten vanaf de start: 9,6 / 11,6 / 13,6 / 16,0 / 18,0 / 18,6 / 19,2 / 20,2 / 22,4 / 24,4 / 28,2 / 30,8 / 32,0 / 33,0 s.

## Tijdlijn
| Beats | Tijd | Inhoud |
|---|---|---|
| 0-8 | 0,0-4,8 | Orbit met schaalfoto; zwaaifoto vliegt naar de lens en wordt de echte clip |
| 8-16 | 4,8-9,6 | snelle wissels, split-lijn, 1 zwart-wit, 1 omkeerflits |
| 16-24 | 9,6-14,4 | drop op 9,6: Man United-doelpunt en stil-gebaar |
| 24-30 | 14,4-18,0 | lifestyle, rust, collage |
| 30-46 | 18,0-27,7 | voetbal: dribbels, schoten, speed ramps; Frame Break op 18,6 |
| 46-56 | 27,7-33,7 | Glass Type, 1 UI-moment, Doodle op de actiefoto |
| 56-64 | 33,7-38,5 | laatste juichmoment; camera trekt terug naar de Orbit van beeld 1 |

## Export
2160x3840 op 120 fps. Graphics en camerabewegingen worden echt op die maat en snelheid berekend.
Videobeeld blijft opgeschaald 720p/1080p met 30 of 60 echte beelden per seconde. Dit is dus geen native 4K/120.

## Tools
Gebruikt: FFmpeg, Three.js, Playwright, rembg-modellen (lokaal maskeren), video-qa, eigen Python-scripts.
Bekeken, niet nodig: OpenMontage (vooral betaalde generatoren, AGPL), OpenFilm, HyperFrames, Herk, MotionClone, yt-dlp.
Niet bereikbaar: Real SFX (botcontrole op de site). Geluiden worden zelf gemaakt.
