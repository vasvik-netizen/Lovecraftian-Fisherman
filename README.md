# Marbakken

3D-fiskespill med skrekk og mysterium for PC og Raspberry Pi 500. Godot 4.6.3, GDScript, Compatibility-tegner.

- `data/` alt innhold som JSON. Formatet står i `docs_format.md`.
- `autoload/` `Data` (leser JSON), `Game` (tilstand, vilkår, effekter, oppdrag, last, lagring), `Settings`, `Models` (glb og materialer), `Sfx` (lyd).
- `scripts/world/` `Terrain` (høydefelt), `Island`, `World` (folk, steder, bruk), `Ocean`, `SkyRig` (døgn og vær), `FishSpots`, `Threats` (monstre), `Gear` (teiner, trål, vrak, drivgods).
- `scripts/player/` `Boat`, `Walker`, `CameraRig`.
- `scripts/ui/` `UI` (alle skjermbilder), `Hud`, `Fishing`, `HoldView`, `ChartView`, `Style`.
- `shaders/`, `assets/` (modeller, lyd, fiskebilder, støy, fonter).
- `tools/` `build.sh` bygger alt. `blender/`, `audio/`, `textures.py` og `bake_icons.tscn` lager assets på nytt.

## Test og skjermbilder
`godot --path . --fixed-fps 60 -- --windowed --run=<scenario.txt> --out=<mappe>`
Kommandoene står i `scripts/dev/driver.gd`. Scenarioene ligger i `tools/scenarier/`: `start.txt` spiller første oppdrag, `innhold.txt` går gjennom alle samtaler, steder, stier, monstre og skjermbilder.

## Folk og portretter
- `tools/folk/navn.py` beskriver hver person fra hode til støvler. Samme form gir både spillmodellen (`assets/models/npc_<id>.glb`) og det malte portrettet (`assets/portretter/<id>.webp`).
- Figurer: `python3 tools/folk/spill.py [id ...]` lager ett nett med skjelett (13 bein) og en malt tekstur per person i `assets/folk/`: `<id>.webp`, `<id>_lav.webp` til Lav og `<id>_n.webp` med helling og blankhet. Skygge i folder, slitte kanter og strøk er malt inn i teksturen. `folk.json` sier hvem som har hendene opptatt.
- De som ikke er mennesker, ligger i `tools/folk/vesener.py`: marmæle, selkone, skarvemann, torskekonsul, nøkk, skipsnisse, krabbekone og steinkall. `ledd = 'fast'` på et lag følger hofta (haler, tønner). `sist: true` i `npcs.json` gir personen sti etter alle andre, så gamle stier på øya ikke flytter seg.
- Portretter: `python3 tools/folk/lag.py portrett [id ...]` og til slutt `... pakk`. `sdf.py` er formene, `kropp.py` hoder, hender og klær, `mal.py` penselstrøkene i portrettene. Begge deler bygger på samme form.
- `Figur` (`scripts/world/figur.gd`) er figuren i spillet. Eieren setter `gait`, `walk`, `look` og `sit`. Pust, vektflytting, blikk og blunk går av seg selv, og regnes sjeldnere på avstand og på Lav. `Models.make` gir en `Figur` når teksturen finnes. Materialet er `shaders/folk.gdshader`.
- Se på figurer uten resten av spillet: `godot --path . res://scripts/dev/figur_bilde.tscn -- --windowed ut.png gang npc_jorn fisher` (eller `spring`, `snu`, `sitt`, `alle`). I driveren setter `naer <id> [avstand] [høyde] [grader]` kameraet tett på en person.
- `npcs.json`: `model` er `npc_<id>`, uten `tint`. `at: [x, z, vending]` gir fast plass i ei havn, og `at: ["kai", meter fra enden, vending]` plass på kaia. `still: true` er for folk som ikke rører hodet. `twin_model` er modellen til den andre i et par.
- `Portrait` (`scripts/ui/portrait.gd`) viser portrettet. `oyne.json` sier hvor øynene er, så de kan bli borte når forstanden svikter.

## Arbeid på sjøen
- Redskap, oppgraderinger, notater, sted og oppdrag ligger samlet i `data/sjo.json` og legges til de andre listene av `Data`.
- `scripts/ui/`: `Hauling` (trekke teine), `TrawlPanel`, `Salvage` (skrape vrak), `SeaUI` (vinduene).
- Skrap ligger i lasterommet til man legger til kai (`Game.unload`). Trålt fisk har `q` = 0,55 i lasta.
- Test: `tools/scenarier/sjo_a.txt` til `sjo_e.txt`. Bilder av ting lages med `tools/bake_items.tscn`, modellene med `tools/blender/pr_sjo.py`.
- Automatisk spiller: `tools/scenarier/gjennomspilling.txt` spiller hele hovedhistorien (`mode=all` tar alle oppdragene, `end=brent|fullfort|bli|hjem|falskt` velger slutt, `etter=1` spiller videre etter slutten, `from=`/`snap=` starter fra og lagrer mellom oppdrag). `gangveger.txt` går til alle folk og tjenester i havnene, `seilas.txt` sjekker at båten kommer til alle kaier og funnsteder. Kjør med `--headless --fixed-fps 60`. Linjer med `FAIL` er feil, `Q` er fullførte oppdrag. Koden ligger i `scripts/dev/playthrough.gd`.

## Fiske, handel, fart og lesbarhet

- **Fiske.** `data/agn.json` har agnene og hva hver art liker: agn, dybde, vær og kampstil (`kamp`). `FishSpots.roll(sone, snøre, agn, dybde)` velger fisken, og `Fishing.KAMP` er de ni måtene den slåss på. Før snøret går ut, velger spilleren agn og dybde (`Fishing.rig`). Valget ligger i `Game.S.rigg`. Måling: `playthrough kamp=alle`. Test: `tools/scenarier/fisk.txt`.
- **Handel.** `data/handel.json` og `scripts/world/handel.gd` (`Handel`): prisene i hver havn, lageret som synker med omtrent en halvpart i døgnet, og oppslagstavla med nye bestillinger hver dag. Alt ligger i `Game.S.handel`. `frakt` blir liggende i lasta til den er levert. Test: `handel.txt`.
- **Jevn fart.** `scripts/world/jevn.gd` (`Jevn`) senker 3D-oppløsningen og hvor langt småting vises når bildene kommer for sent, og hever den igjen når det er plass. Menyer og tekst er alltid skarpe. `Settings.v.auto` slår det av og på. Test: `jevn.txt`.
- **Fartstest.** `scripts/world/fartstest.gd`, fra innstillingene i hovedmenyen eller med `--fartstest` på kommandolinja. Resultatet skrives til `user://fartstest.txt`.
- **Tekststørrelse.** `Settings.v.text` setter `Style.k`. `Style.label`, `para` og `button` ganger selv. Ny tekst i vinduer må bruke dem eller `Style.px()`. `Hud` vokser ut fra hvert hjørne med `_grow`. Fangstboka og kartet har fast oppsett og vokser ikke.
- **Egne taster.** `Settings.keys` er tastene som gjelder nå, og `Settings.KEYS` er de som følger med. `rebind` bytter plass hvis tasten er opptatt. Vinduet er `scripts/ui/keys_view.gd`. Test: `lesbart.txt` og `lesbart_sjo.txt`.
- **Råd underveis.** `scripts/ui/tips.gd` (`Tips`): et nytt råd får en linje i `LIST` og en `ok_<id>()` som sier når det er bruk for det. Viste råd ligger i `Game.S.tips`. De er av i prøver.
- **Etter slutten.** `data/etter.json` har det folk sier, oppdragene `e01` til `e08`, replikkene og teksten som åpner hver av de fem fortsettelsene. `Game.go_on()` setter flaggene `etter` og `etter_<slutt>`, og koden spør med `Game.after("bli")`. Samtaler her går foran det samme folk sa før. Velger spilleren hovedmenyen etter slutten, står lagringen like før valget. Test: `etter_<slutt>.txt`.

## Styring og menyer
- Alle handlinger ligger i `Settings.KEYS` og `Settings.PADS`. `Pad` (`autoload/pad.gd`) vet om spilleren bruker håndkontroll, tegner knappene og rister. Skriv `{action}` i tekst, så setter `Pad.fill` inn riktig tast eller knapp.
- `PadNav` (`scripts/ui/pad_nav.gd`) gir alle vinduer i `ui.stack` styring med piltaster og kontroller. Et vindu laget med `ui._window` og `Style.button` virker uten mer kode.
- Metadata på vinduet: `locked` (kan ikke lukkes), `back` (Callable for B og Esc), `tabs` (func(k), LB/RB og PgUp/PgDn), `flip` (func(k), LT/RT), `first` (knappen som velges først), `help` (ekstra hjelp nederst). Knapper med metadata `tab` er faner.

## Fangstbok, mat og båtpynt
- `FishBook` viser artene fra `fish.json`. Rekorder ligger i `Game.S.caught`: `max`, `min`, `n`, `day`, `at`, `best_day`, `best_at`. Merkene som gir pynt står i `FishBook.GOALS`.
- Tegningene i `assets/bok/` lages av `tools/bilder_bok.sh` (Godot baker fisken, `tools/bok.py` tegner). Kjør den når det kommer nye arter.
- `data/mat.json`: råvarer og retter. `gives` er `mot`, `styrke`, `hand`, `nese`, `bein`, `stille`, `nattsyn` eller `feil`. Bare ett måltid virker om gangen. Koden spør med `Game.buff("mot")`. Tjenesten eller innredningen `stove` åpner `Galley`.
- `data/pynt.json`: farger (`looks`) og pynt. Plassene på båten står i `BoatDecor.SPOT`. Malingen treffer flatene i `boat.glb` med materialene `Paint_Skrog`, `Paint_List`, `Paint_Hus` og `Paint_Navn`. Mangler de, sier Jørn at han er tom for maling.
- Modellene lages av `tools/blender/pr_mat.py` og `pr_pynt.py`, bildene av `tools/bake_items.tscn`.
- Test: `tools/scenarier/systemer.txt`. Bilder: `systemer_bilder.txt`. `pad <knapp>` i driveren trykker på kontrolleren.

## Vær og døgn
- Alt ligger i `scripts/world/sky.gd`. `KEYS` er fargene gjennom døgnet, `WEATHER` er de fem værtypene. Været skifter hver femte time (`_roll`), og det første døgnet er bestemt.
- `force("storm", sekunder)` låser været, `strike(retning, avstand)` lager et lyn, `forecast()` er det barometeret viser.
- Regn, ringer på vannet og skoddebanker (`rain`, `splash`, `mist`) flyttes av shaderen og koster ingen regnetid. `splash.gdshader` bruker de samme bølgene som `ocean.gdshader`.
- `wet` settes på bakke, hus og planter, `rain` og `storm` på havet. Shadere som ikke har dem, påvirkes ikke.
- Skyteksturen lages av `tools/textures.py`, torden av `tools/audio/sfx.py`. `tegnetid <navn>` i driveren måler tegnetid.

## Rom man kan gå inn i
Kroa, landhandelen, kirka, fyret, Signes bu, Klokkerhola, Iskjelleren, Brevrommet og D/S Fremad.
- `data/rom.json`: ett oppslag per rom. `inn` er døra (`harbor` + `building`, `poi` eller `decor`), `ting` er det man kan se på, `folk` og `gjester` hvem som sitter der når, `lys` og `luft` stemningen, `sloyfer` og `lyder` lyden. Oppdrag og notater som hører til rommene ligger i samme fil.
- `scripts/world/interiors.gd` (`main.inne`) bygger rommet når døra åpnes, 400 m under døra, og river det når man går ut. Verden er skjult og står stille imens, så rommet får hele maskinen. Kart, oppdrag og havn virker som ute fordi x og z er de samme. Lagring inne legger plassen utenfor døra.
- Det som er sett eller tatt, står i `Game.S.flags` som `rom_<rom>_<ting>`. Ikke endre id-ene.
- Modellene: `tools/blender/pr_rom.py` (`python3 tools/blender/props.py rom_kro`). Deler som heter `Koll` er usynlige vegger, `Vindu` får lyset utenfra. Lydene: `tools/audio/rom.py`.
- `lift` i `prop.gdshader` løfter mørke flater inne (`loft` i `rom.json`). Uten det blir bakt skygge svart.
- `"mork": true` tenner lykta når man går inn.
- Test: `tools/scenarier/rom.txt` går inn i alle rommene, ser at alt kan nås til fots og bruker alt. `rom inn <id>` og `rom se x,y,z,tx,ty,tz` i driveren er for skjermbilder.

## Fysikk
- Motoren er Godots egen. Jolt ble prøvd, men da hekter spilleren seg fast i møbler og gjerder han før gled forbi. Lagene er 1 hus og folk, 2 bakken, 4 løse ting og 8 skroget på Terna. Stråler som leter etter vegger og golv, må ha maske 1.
- `scripts/world/fysikk.gd` (`world.fysikk`): tønner, kasser, kister, teiner, tauverk, rekved, glasskuler og småstein. `TING` har vekt, flyteevne (`flyt` er delen under vann i ro, over 1 synker), form og lyd. Alt av disse slagene som settes ut med `put(..., near)`, blir løst av seg selv i `Island.finish()`.
- Tingene tegnes av ett MultiMesh per slag og øy, og får først en kropp når spilleren er innen 24 til 42 m. Bakken får kollisjon i ruter på 48 m etter behov. I ro sover alt og koster ingenting.
- Spilleren dytter ved å gå mot noe, løfter med {use} (opptil 30 kg), kaster med {reel} og velter tønner. Plassen til tingene lagres ikke. De står der de hører hjemme når spillet lastes.
- Oppdrift regnes i seks punkter mot havflata. `plask` og `_smell` lager lyd og sprut, og skremmer dyr i nærheten.
- `Fysikk.vind` er vinden i m/s med kast. Den driver båten, tauene, løvet og bøyene. `ri()` er fjæra som bøyer, blåser og fortøyde båter duver på.
- `scripts/world/tau.gd`: fortøyningene mellom Terna og kaia (Verlet).
- `Boat._float` har treghet i hiv, stamp og rulling, og `_naturen` er vind, bølgedrag og fortøyning. Full last gjør båten tyngre.
- Planter bøyer seg med kastene og viker for den som går (`plant.gdshader`: `trykk`). Klær på snor blafrer (`Models.plagg()`, `flagre` i `prop.gdshader`).
- Test: `tools/scenarier/fysikk_*.txt`. Bilder: `fysikk_bilder.txt` og `fysikk_bilder2.txt`.

## Regler
- Lydsløyfer må ikke få ny styrke hvert bilde. Rund av til trinn, ellers kan lydtråden i Godot krasje.
- Aldri endre id-er i `data/`, for lagrede spill bruker dem.
- Bølgene regnes ut både i `shaders/ocean.gdshader` og `Ocean.height`. Endre begge.
- Statiske modeller på øyer slås sammen i `Island.finish()`. Ting som skal bevege seg, må ikke lages med `put()`.
- Glow-materialet følger døgnet. Bruk `fx = true` i `Models.make` for øyne og magi.

## Steder med eget preg

`data/places.json` bestemmer hvordan hver havn, hvert funnsted og hver øy ser ut:

- `harbors`: kai, lyktefarge, bakke, hus (`buildings`, samme rekkefølge som i `harbors.json`), pynt (`extras`), røyk og arbeidsskift. `x` går langs land og `z` mot sjøen, målt i meter fra midten av tunet. `shore` måles fra vannkanten i stedet.
- `pois`: egen modell for et funnsted og det som hører til rundt det.
- `islands`: farger i terrenget, planter og stemning (farge, styrke, tåke).

`scripts/world/landmarks.gd` setter alt på plass og styrer det som rører seg. Modellene lages av `tools/blender/pr_harbors.py` og `pr_sites.py`.

Husene, blikkfangene og utstyret på tunene lages av `tools/blender/pr_rikt.py`. Den bygger videre på husene i `pr_harbors.py`:

- Det store (tårn, bislag, takutstikk, skjeve vegger) ligger i husmodellen og vises alltid.
- Småtingene (garn, tau, stiger, skodder, ved) ligger i en egen modell, `rik_<hus>`. `Island.put` setter den oppå huset på Middels og Høy, og Lav slipper den.
- Hver havn har ett blikkfang i `extras`: `losvakta`, `fiskekran`, `stopul`, `paletarn`, `skrueport`, `loddstativ` og `maistang`.

`scripts/world/yards.gd` fyller tunene og stikantene. `tun` for hver havn i `data/places.json` sier hvilke gjerder, store ting og småting som brukes. Skriptet regner ut rutene folk går fra tunet til alt på øya og holder dem åpne. Småting får en rund kollisjonsform, så ingen henger fast. Nye modeller skal inn i gruppene i `tools/teksturer/merk.py` og merkes. Kjør `bake_terrain.tscn` når noe med `r` eller `front` flyttes.

### Landskapet mellom husene

- `Terrain` lager formen: knauser, søkk, bekker, tjern og hulveger, og stier som bukter seg. Nullholmen er trappet i like trinn, Passergrunnen har ringer og Hvalgrava har dyner. `_slakk` holder stiene under 0,6 i stigning, og `_detalj` lar stranda være slak. Alt ligger i `terreng.bin`, også vannet (`vann`).
- `scripts/world/landskap.gd` setter ut det som står langs stiene, etter listene i `data/langs.json`: store ting, skogholt og kratt i klynger, par langs stien (`rad`), porter og funn med en kort tekst. Vannet er ett nett per øy med `shaders/vann.gdshader`.
- Modellene lages av `tools/blender/pr_land.py`, og buskene av `tools/teksturer/planter.py --busker`.
- Lav kvalitet får samme terreng og de samme funnene, men omtrent en tredel av plantene og de store tingene.
- Driverkommandoen `langs <øy>` tar bilder i øyehøyde langs stiene, og `funn <øy>` tar bilde av hvert funn og tjern.

Driveren har fire kommandoer for å se på dette: `view <havn|øy|funnsted> x y z tx ty tz` (fritt kamera), `pois <øy>` (bilde av hvert funnsted fra stien) og `tour <havn>` (går til alle folk, tjenester og funnsteder til fots) og `dock <havn>` (legger båten til kai). `tools/scenarier/turer.txt` går alle sju havnene.

## Monstre, nattfarer og krefter

- `scripts/world/deep.gd` (`Deep`): draugen, agnet, sluket, klyngerne og blindhvalen. `Threats` velger hva som kommer, og fra hvilken dag.
- `scripts/world/nightfolk.gd` (`Nightfolk`): landmåleren, gasten og jordhendene, bare til fots i mørket. Taraværet og Umaløya er trygge, og det er alltid trygt innendørs.
- `scripts/world/powers.gd` (`Powers`) og `scripts/ui/powers_hud.gd`: seks krefter fra merkesteinene. Hver bruk koster forstand og gjør spilleren mer «oppmålt» (0 til 100). Ved 100 kommer oppgjøret. Målet synker for hver dag, og raskt på Taraværet.
- `data/krefter.json`: kreftene, merkesteinene, notatene og sideoppdraget `k01`. `Data` fletter den inn i det andre innholdet.
- Modellene lages av `tools/blender/cr_dypet.py`, lydene av `tools/audio/sfx.py`.

Prøvene er `tools/scenarier/skrekk_*.txt`. Nye steder på øyene endrer stiene, så `assets/baked/terreng.bin` må bakes på nytt etter fletting med annet som flytter steder.

## Utseendet
Reglene står i `design/stil.md` i prosjektmappa. `shaders/malt.gdshaderinc` har penselstrøk, fargekurve og lys i trinn, og brukes av `prop`, `plant` og `terrain`. `tools/malt.py` lager penselteksturen, `tools/ui_flater.py` menyflatene og `tools/blender/pr_stil.py` klipper, utstyrsklynger og gress. `scripts/ui/brush.gd` er penselfilteret over bildet, og er av på kvalitet Lav. `Island._cliffs` setter ut klippene; `cliffs` i `data/places.json` skrur mengden per øy, og `heaps` per havn velger klyngene.

## Liv i verden

- `scripts/world/wildlife.gd`: måker, kråker, skarv, ærfugl, sel, sau, høns, katt, hund, niser og hval. Hvert slag tegnes i ett kall (MultiMesh), og `shaders/dyr.gdshader` beveger bein, vinger og hode. `world.life.scare(punkt, radius)` skremmer dem og gjør det stille ei stund. En MultiMesh med `use_custom_data` må også ha `use_colors`, ellers blir modellen svart i GL ES.
- `scripts/world/traffic.gd`: rutebåten Magna, sjarker, skøyte og jekt som går faste ruter på dypt vann, og sjømerker. Båtene står i `data/liv.json` (`boats`). De viker, svarer på hornet og kan preies. `world.traffic.take(i)` lar en båt forsvinne.
- `scripts/world/routines.gd`: dagsrutinene. `rutiner` i `data/liv.json` er `{person: [[time, plass]]}`, der plass er `"hjem"` eller `[x langs land, z mot sjøen, vending]` fra midten av havna. Folk stanser når du kommer nær. `rec.inne` hører til rommene inne og røres ikke her. `folk` er antall uten navn i hver havn, `replikker` er det de sier.
- `scripts/world/details.gd`: pynt i havnene (`havnepynt`), fortøyde båter (`fortoyd`), varder og steingjerder. Pynten slås sammen med øya og koster ingen tegnekall.
- `scripts/player/boat_detail.gd`: synlige oppgraderinger, fangst og bulker, instrumentene i styrhuset, hendene, stanga og figuren om bord. Delene heter `<plass>_<trinn>` i `baatdeler.glb`.
- Modellene lages med `tools/blender/pr_liv.py`, lydene med `tools/audio/liv.py`. Test: `tools/scenarier/liv.txt`.

## Teksturer
30 flislagte, malte flater lages av `tools/teksturer` (numpy, scipy, pillow). `materialer.py` beskriver hver flate, `pensel.py` er verktøyene.
- `python3 tools/teksturer/lag.py [navn]` lager farge, normal, ruhet, høyde og AO i `/tmp/teksturer`. `pakk.py` setter dem sammen til `assets/textures/flater*.webp` og `relieff*.webp` (ett lag per flate).
- Lyng, gress, grus og strand er laget av fotografier i `tools/teksturer/foto/`. `foto.py` jevner ut lyset, får kantene til å møtes og gjør fotoet om til noen få malte toner i spillets palett. Legg et nytt `<flate>.jpg` der og før det opp i `kilder.json` for å bytte. Uten fila brukes den malte flata.
- Fotografiene er fra Unsplash (https://unsplash.com/license, fri bruk og endring): strand av John Salzarulo, grus av Avinash Kumar, gress av Yura Stroganov, lyng av Oscar McGlone. Lenkene står i `kilder.json`. Bruk ikke bilder merket Unsplash+.
- `fjaere <øy>` og `langs <øy> [mål]` i driveren tar bilder av bakken i øyehøyde.
- `python3 tools/teksturer/merk.py` gir modellene teksturkoordinater og materiale. **Kjør den hver gang modeller er laget på nytt** (`build.sh` gjør det selv). Den kan kjøres om igjen uten skade. Gruppene øverst i fila sier hva slags modell det er, `velg()` velger materiale etter farge og form. Umerkede modeller får det gamle utseendet.
- Materialnummeret ligger i alfa i hjørnefargen: `(nr * 8 + 4) / 255`. Nye flater legges sist, så numrene ikke flyttes.
- `Models._flater` bytter lag etter kvalitet. Lav bruker 512-lagene uten relieff, altså like mange teksturoppslag som før (to). Lagene er globale shaderparametre, så kopier av materialene trenger ingenting.
- `planter.py` maler plantearket (`assets/textures/planter.webp`) og lager plantemodellene av kryssende kort. De tegnes av `plant.gdshader`, står i `Models.KORT` og slås ikke sammen med andre modeller. `EKSTRA` i `island.gd` er bregne og kjeks.

## Musikk, lydbilde og øyeblikk
Tekst, havnemusikk og drømmer står i `data/stemning.json`.
- `autoload/sfx.gd`: `music(id, sekunder)` toner over og husker hvor stykket slapp, `sting(id)` spiller et kort motiv mens musikken viker, `far(id, punkt)` er lyd fra et sted i verden, `duck`, `hush` (alt blir stille), `muffle(hz)` (det som høres utenfra dempes) og `room(true)` (klang på effektene). Nye sløyfer må stå i `LOOPS`, og i `UTE` hvis de høres utenfra. `TRIM` er fast styrke på sløyfer som ellers overdøver resten.
- `scripts/world/mood.gd` (`main.mood`): `choose` velger musikk etter fare, havn, vær og klokkeslett, og `music` legger inn pauser. `unease` styrer uro-laget. `_scape` er lydbildet: sjø, vind, brenning, kai, skog, skrog og rigg etter hvor du står. Lyden av vær og sjø settes her og ikke i `sky.gd`.
- `scripts/world/moments.gd` (`main.moments`): tolv små øyeblikk. Et nytt får `ok_<id>`, `make_<id>`, eventuelt `do_<id>`, et tall i `LIFE` og tekst i `stemning.json`. De kommer høyst én gang i døgnet hver, og aldri mens noe farlig er ute.
- `scripts/world/scener.gd` (`main.scener`): åpning, første ankomst til en havn, drøm og morgen. Et trykk hopper over. Mens `scener.on` er sann, står spillet og tida stille.
- Lydene lages av `tools/audio/stemning.py` (`--alle` kjører fire om gangen, omtrent to minutter). `tools/audio/check.py` måler dem.
- I prøver (`--run=`) er scener og tilfeldige øyeblikk av. `scene aapning|ankomst <havn>|drom|morgen` og `oyeblikk [id]` viser dem, og `--oyeblikk` slår på de tilfeldige. `opptak <navn> <sekunder>` tar opp hele lydmiksen til wav (uten `--fixed-fps`). Test: `tools/scenarier/stemning.txt`.
