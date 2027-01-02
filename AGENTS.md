# Til deg som koder i dette repoet

Spillet heter Marbakken: et 3D-fiskespill med skrekk og mysterium, laget i Godot 4.6.3 med GDScript. Det må gå jevnt på en Raspberry Pi 500. Antigravity og andre kodeverktøy leser denne fila av seg selv. Hold den oppdatert når noe her endrer seg.

## Hvor den nyeste koden er (2. januar 2027)

- Nyeste gren er `claude/project-thread-8sik4d`. Den inneholder også pull request 1 og 2. `main` er eldre til noe er flettet.
- Start ny jobb fra den grenen så lenge pull requesten ikke er flettet. Er den flettet, start fra `main`.
- Pull request 1 (finere sjø, fjell og nattlys) og 2 (fysikk) ligger inni den nyeste. Flettes den nyeste, er alle tre med.
- Lag en egen gren til hver jobb. Ikke skyv rett til `main`.

## Det som er nytt

1. **Fiske.** Spilleren velger agn og dybde før snøret går ut. Været påvirker hva som biter, og artene slåss på ni ulike måter. `data/agn.json`, `scripts/ui/fishing.gd`, `scripts/world/fish_spots.gd`.
2. **Handel.** Hver havn har egne priser, prisen faller når det selges mye av det samme, og oppslagstavla har nye bestillinger hver dag. `data/handel.json`, `scripts/world/handel.gd`.
3. **Jevn fart.** Spillet senker 3D-oppløsningen når det går tregt. Det finnes en fartstest i innstillingene i hovedmenyen. `scripts/world/jevn.gd`, `scripts/world/fartstest.gd`.
4. **Lesbarhet og styring.** Fire tekststørrelser, egne taster og råd underveis. `autoload/settings.gd`, `scripts/ui/keys_view.gd`, `scripts/ui/tips.gd`.
5. **Etter slutten.** Spilleren kan spille videre i en verden som er merket av valget, med åtte nye oppdrag. `data/etter.json`, `Game.go_on()`.
6. **Bakken.** Lyng, gress, grus og strand er laget av fotografier fra Unsplash som er malt om. `tools/teksturer/foto.py`, kilder i `tools/teksturer/foto/kilder.json`.

## Regler

- Id-er i `data/` endres aldri, for lagrede spill bruker dem.
- All tekst i spillet, kommentarer og nye navn er på norsk.
- Nye felt i lagringen skal inn i `Game.fresh()`, så gamle lagringer fortsatt virker.
- Lydsløyfer må ikke få ny styrke hvert bilde.
- Bølgene regnes ut både i `shaders/ocean.gdshader` og `Ocean.height`. Endre begge.
- Bruk `Style.label`, `Style.para`, `Style.button` eller `Style.px()` til tekst i vinduer, ellers følger den ikke tekststørrelsen.
- Skriv `{use}` og lignende i tekst om taster. `Pad.fill` setter inn riktig tast.
- Flyttes steder eller folk på øyene, må `assets/baked/terreng.bin` bakes på nytt. `tools/build.sh` gjør det.
- Mer om hvert system står i `README.md`. Formatet på innholdet står i `docs_format.md`, og stilen i `design/stil.md`.

## Prøv før du leverer

- Kjør `godot --headless --import` etter nye filer.
- Prøvene ligger i `tools/scenarier/`. Linjer med `FAIL` er feil. Kjør alltid `innhold.txt`, og den prøven som hører til det du har endret.
- Prøver som lagrer bilder, trenger en skjerm eller `xvfb-run`. De henger med `--headless`.
- `gjennomspilling.txt` spiller hele hovedhistorien av seg selv.

## Planen videre

Dette er forslag. Eieren av spillet har ikke bestemt rekkefølgen ennå, så spør før du begynner på et av dem.

1. Kjør fartstesten på en ekte Raspberry Pi 500. Farten der er ikke målt ennå, og resultatet bør avgjøre hva som må gjøres lettere.
2. Spill den første timen selv, og juster priser, bestillinger og hvor hardt fisken drar.
3. Prøv Windows-utgaven på en ekte PC.
4. La teksten i fangstboka og på kartet følge tekststørrelsen. Den er fast i dag.
5. Lag flere bestillinger på oppslagstavla og flere oppdrag etter slutten.
