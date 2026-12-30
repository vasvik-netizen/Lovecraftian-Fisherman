# Marbakken

3D-fiskespill med skrekk og mysterium for PC og Raspberry Pi 500. Godot 4.6.3, GDScript, Compatibility-tegner.

- `data/` alt innhold som JSON. Formatet står i `docs_format.md`.
- `autoload/` `Data` (leser JSON), `Game` (tilstand, vilkår, effekter, oppdrag, last, lagring), `Settings`, `Models` (glb og materialer), `Sfx` (lyd).
- `scripts/world/` `Terrain` (høydefelt), `Island`, `World` (folk, steder, bruk), `Ocean`, `SkyRig` (døgn og vær), `FishSpots`, `Threats` (monstre).
- `scripts/player/` `Boat`, `Walker`, `CameraRig`.
- `scripts/ui/` `UI` (alle skjermbilder), `Hud`, `Fishing`, `HoldView`, `ChartView`, `Style`.
- `shaders/`, `assets/` (modeller, lyd, fiskebilder, støy, fonter).
- `tools/` `build.sh` bygger alt. `blender/`, `audio/`, `textures.py` og `bake_icons.tscn` lager assets på nytt.

## Test og skjermbilder
`godot --path . --fixed-fps 60 -- --windowed --run=<scenario.txt> --out=<mappe>`
Kommandoene står i `scripts/dev/driver.gd`. Scenarioene ligger i `tools/scenarier/`: `start.txt` spiller første oppdrag, `innhold.txt` går gjennom alle samtaler, steder, stier, monstre og skjermbilder.

## Regler
- Aldri endre id-er i `data/`, for lagrede spill bruker dem.
- Bølgene regnes ut både i `shaders/ocean.gdshader` og `Ocean.height`. Endre begge.
- Statiske modeller på øyer slås sammen i `Island.finish()`. Ting som skal bevege seg, må ikke lages med `put()`.
- Glow-materialet følger døgnet. Bruk `fx = true` i `Models.make` for øyne og magi.
