# Stilguide: mørkt, malt, slitt

Kilde: Åtte referansebilder (Dredge og Dreadmoor), 30.12.2026. Fargene er målt i bildene eller lagt tett på dem.
**Kort sagt: Dredge bestemmer flater, lys og palett. Dreadmoor bestemmer slitasje, rust og hvor tett det står med ting.**

## Fem regler
1. **Mørkt først.** Omtrent to tredeler av bildet skal være mørkere enn `#5a5048`. Det lyse er himmelstripa, skumkanten, lamper og vinduer, ikke bakken eller veggene.
2. **Silhuett før detalj.** Alt skal kunne kjennes igjen som svart form mot himmelen. Skjevt, spisst, høyt og smalt er bedre enn firkantet.
3. **Penselstrøk, ikke støy.** Flater deles i 2–4 tydelige toner med kantete overganger. Aldri myke gradienter, fotoaktig støy eller strukne teksturer.
4. **Varmt lys, kald skygge.** Lyssiden dras mot oker, skyggen mot blåsvart. Aldri nøytral grå.
5. **Alt er brukt.** Rust renner nedover fra jern, maling flasser, tre er mørkt nederst, og stein har våt kant ved sjøen.

## Palett
| Bruk | Mørk | Mellom | Lys |
|---|---|---|---|
| Berg og stein | `#171414` | `#2f2a2b` | `#564e4e` |
| Lyng og jord (hovedfarge på land) | `#2d1b17` | `#52332f` | `#7f5038` |
| Vissent gress, mose | `#26241a` | `#48442a` | `#6e6238` |
| Tre, tjæret og værslitt | `#1e1a1c` | `#39302d` | `#766b5b` |
| Maling: falurød / skittenhvit / flaskegrønn | `#3a1a17` / `#54504a` / `#16282a` | `#64291f` / `#8a8274` / `#274640` | `#8c3c2a` / `#b5ab98` / `#4c6b5f` |
| Rust | `#3b1d14` | `#7d3b22` | `#b0622e` |
| Sjø (djup, grunn, skum) | `#0b1518` | `#1d2c2d` | `#cfccbc` |
| Himmel, skumring | `#4a4247` | `#ba8568` | `#d3a57c` |
| Himmel, dag | `#394750` | `#6b7a80` | `#a9aca0` |
| Himmel, natt | `#05080c` | `#101c24` | `#2a3a40` |

**Aksenter, under 5 % av bildet:** lampelys `#ffc46b`, vinrød `#5a1f24` (menyer, titler), fare `#c22a3a`, det unaturlige `#9fce9a` (sykt grønt, bare for det som ikke hører til).

Rene, mettede grønn- og turkisfarger brukes ikke. Umåløya er med vilje litt for grønn og litt for fin, men dempet mosegrønn, ikke neon. Terrengshaderen kapper overskuddet av grønt.

## Lys
- Ett hovedlys, lavt på himmelen. Lange skygger. Aldri høy, hvit middagssol: også kl. 12 er det overskyet eller skrått lys.
- Skygger er mørke, men aldri svarte: de fylles av blått lys fra himmelen ovenfra og varmere gjenskinn nedenfra (`shaders/luft.gdshaderinc`, tallene settes i `SkyRig._air`). Mål `FILL`, `LIFT_SUN` og `LIFT_AMB` i `sky.gd` før du lysner en modell.
- Skyene kaster skygge på land og sjø, så sola faller i flekker. Relieff og blanke korn tones ut på avstand, ellers flimrer de.
- Vinduer og lykter kaster lys på bakken og speiles i sjøen. Det skjer av seg selv når flaten har materialet «Glow» og lykta er laget med `world.add_lamp`.
- Lysstråler fra lav sol og måne ligger i penselfilteret (Middels og Høy).
- Nye shadere som skal ligge i verden, må inkludere `luft.gdshaderinc` og sette `FOG` fra `dis()`, ellers får de feil dis.
- Lyset faller i trinn (skygge, halvtone, lys) med oppflisset kant. Det gjør felleskoden i `shaders/malt.gdshaderinc`.
- Tåka er disen i maleriet: den skiller lagene, så øyer bak blir flate silhuetter i 2–3 toner.
- Natt: det skal være mulig å styre båten uten lykt, men så vidt. Lampelyset er det eneste varme.

- Disen er mørkere oppover under tunge skyer og om natta (`dis_tetthet.w`), så fjell alltid er mørkere enn himmelen bak.

## Sjø
- Dønningene bærer bildet: mørke daler, litt lysere rygger. Strøkene er bare en svak tone oppå, ellers blir sjøen urolig.
- Skum er korte strøk på toppene, og vindstriper i storm. Aldri rutenett, og aldri gult.
- Sol og måne gir ei gate av små glimt. Lyskasteren på båten (`kaster` i `ocean.gdshader`) er ei varm vifte foran baugen.
- Kjølvann og baugbølge tegnes i ett nett av `Boat._wake` og `_baug`. `UV2.x = 1` er baugbølga.

## Fjell
- `Terrain._hulhet` regner ut kløfter og rygger og legger tallet i `UV.x`. Shaderen gjør kløfter mørke og kalde og rygger bleke og varme.
- På avstand leses berget som store flater. Teksturkornet tones ned og fargelagene på skrå gir form.
- Ikke forskyv teksturkoordinater med `malt.png`. Strøkene har harde kanter og gir marmormønster.

## Teksturer og materialer
- Fotografier kan brukes som grunnlag for bakken, men bare gjennom `tools/teksturer/foto.py`, som gjør dem om til malte toner.
- Felles penseltekstur: `assets/textures/malt.png` (R = brede strøk, G = renn og rust nedover, B = små strøk, A = flekker). Den legges på i shaderen etter modellens mål, så modellene trenger ikke UV.
- Modellene har farge i hjørnene. Det `Models.make` lager, får malt materiale av seg selv. Lag ikke egne `StandardMaterial3D`.
- Ingen blank plast. Bare sjø, våt stein, glass og fisk har glans.

## Figurer og portretter
- Hud `#4a2f28` → `#9a6a50` → `#d0a27c`, ytterste lyskant `#e6cfa8` på én side.
- Klær i mørke jord- og sjøfarger, og ett plagg med aksent (lue, skjerf, forkle).
- Ansikt i flater: øyehuler i skygge, tydelig nese og kinnbein. Portretter males med kantete strøk mot mørk bakgrunn, lyset fra høyre.
- Hver figur skal kunne kjennes igjen på hatt, holdning og redskap alene.

## Himmel og vær
- Skyer er store, malte former med lys kant og mørk bunn, ikke jevnt slør.
- `deep` og `shallow` som himmelen gir sjøen, skal ligge nær radene «Sjø» over. Sjøshaderen demper dem uansett, så turkis slipper ikke gjennom.
- Regn og storm gjør alt mørkere og mer blåsvart, ikke gråere og lysere.

## Menyer
- Nesten svarte flater (`#100e10`, 94 %), tynn beinhvit strek, vinrød titteltavle på toppen, slitte kanter.
- Tekst beinhvit `#e4dbc3`. Fokus og valg vises med lys ramme og vinrød fyll. Dempet tekst skal fortsatt være lett å lese.

## Raspberry Pi 500 (kvalitet «Lav»)
- Høyst ca. 150 tegnekall i ei havn. Høyst to teksturoppslag i materialet på land og bygninger.
- Penselfilteret over hele bildet er bare for «Middels» og «Høy». Stilen skal stå på egne bein uten det.
