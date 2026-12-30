# Teknisk spesifikasjon: struktur og dataformat

Motor: **Godot 4.6.3**, GDScript, Compatibility-tegner (OpenGL ES 3), slik at samme prosjekt kjører på PC og Raspberry Pi 500.
Kilde: `/mnt/project-files/game/` (git-bundle). Alt innhold ligger i `data/` som JSON i UTF-8. All spilltekst er på norsk.

## Verden
- 1 enhet = 1 meter. `x` = øst, `z` = sør, midten er (0,0). Seilbart område er ±1500 m. Havnivå er y = 0.
- Et døgn varer ca. 20 minutter. Natt er kl. 21 til 05.
- Vinkler er kompassgrader sett fra øyas midte: 0 = nord, 90 = øst, 180 = sør, 270 = vest.
- `dist` er andel av øyas radius: 0 = midten, 1 = strandlinja.
- Spillmotoren legger selv plassering ned på terrenget, bygger kaien ut fra strandlinja og flater ut bakken.

## Id-er
Små bokstaver a-z, tall og `_`. Aldri æøå i id-er. Id-er endres ikke etter at de er tatt i bruk, for lagrede spill bruker dem.

## Filer
### `islands.json`: liste
`{"id","name","x","z","radius":60-260,"height":8-90,"seed":int,"biome":"gress|furu|stein|myr|aske","rough":0-1,"desc"}`
La det være minst 120 m åpent vann mellom øyer. 6 til 10 øyer.

### `harbors.json`: liste
`{"id","name","island","angle","buildings":["house_a","house_b","house_c","tavern","church","shop","boathouse","lighthouse"],"services":["market","shipyard","store","bed"],"music":"harbor","desc"}`
Bygningene settes i rekkefølge rundt den flate plassen ved kaien.

### `npcs.json`: liste
`{"id","name","title","harbor","building":indeks i harbors.buildings eller null,"model":"npc_<id>","dialogue":"filnavn uten .json"}`
For folk utenfor en havn: bruk `"island","angle","dist"` i stedet for `harbor`. Valgfritt `"if": vilkår` for når personen finnes.
Valgfritt i ei havn: `"at":[x,z,vending]` eller `"at":["kai",meter fra enden,vending]` gir fast plass i stedet for `building`. `"still":true` er for folk som ikke rører hodet. `"twin_model"` er modellen til den andre i et par.
Hver person har sin egen modell og et malt portrett, `assets/portretter/<id>.webp`. Begge lages av `tools/folk/` i spillet, sammen med figurens egen malte tekstur i `assets/folk/`. `tint` trengs ikke lenger. `"sist":true` er for folk utenfor havnene som skal få sti etter alle andre, så gamle stier ikke flytter seg.

### `pois.json`: liste
`{"id","type":"wreck|shrine|cave|lighthouse|ruin|camp|stone|bottle|chest|well|grave","name","island","angle","dist","text":["avsnitt",...],"if":vilkår,"do":[effekter],"after":["tekst etter første besøk"],"hint"}`
For steder til havs: bruk `"x","z"` i stedet for `island/angle/dist`. `do` kjøres første gang.

### `fish.json`: liste
`{"id","name","latin","zone":["fjaere|kyst|sokkel|djup|avgrunn|myr"],"time":"dag|natt|alle","price":kr,"kg":[min,max],"size":[bredde,høyde i ruter],"strength":1-10,"rarity":0-1 (1 = vanlig),"color":"#rrggbb","color2":"#rrggbb","shape":"torsk|sild|flyndre|aal|rokke|hai|krabbe|blekksprut|dyphav","desc","aberration_of":null eller fiske-id,"if":vilkår}`
Dybder: fjaere 0-8 m, kyst 8-25 m, sokkel 25-60 m, djup 60-120 m, avgrunn over 120 m. `myr` er grunt vann ved myrøyer.
En fisk med `aberration_of` er en forvrengt utgave som av og til erstatter originalen, oftere om natta og når forstanden er lav.

### `items.json`: liste
`{"id","name","kind":"quest|material|relic|consumable","price","size":[b,h],"desc","use":[effekter]}`. `use` gjelder bare `consumable`.

### `upgrades.json`: liste
`{"id","name","slot":"engine|hull|rod|light|hold|sonar","tier":1-4,"price","materials":{"item_id":antall},"value":tall,"desc"}`

### `notes.json`: liste (dagbok og funn)
`{"id","title","author","text":["avsnitt"]}`

### `quests.json`: liste
`{"id","title","type":"main|side","giver":"npc_id","summary","stages":[{"id","text","done_if":vilkår,"next":"stage_id"|null,"marker":{"npc"|"poi"|"harbor"|"island":"id"},"do":[effekter]}],"reward":[effekter]}`
Et oppdrag startes med effekten `{"quest":["id","stage_id"]}`. Når `done_if` er sann, kjøres `do`, og oppdraget går til `next`. `null` betyr fullført, og `reward` gis.

### `dialogues/<navn>.json`
```json
{"start":[{"if":{"quest_done":"q1"},"node":"takk"},{"node":"hei"}],
 "nodes":{"hei":{"text":["Avsnitt én.","Avsnitt to."],"speaker":"valgfri npc-id",
   "do":[], "choices":[{"text":"Svar","if":{},"do":[],"goto":"node-id eller null"}]}}}
```
Første treff i `start` brukes. Uten `choices` avsluttes samtalen. Tjenester åpnes med effekten `{"open":"market"}`.

## Vilkår (et objekt = alle må stemme, en liste av objekter = alle må stemme)
`{"flag":"x"}` `{"not_flag":"x"}` `{"has":["item_eller_fisk",antall]}` `{"money":100}` `{"quest":["id","stage"]}` `{"quest_active":"id"}` `{"quest_done":"id"}` `{"quest_not":"id"}` (ikke startet) `{"time":"natt"|"dag"}` `{"day":3}` (dag 3 eller senere) `{"caught":"fish_id"}` `{"visited":"poi_id"|"harbor_id"}` `{"sanity_below":40}` `{"any":[vilkår,...]}`

## Effekter (liste, kjøres i rekkefølge)
`{"set":"flag"}` `{"clear":"flag"}` `{"give":["item",antall]}` `{"take":["item",antall]}` `{"money":±kr}` `{"quest":["id","stage"]}` `{"note":"note_id"}` `{"sanity":±tall}` `{"hull":±tall}` `{"open":"market|shipyard|store|bed"}` `{"sound":"id"}` `{"message":"tekst"}` `{"hours":antall}` `{"ending":"id"}` `{"event":"id"}` (spesialhendelse i motoren: `leviathan`, `fog`, `calm`, `ghost_ship`)

## Slutter: `endings.json`: `[{"id","title","text":["avsnitt"]}]`
## Spillinfo: `game.json`: `{"title","subtitle","start_harbor","start_money","start_quest":["id","stage"],"intro":["avsnitt"]}`

## Mapper
`scripts/` kode, `shaders/`, `assets/models` (glb fra `tools/blender`), `assets/audio` (ogg fra `tools/audio`), `data/` innhold.

## Slik jobber flere tråder samtidig
- Hent kilden: `git clone /mnt/project-files/game/marbakken.bundle marbakken`. Les `README.md` der først. Kopier alltid bunten til egen disk før du kloner.
- Innhold i `data/` lages i `design/data/` og kopieres inn i spillet. `data/decor.json` (pynt på øyene) finnes bare i spillet.
- Naturlige delinger: innhold (`data/`), monstre (`scripts/world/threats.gd`), skjermbilder (`scripts/ui/`), modeller (`tools/blender/`), lyd (`tools/audio/`), verden (`scripts/world/`). Én tråd per del.
- Lever endringer som patch til `game/endringer/<tråd>.patch` (`git format-patch main --stdout`), så slår spilltråden dem sammen. Skriv aldri over bunten.
- Kjør scenarioene i `tools/scenarier/` før levering. De skal ikke skrive ut FAIL.

## Tillegg til formatet
- Effekten `{"talk":"samtalefil"}` åpner en samtale. Steder med `talk` kan startes på nytt.
- Hendelser som finnes: `leviathan`, `fog`, `calm`, `ghost_ship`, `follower`, `tentacle`, `eye`, `loddsnor`, `speilbaat`, `passer`, `tellere`. Ukjente id-er hoppes over.
- Flagget `umaloya_synlig` får Umåløya til å dukke opp.
- `speaker: ""` er fortellerstemme uten navn.
