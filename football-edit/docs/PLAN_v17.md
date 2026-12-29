# Olise v17 – 30 seconden, alle clips opnieuw verbeterd (4:3, 1920x1440)
- Clips: buurbeelden samengevoegd, daarna Real-ESRGAN general x4 (gemaakt voor echte beelden, geen gezichtsmodel). 22% van het origineel blijft erin, zodat gezichten echt blijven. Het modelbestand (BSD-3) staat niet in de repo; convert_model.py zet het om.
- Wazige clips vervangen (stadion, handen bij fans). Nieuw: warming-up met 17, rug tussen vlaggen, aankomst met masker, omhoog kijken, fan met shirt.
- Extra drop op 28.2. Einde op de maat bij 30.0. Muziek onbewerkt.

## Ritme (naar voorbeeldvideo 1)
- Voorbeeld: ca. 90 bpm, één nieuw beeld per slag (0,66 s).
- Ons nummer: de drumslagen liggen ongelijk (0 / 0,6 / 1,2 / 2,2 / 2,8 / 3,2 / 3,8 / 4,4 s per 6,4 s). Alle cuts staan nu op die gemeten slagen (HITS in timeline17.py).
- Fotoreeksen beginnen op een drop en eindigen precies op de volgende slag. Schoten vallen op 5,4 / 8,6 / 11,8 / 18,2.

## Nieuwe foto's
- 7 foto's verwerkt (photos17.py): 4:3 gesneden, vergroot, donkere foto's lichter en kleuriger. Stil-gebaar van Olise loopt op 9,0 en 25,0 door in de foto met oranje handschoenen.
