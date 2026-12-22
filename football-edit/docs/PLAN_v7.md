# Olise edit v7: timeline

Video time = song time. 38.4 s = 6 phrases of 6.4 s, so the end lands on the beat of the start.

## Beat map
- Grid: 0.2 s (150 BPM). 64 % of the measured accent weight falls on it (chance: 11 %). The grid used before (99.756 BPM) reached 17 %; that is why earlier cuts felt loose.
- Strongest hit of each phrase: 5.8, 12.2, **18.6**, 25.0, 31.4, 37.8 s.
- Quiet or thin parts: 0–1.6, 4.4–5.4, 7.0–8.0, 10.5–12.2, 30.0–31.4, 36.5–37.8 s. Stutter: 17.2–18.6 s.
- Regenerate: `scripts/onsets.py`.

## Timeline
| s | picture | how it sits on the music |
|---|---|---|
| 0–3.2 | Orbit photo circle | small steps on 0.6, 1.6, 2.0, 2.6; the photo reaches the lens on 3.2 and becomes the clip |
| 3.2–4.6 | Bayern wave (1080p) | held over three hits |
| 4.6–5.8 | smile, finger to mouth | whip, cut on 5.4 |
| 5.8–7.0 | OLISE 17 from behind, run | phrase hit, cut on 6.4 |
| 7.0–8.2 | corner | run-up in the quiet part, ball contact on 8.0 |
| 8.2–10.2 | chip v Stuttgart | contact on 9.0, shake on 9.6 |
| 10.2–12.2 | France fist, long quiet close-up | black and white from 11.8, two inverted frames before the hit |
| 12.2–13.4 | Frame Break on real footage | arms leave the frame on 12.8 |
| 13.4–14.4 | walk through the stadium | |
| 14.4–16.0 | collage | one picture per 0.2 s, then a dive into the street photo |
| 16.0–17.2 | streetwear | |
| 17.2–18.6 | seven portraits | one per stutter pulse, colour / black and white; split line opens into 18.6 |
| 18.6–19.8 | shot, Doodle Boil on the ball | contact on 19.2 |
| 19.8–21.4 | knee slide at the corner flag | held |
| 21.4–23.0 | shot and net, shirt in the crowd | contact 21.8, net 22.4 |
| 23.0–24.2 | celebration | held |
| 24.2–25.6 | dribble and shot v Real Madrid | contact on 25.0, slow after it |
| 25.6–27.0 | Palace v Manchester United celebrations | |
| 27.0–28.2 | body feint, slow motion | |
| 28.2–29.4 | UI World on France clip | brackets lock on 28.8 |
| 29.4–31.4 | Glass Type | letters land from 29.4 |
| 31.4–32.0 | arms wide | phrase hit |
| 32.0–33.6 | tight-angle finish v Real Madrid, Doodle Boil | contact on 32.6 |
| 33.6–34.6 | shot v Frankfurt | contact on 34.0 |
| 34.6–36.0 | celebration, three diagonal strips | 35.2, 35.4, 35.6 |
| 36.0–38.4 | walk away, clip becomes a photo in the circle | the circle move continues into second 0 |

The Spotify / NOW PLAYING / NEMZZZ card stays bottom left on every frame.

## Build
`scripts/v7/timeline.py` (shots), `edit.py` (picture), `fx.js` + `shoot.mjs` (3D and drawn inserts), `tracks.py` (ball positions), `audio.py` (mix), `render4k.sh`, `check.py`, `smooth.py`. Needs a web server on port 8123 in `work/fx/web`. Sound cues: `docs/SFX_v7.csv`.
