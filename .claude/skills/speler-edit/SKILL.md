---
name: speler-edit
description: Vaste stijl en werkwijze voor alle voetbal-edits (TikTok) van elke speler - snelle foto's en clips op de beat, natuurlijke kleuren, scherpe bronnen, proef eerst en daarna 4K. Lees dit altijd als eerste bij een nieuwe edit, bij feedback op een edit en bij "4K".
---

# Speler-edit: de vaste stijl

De gebruiker hoeft dit niet opnieuw uit te leggen. Noemt hij alleen een speler en een liedje, dan is dat genoeg:
lees ook muziekregie.md, sjabloon.md en referenties.md, begin meteen en gebruik alles hieronder. Vraag alleen iets als het echt niet zelf te kiezen is.
Wat hij in een nieuw bericht zegt gaat altijd voor op dit bestand.

## Belangrijkste regel: het blijft ONZE stijl
Elke nieuwe edit moet duidelijk uit dezelfde reeks komen als onze eerdere edits: Nico Paz, Doue, Neymar, Yamal, Ekitike, Olise en Arda Guler.
Wie er twee naast elkaar ziet, moet meteen denken: zelfde maker.

**Altijd hetzelfde (ongeveer 80%):** snel tempo (rond 7 wissels per seconde), reeksen snelle foto's, klik bij elke switch, goals op de bas,
schone natuurlijke kleuren, luxe en aesthetic, naam groot achter de speler, rustig einde met het liedje.
**Per speler anders (ongeveer 20%):** sfeer en kleuren, soort sfeerfoto's, de intro, 2 overgangen, het grote woord en een klein nieuw idee.

Twijfel je tussen iets nieuws en onze stijl, kies dan onze stijl. Nooit een heel ander soort edit maken, tenzij hij erom vraagt.

**Soort edit:** gebruik [sjabloon.md](sjabloon.md) als basis voor tempo en opbouw. De intro, overgangen en effecten wisselen per edit.
**Muziek en beeld:** maak voor elke edit eerst het tijdschema uit [muziekregie.md](muziekregie.md). Pas daarna monteren.
**Welke stijl:** kies zelf met [referenties.md](referenties.md), op basis van het liedje en de speler. Vraag niet om een referentie.

## Altijd doen (elke video)
1. Minimaal 2 mooie overgangen (transitions) per video, naast de harde wissels. Per edit andere kiezen, passend bij de sfeer.
   Ze moeten echt opvallen: ongeveer een kwart seconde (14 tot 18 beelden) en klaar op de slag. Drie beelden ziet niemand.
2. Snelle foto's en snelle switches op de beat. Dat is de kern van elke edit.
3. Bij elke switch het klikgeluid: het korte tikje van een camerarol of scrollwiel op een iPhone. Zacht genoeg dat het liedje voorop blijft.
4. Clips zijn goals: alleen bangers, met de aanloop en het juichen erbij. Geen losse vulclips.
5. Alleen clips in echte 4K-kwaliteit. Bestaat die niet, dan de scherpste officiele bron en die zelf verbeteren.
6. Elke keer een nieuwe, mooie intro, minstens zo goed als die van de vorige edits. Een rijtje foto's achter elkaar is geen intro. Kies eerst een sfeer die past bij speler, liedje, club en land, en bouw daar de intro op.
7. Gemaakt voor het publiek op TikTok: jonge voetbalfans. De eerste seconde moet meteen pakken, daarna geen saai moment.
8. Zelf creatief zijn: per edit minstens een nieuw idee dat nog niet in een vorige edit zat.

## Praten
- Nederlands, kort, makkelijke woorden, geen technische taal.
- Zeg eerlijk hoe ver het is en hoe lang het nog duurt.

## Werkwijze
1. Zelf de speler, clips en foto's zoeken. Beste bron eerst (zie Kwaliteit).
2. Eerst een proef sturen: 1440x1080, 60 fps, **liggend 4:3 (sinds Bellingham vast voor elke edit)**. Meteen in 4:3 opbouwen, zodat grote woorden en gezichten er heel op staan.
3. Feedback verwerken en alleen veranderen wat hij noemt. De rest blijft gelijk.
4. 4K (2880x2160) pas als hij "4K" zegt. Staand alleen als hij "staand" zegt.
5. Lengte ongeveer 13 tot 17 seconden. Vijf seconden is te kort.

## Tempo en opbouw
- Snel: in reeksen tot ongeveer 7 wissels per seconde, maar altijd op een hoorbare slag. Zie "Op de beat".
- Opening: elke keer anders, zie "Intro" in sjabloon.md.
- Reeksen harde, snelle foto's, elke foto met een zachte klik. Daartussen echte actieclips.
- Goals: de trap op een zware slag, de bal in het net op een zware slag, daarna het juichen.
- Afwisselen: speler los op wit, zwart-wit dat naar kleur springt, naam groot achter hem. Een fotomuur mag, maar hoeft niet elke keer.
- Minimaal 2 mooie overgangen, geen ster-overgang en geen draai-overgang (tollend beeld). De zoom in het oog en het vliegen door het rugnummer zijn al gebruikt.
- Slot: speler met zijn naam of rugnummer in beeld, langzaam naar zwart, tegelijk met het liedje.

## Op de beat (belangrijkste controle, geldt voor ELK liedje)
Een rekenraster dat klopt is niet genoeg: elke wissel moet op een klap vallen die je echt hoort.
1. Meet eerst alle slagen: `python scripts/slag.py lied.wav begin duur [stap]`. Dat geeft bas, snare, hi-hat en stem met tijd en kracht.
2. Zet wissels alleen op gemeten slagen. Nooit een foto op een halve stap waar niets te horen is.
   Volg het ritme van het liedje: soms langer vasthouden, dan een snelle reeks op de hi-hats. Geen gelijkmatige stroom. Dit gaat voor op "7 per seconde".
3. Elke zware bas en elke harde snare doet iets in beeld: nieuwe clip, trap, bal in het net, grote zoom, nieuwe achtergrond of titel.
   Ook midden in een lange clip. Bas = grote klap, snare = korte tik, hi-hat = fotowissel.
4. Nieuwe clips en de titel beginnen op een bas of harde snare, niet op een stil moment.
5. Balcontact: zoek beeld voor beeld het moment dat de voet de bal raakt en zet precies dat beeld op de slag. Niet schatten.
   Ook 2 beelden te laat voel je al. Zelfde voor de bal die over de lijn gaat.
6. Overgangen landen OP de slag: de beweging begint ervoor en het nieuwe beeld staat er op de klap. Lichte flits, anders zie je de wissel niet.
7. Klik en extra bas alleen op dezelfde gemeten slagen.
8. Voor versturen altijd `python scripts/beatcheck.py lied.wav begin duur events.json`. Alleen sturen bij 0 fouten.
   Daarna in de gemaakte video zelf nameten waar de wissels vallen.

**Les (Bellingham, proef 4 afgekeurd):** elke wissel lag op een gemeten tik en toch voelde het niet op de beat.
Er zaten te veel wissels op kleine tikjes. Dus: grote wissels alleen op de vaste klap (elke 1 of 2 tellen), minder en langere scenes
(ongeveer 15 in 17 s), woorden verschijnen op de tel, het schot valt op de bas. Meet dit na in het echte bestand: beeld binnen ongeveer 2 beeldjes van de klap.

**Tempo van foto's (gemeten in de goedgekeurde edits):** een foto staat 0,10 tot 0,17 s, in reeksen van 5 tot 10, daartussen clips van 0,5 tot 2 s.
Dat is 50 tot 60 wissels in 13 tot 18 s. Bellingham proef 6 had er 25: te traag, afgekeurd. Rustige foto's van een halve seconde of langer niet doen,
ook niet als een voorbeeldvideo rustig is. Onze stijl gaat voor.

**Songtekst in beeld (gevraagd bij Bellingham proef 7: zonder tekst voelt de edit droog).** Niet het hele liedje, alleen de paar bekende woorden, elk op het moment dat het gezongen wordt.
Vier manieren, door elkaar: groot achter de speler (vast in het stadion, beweegt mee met de camera), als poster over het hele beeld die in drie foto's openklapt,
als tekstscherm van een muziekspeler dat per woord wit wordt, en als berichtje dat woord voor woord verschijnt. Daartussen witte schuine letters onderin (Playfair Display Italic, bijna 10 % van de hoogte, zachte schaduw), een woord tegelijk, nooit over een naam op een shirt of boek.
Woorden timen met whisper op het stukje zelf; woorden die niet zeker te verstaan zijn weglaten.

**Outro nooit plat:** geen stilstaande foto met een naam erboven. Wel een echte clip die op de klap begint (armen open), camera beweegt, letters zitten achter hem in het stadion, hij loopt weg met zijn rugnummer.

**Foto's op kleur kiezen.** Eerst de sfeer van het liedje in 3 of 4 kleuren vastleggen, dan alle foto's naast elkaar leggen en eruit halen wat vloekt
(felroze shirt, rode of gele tribune, gekleurd gordijn). Ook de kleine foto's in filmrol en fototafel. Bellingham x Dreams: nachtblauw, wit, zwart met goud, warm creme.
Bij Bellingham geen foto's uit zijn tijd bij Dortmund.

**Op de beat, vaste werkwijze (Bellingham proef 9 was nog niet strak genoeg):**
1. Meet alle aanslagen apart: kick (35-130 Hz), snare (1,2-4,5 kHz), hi-hat (boven 7,5 kHz). Schrijf ze op in 16e tellen.
2. Snelle foto's nooit in een los ritme (drie per twee tellen gaat tegen de drum in). Wel lang-kort-kort: 1, 1/2, 1/2 stap. De lange foto landt op de echte slag.
3. In clips springt het beeld op de slagen naar dichterbij en terug (1,15 tot 1,28x), hoofd en bal blijven in beeld. Contact met de bal op een zware slag.
4. Bewegingen (fototafel, boek) versnellen tot de slag en stoppen dan hard, met een korte klap in de zoom. Niet zacht uitrollen.
5. Klikjes op dezelfde plek als de drum, halve stappen zachter. Geluid zo leggen dat de aanslag op het begin van een beeld valt.
6. Controle op het klare bestand: van alle sterke slagen tellen hoeveel er een sprong of klap in beeld hebben (binnen 35 ms).

## Snelheid van clips
- Geen slow motion. Herhalingen terug naar echte snelheid.
- Maar het mag ook niet versneld lijken: gewoon normaal.
- Geen enkele clip of foto twee keer in dezelfde edit.

## Kleur
- Natuurlijk en rijk: groen gras dat niet nep lijkt, wit is wit, normale huid.
- Niet donker, niet te licht. Goals mogen nooit donker of flets zijn.
- Luxe en aesthetic, geen gloed of zware filters over de foto's.
- Foto's houden precies hun eigen kleur. Geen automatische witbalans of kleurfilter: dan worden witte shirts groenig.

**Tegen "wazig" en dof (vrienden zagen dit bij Bellingham):** elke clip heeft een laatste kleurstap nodig, ook in de proef.
- Grijze waas weg: zwartpunt 0,045 tot 0,07, wit op 0,97 tot 1,0. Shirt wit houden zonder dat plooien verdwijnen.
- Kleurzweem van het stadion eruit (paars/blauw), gras echt groen, huid warm.
- Diepte in de middentonen en scherpte op randen, met een drempel zodat ruis niet meegaat. Vast per scene, dus geen geflikker.
- Altijd voor en na naast elkaar bekijken.

## Kwaliteit
- Alleen scherpe bronnen. "4K" in de titel van een video zegt niets: vergelijk altijd uitsneden op ware grootte.
  De officiele upload van de bond, club of competitie (1080p, 60 fps) is vaak beter dan een fan-upload in "4K".
- Voor 4K gaat elke clip en elke foto apart door quality-enhance: buurbeelden samenvoegen, schoonmaken, opbouwen.
  Nep-4K eerst verkleinen naar 1080p. Goede bron: sterkte rond .55. Zwakke bron: rond .80. Gezichten altijd zachter.
- Beelden die half in elkaar overlopen (elk tweede beeld een mengbeeld) eruit halen.
- Niets mag op AI lijken. Geen AI-foto's of AI-clips van spelers.

## Foto's en clips kiezen
- Echte, aesthetic foto's in hoge kwaliteit (Pinterest, grootste versie). De uitsnede is minstens ongeveer 1400 pixels breed.
  Eerst alle foto's op grootte sorteren en alleen uit de beste kiezen. Een wazige clip gaat eruit, ook als het moment leuk is.
- Hoofd en armen helemaal in beeld, behalve bij een echte close-up.
- Geen foto's met tekst, logo of naam van een andere maker. Kijk op ware grootte, ook in het publiek.
- Geen standaard wedstrijdfoto's als er iets mooiers is. Alleen goals die echt een banger zijn.
- Geen clips waarop hij met zijn handen aan zijn achterste of broek zit.
- Geen persoonlijke foto's gebruiken, behalve als hij die zelf voor deze edit stuurt.
- Teksten en cijfers moeten kloppen (rugnummer, club, seizoen).

## Muziek en geluid
- Zelf het tempo meten. Liedje hard en schoon: ongeveer -7 LUFS, piek onder -0,5 dB.
- Geen extra stemmen, geen vrouwenstem naast het liedje, geen computerstem, tenzij hij erom vraagt.
- Einde: het liedje maakt zijn zin af, stopt vlak voor de volgende slag en sterft uit met een zachte galm (1 tot 2 s).
  Nooit midden in een zin afkappen. Het beeld loopt mee en gaat samen met het geluid naar zwart.
- AAC maken met `-aac_tns 0 -aac_pns 0 -b:a 320k`, anders schiet de piek over nul.

## Een voorbeeld-link van hem
- Alleen de stijl overnemen, met eigen beelden. Nooit naam, logo of slogan van de andere maker.

## Effecten: rustig houden, gewoon onze stijl
- Bellingham proef 3 (fotoboek): het idee vindt hij goed, maar het leek op AI. Goudstof, lichtspoor en golven niet meer doen. Een boek mag alleen met echte materialen (zie referenties.md, "Minder AI").
- Voorbeeld is de Neymar x Not You Too edit: polaroids met camera erlangs, titelkaart met groot nummer, groot woord achter de speler,
  kaartjes die groeien, drieluik, snelle foto's en korte clips. Het leuke komt uit de beelden en het ritme, niet uit effecten.
- Wel: harde wissels op de slag, een kleine zoom op harde klappen en ongeveer 2 zichtbare overgangen (snelle veeg).
- Eindtitel: kies een foto waar armen en mouwen los van de letters staan. Nooit een arm of mouw afsnijden.

## Controle voor versturen
- Overzicht van alle beelden bekijken: tekst in beeld, maskers (armen, haar), scoreborden, dubbele beelden, einde zwart.
- Uitsneden van clips op ware grootte bekijken, vooral goals en gezichten.
- Helemaal afspelen, lengte van beeld en geluid gelijk, luidheid en piek meten.
- Sturen met een korte uitleg van wat er veranderd is.

## Korte woorden van hem
- "4K": maak de laatste proef in 4K. "Klaar?": zeg hoe ver het is.
- "Doe een nieuwe van [speler] met [liedje]": meteen beginnen met een proef.

## Bijhouden
Zegt hij iets over de stijl dat hier nog niet staat, zet het er dan bij.
Deze map is openbaar: alleen stijl opslaan, nooit persoonlijke dingen, foto's of clips.
