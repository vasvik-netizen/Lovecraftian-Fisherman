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
- `python3 tools/folk/lag.py modell <id>`, `... portrett <id>` og til slutt `... pakk`. `sdf.py` er formene, `kropp.py` hoder, hender og klær, `mal.py` penselstrøkene.
- `npcs.json`: `model` er `npc_<id>`, uten `tint`. `at: [x, z, vending]` gir fast plass i ei havn, og `at: ["kai", meter fra enden, vending]` plass på kaia. `still: true` er for folk som ikke rører hodet. `twin_model` er modellen til den andre i et par.
- `Portrait` (`scripts/ui/portrait.gd`) viser portrettet. `oyne.json` sier hvor øynene er, så de kan bli borte når forstanden svikter.

## Arbeid på sjøen
- Redskap, oppgraderinger, notater, sted og oppdrag ligger samlet i `data/sjo.json` og legges til de andre listene av `Data`.
- `scripts/ui/`: `Hauling` (trekke teine), `TrawlPanel`, `Salvage` (skrape vrak), `SeaUI` (vinduene).
- Skrap ligger i lasterommet til man legger til kai (`Game.unload`). Trålt fisk har `q` = 0,55 i lasta.
- Test: `tools/scenarier/sjo_a.txt` til `sjo_e.txt`. Bilder av ting lages med `tools/bake_items.tscn`, modellene med `tools/blender/pr_sjo.py`.
- Automatisk spiller: `tools/scenarier/gjennomspilling.txt` spiller hele hovedhistorien (`mode=all` tar alle oppdragene, `end=brent|fullfort|bli|hjem|falskt` velger slutt, `from=`/`snap=` starter fra og lagrer mellom oppdrag). `gangveger.txt` går til alle folk og tjenester i havnene, `seilas.txt` sjekker at båten kommer til alle kaier og funnsteder. Kjør med `--headless --fixed-fps 60`. Linjer med `FAIL` er feil, `Q` er fullførte oppdrag. Koden ligger i `scripts/dev/playthrough.gd`.

## Vær og døgn
- Alt ligger i `scripts/world/sky.gd`. `KEYS` er fargene gjennom døgnet, `WEATHER` er de fem værtypene. Været skifter hver femte time (`_roll`), og det første døgnet er bestemt.
- `force("storm", sekunder)` låser været, `strike(retning, avstand)` lager et lyn, `forecast()` er det barometeret viser.
- Regn, ringer på vannet og skoddebanker (`rain`, `splash`, `mist`) flyttes av shaderen og koster ingen regnetid. `splash.gdshader` bruker de samme bølgene som `ocean.gdshader`.
- `wet` settes på bakke, hus og planter, `rain` og `storm` på havet. Shadere som ikke har dem, påvirkes ikke.
- Skyteksturen lages av `tools/textures.py`, torden av `tools/audio/sfx.py`. `tegnetid <navn>` i driveren måler tegnetid.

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
