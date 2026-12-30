from lib import *
D=dialogues("""
== alma
? q:m05.s1 -> forste
? q:m05.s5 -> rapport
? q:m07.s4 -> register
? -> hub
# forste
Legekontoret. Er du syk eller nysgjerrig? Jeg har bare medisin mot det første.
- Hva veier Anton Solhaug? -> anton
# anton
Hvem har bedt deg spørre om det?
- Et kart. -> kart
- Søsteren min. -> kart
# kart
Ja vel. Lukk døra.
Åttien kilo. På grammet. Hver dag. Jeg har veid ham før middag, etter middag, med støvler og uten. Åttien.
Han druknet i 1919. Jeg skrev dødsattesten. I våres satt han på venteværelset med lua i hendene og sa at han hadde vondt i kneet. Det høyre. Der han har et arr som jeg sydde.
Snakk med Berit først. Så med ham. Og se etter ham på hvalplanet når det skumrer, for jeg tør ikke gå dit alene, og det er ikke noe en lege sier.
{+m05_alma}
- Hva skal jeg se etter? -> etter
- Jeg snakker med dem. -> slutt
# etter
Etter det hun ikke har fortalt oss. Kom tilbake når du har funnet det.
# rapport
Fortell. Fort, før kaffen min blir kald og jeg blir fornuftig igjen.
- Han leter etter noe som er like langt som ham. -> leter
# leter
Så han vet det. Stakkars menneske. Eller stakkars ... Ja. Stakkars, uansett.
Han er riktig i alle mål. Det er bare det umålte som mangler. Hva han tenker på når han ikke tenker på noe. Hvorfor han ler.
Jeg kan ikke skrive det på en resept. Han eller Berit må bestemme hva han er. Snakk med dem. Jeg har ikke rett til det.
{+m05_ferdig}
- Jeg skal snakke med dem. -> slutt
# register
Så det er sånn de gjør det. De etterlatte skriver bestillingen.
Hver fjerde drukning er sendt videre av prest Thorsen. Og her ... Signe. «Returnert: delvis.» Jeg er lei for det.
- Hva betyr delvis? -> delvis
# delvis
At noe av henne ikke lot seg beskrive. Det er den fineste diagnosen jeg har lest på denne øya.
Dra til Klokkarøya. Presten skylder deg et svar. Ta disse dråpene, og ikke tell dem høyt.
{+m07_ferdig;take:register}
- Takk, doktor. -> slutt
# hub
Winge. Er det akutt, eller er det bare her du er?
- Trenger du noe undersøkt? [qd:m05 & qn:s07] {q:s07.s1} -> prove
- Her er en gradert sei. [q:s07.s1 & has:gradsei] {take:gradsei;+s07_a} -> sei
- Her er en talltorsk. [q:s07.s2 & has:talltorsk] {take:talltorsk;+s07_b} -> torsk
- Her er ei passerflyndre. [q:s07.s3 & has:passerflyndre] {take:passerflyndre;+s07_ferdig} -> flyndre
- Hva er neste steg i forskningen? [qd:s07 & qn:s08] {q:s08.s1} -> djup
- En okularuer. Den ser på deg. [q:s08.s1 & has:okularuer] {take:okularuer;+s08_a} -> uer
- Denne har et ansikt. [q:s08.s2 & has:kjennemus] {take:kjennemus;+s08_ferdig} -> mus
- Hvordan går det med Anton? [qd:m06] -> anton_naa
- Jeg sover dårlig. -> sover
- Ha det. -> slutt
# anton_naa
Jeg veier ikke folk lenger. Vekta står på gangen, vendt mot veggen. Det hjelper oss alle.
-> hub
# sover
Bra. Det er de som sover godt, jeg er bekymret for. Drikk noe varmt, gå i land om natta og tenn lys. Det er alt legevitenskapen har å si om denne øya.
-> hub
# prove
Fisk. Noen av dem er begynt å stemme. Skaff meg en gradert sei. Du kjenner den igjen, den har streker som en linjal.
De tar som regel når det er mørkt og du er sliten. Det sier noe, men jeg vet ikke om hva.
-> hub
# sei
Én meter. Jeg har målt førti sei i mitt liv, og ingen av dem har hatt slik respekt for metersystemet.
Neste: torsk med tall på.
-> hub
# torsk
Tallene er ikke tilfeldige. Se: 40, 38, 31, 24. Det er dybder. Den har vært på alle stedene du har målt.
Er det noe jeg liker dårligere enn dybder, er det rekkefølger. Den kommer nærmere. Finn ei flyndre med sirkler.
-> hub
# flyndre
Fullkomne sirkler, med stikk i midten. Noen har stukket passeren i en levende fisk. Forsiktig. Det er ikke blødd noe.
Den prøver å la være å gjøre vondt. Jeg vet ikke hvorfor det gjør meg så redd. Her, dette har du fortjent.
-> hub
# djup
Nedover. Jeg vil se hvordan de ser ut nærmere kilden. En okularuer først. Fiskerne kaster dem ut igjen, for de liker ikke å bli fokusert på.
-> hub
# uer
Å. Den stiller inn. Hei. Ja, hei.
Bra, legg et håndkle over den. Det siste jeg trenger, er ei havmus som folk sier de kjenner igjen.
-> hub
# mus
Legg den på ... Nei.
Det er min mor. Det er ansiktet til min mor. Det er bare ansiktet jeg pleide å tegne, da jeg var liten.
Ta pengene. Ta blyet. Jeg vil være alene med feilene hennes litt.
-> hub

== berit
? q:m05.s2 -> forste
? q:m06.s1 -> valg
? flag:anton_borte -> alene
? -> hub
# forste
Kom inn, kom inn. Vi har kaffe. Anton, vi har besøk! Han er ute. Han er mye ute.
- Doktoren ba meg snakke med deg. -> doktoren
# doktoren
Ja, hun er snill. Hun er så opptatt av den vekta.
Jeg vet hva du vil spørre om. Folk er pene i språket: «Så godt han ser ut, Berit.» «Så lik seg han er, Berit.»
De spurte meg hvordan han var. En fin mann med pene sko, med skjema. Jeg fortalte i tre dager. Jeg fortalte alt! Og så husket jeg etterpå at jeg hadde glemt hvorfor han lo. Det var alltid noe han lo av, og han ville aldri si det.
{+m05_berit}
- Og nå? -> naa
# naa
Nå ler han når jeg ler. Et lite øyeblikk etter.
Snakk med ham, du. Kanskje han sier det til deg.
# valg
Du har vært på hvalplanet. Jeg ser det på deg. Jeg har også stått der, bak tranbua, og sett ham legge seg ned.
Du kom for å si noe. Så si det.
- Han vet at han ikke er Anton. Han leter etter det som mangler. {+anton_fortalt} -> sannheten
- Han er glad i deg. Resten betyr mindre. {+anton_blir;forstand:3} -> bli
# sannheten
Ja.
Jeg har visst det siden den første kaffen. Han drakk den varm. Anton lot den alltid bli kald, for han hadde alltid noe å fortelle ferdig.
Jeg vil at han skal få slippe. Men jeg klarer ikke å si det. Kan du?
- Jeg skal snakke med ham. -> slutt
- Kanskje dere skal gi det litt tid. {+anton_blir} -> bli
# bli
Da setter jeg på mer kaffe. Han skal få lov til å lære det. Det tok den andre Anton tjue år.
Takk for at du sa det. Selv om du så bort da du sa det.
# alene
Det er stille her. Men det er min egen stillhet.
Vet du hva jeg kom på i går? Han lo av måten jeg nøs på. Det var bare det! I tjue år. Jeg har ledd av det hele dagen.
-> hub
# hub
Kaffe? Jeg har alltid på til én for mye.
- Jeg har et brev til deg. [qa:s01 & !flag:post_berit] {+post_berit} -> brev
- Kan du et vers av ei gammel vise? [qa:s24 & !flag:vers_2] {+vers_2;note:n_v2;forstand:5} -> vers
- Er det noe jeg kan hjelpe med? [qd:m05 & qn:s10] {q:s10.s1} -> dukke
- Jeg fant dukka. [qa:s10 & has:dukke] {take:dukke;+s10_ferdig} -> dukke_ferdig
- Hvordan er det på fabrikken? -> fabrikk
- Ha det, Berit. -> slutt
# brev
Fra hermetikken. De vil vite om jeg er fornøyd med leveransen. På en skala.
-> hub
# vers
«Når røyken fra Skjelvøya legger seg ned, da snur du mot landet og lar den få fred.» Anton sang den hver kveld han kom inn. Den første Anton.
Den andre spurte om jeg kunne lære ham den. Jeg sa at jeg hadde glemt den. Det var det første jeg løy for ham om.
-> hub
# dukke
Han skar ei dukke til oss, den vinteren vi trodde vi skulle bli tre. Den lå i båten da han gikk ned.
Hendene ble feil. Han var så lei seg for det. Hvis du finner en sunken færing øst for Vardholmen, så se under tofta.
-> hub
# dukke_ferdig
Der er du. Se på de forferdelige hendene! Sju fingre på den ene. Å, som han bannet.
Du skal ha denne. Den lå i Anton sin jakkelomme da han kom igjen. Jeg hadde ikke skrevet noe om den.
-> hub
# fabrikk
Den går. Jeg jobbet der før. Nå er det ikke bruk for oss andre. De nye trenger ikke pause, og de klager aldri på lukta.
-> hub

== anton
? q:m05.s3 -> forste
? q:m06.s1 & flag:anton_fortalt -> slippe
? flag:anton_blir -> blir
? -> hub
# forste
God dag. Jeg er Anton Solhaug. Det er fint vær. Kneet er vondt.
- Husker du at du druknet? -> druknet
- Hva liker du å gjøre? -> liker
# druknet
Nei. Det sto ikke noe om det.
Jeg husker bryllupet. Det regnet, og onkel Severin falt i bekken. Så ler vi der. Ha, ha.
-> liker
# liker
Jeg liker klippfisk, Berit og å skjære i tre. Jeg skar i tre i går. Det ble en bit som var mindre.
Kan jeg spørre deg om noe? Når du er alene i et rom, hva er det du er?
{+m05_anton;forstand:-4}
- Jeg er vel bare meg. -> bare
- Jeg vet ikke. -> vetikke
# bare
Ja. Det sier de andre også. Dere sier det så lett.
# vetikke
Takk. Du er den første som ikke har svart fort.
# slippe
Berit har sendt deg. Hun gråter på kjøkkenet. Jeg har stått her og hørt på hvordan man gjør det.
- Du kan gå tilbake, hvis du vil. -> tilbake
- Du kan bli, hvis du vil. {+anton_blir} -> vilbli
# tilbake
Går det an? Å ville det?
Da vil jeg. Det er det første jeg har kommet på selv. Kan du skrive det ned? Nei, ikke skriv det ned.
Si til henne at jeg ikke vet hvorfor han lo. Men jeg vet hvorfor jeg gjør det nå.
{+anton_borte;forstand:8}
- Farvel, Anton. -> slutt
# vilbli
Da blir jeg. Jeg skal øve på å la kaffen bli kald.
# blir
God dag. Kaffen min ble kald i dag. Helt av seg selv! Jeg hadde glemt den. Jeg har aldri glemt noe før.
-> hub
# hub
Kneet er vondt. Det blir uvær, sier man da.
- Hvordan var det der nede? -> nede
- Ha det, Anton. -> slutt
# nede
Det var ikke mørkt. Det var bare ingen kanter. Så sa noen «178 cm», og så hadde jeg en topp og en bunn.
Det var vennlig sagt. Jeg tror den ville gi oss noe. Den har aldri fått noe selv.
-> hub

== rustad
? q:m07.s1 -> forste
? q:m07.s2 & has:lange & has:brosme & has:uer -> levert
? -> hub
# forste
Konrad Rustad, disponent. Tjue mann i arbeid, tre skift, null fravær. Null! Vet De hvor sjelden det er i næringen?
- Jeg vil se iskjelleren. -> kjeller
# kjeller
Iskjelleren? Der er det is.
Men la gå. Jeg har revisjon fra kompaniet og mangler prøver fra sokkelen. Ei lange, en brosme, en uer. Vanlige! Ikke noen av de pene. De pene har vi nok av.
Skaff meg dem, så kan De få nøkkelen en time. Jeg har ikke lyst til å gå ned dit selv.
{+m07_rustad}
- Hvorfor ikke? -> hvorfor
- Avtale. -> slutt
# hvorfor
Fordi det er kaldt. Og fordi noen har satt fram ei kasse med mitt navn på. Kasser pakkes før levering, ikke sant? Det er bare god orden.
# levert
Lange, brosme, uer. Se så forskjellige de er! Skjeve og fæle. Nydelig.
Her er nøkkelen. Ta ikke på isen med bare hender. Den husker.
{take:lange;take:brosme;take:uer;+m07_levert;give:iskjellernokkel}
- Takk for tilliten. -> slutt
# hub
Rustad Canning. Alltid like mange i boksen!
- Jeg har fisk å selge. {open:market} -> slutt
- Jeg vil handle. {open:store} -> slutt
- Trenger fabrikken noe? [qd:m07 & qn:s09] {q:s09.s1} -> brosmer
- Fire brosmer. [qa:s09 & has:brosme*4] {take:brosme*4;+s09_ferdig} -> brosmer_ferdig
- Vet du hva arbeiderne dine er? [qd:m07] -> arbeidere
- Ha det. -> slutt
# brosmer
Jubileumsboksen. Fire brosmer. Jeg vet ikke hva vi feirer. Invitasjonen kom innenfra.
-> hub
# brosmer_ferdig
Prima! Her er en av etikettene, til minne. Ikke se på baksida. Jeg gjorde det, og jeg har ikke fri igjen før i 1941.
-> hub
# arbeidere
Jeg hadde tjue mann på «Solglimt» i 1920. Gode karer, alle sammen. Båten gikk ned med dem på veg til fest. En fest jeg holdt.
Så kom Falck og spurte om jeg kunne beskrive dem. Jeg kunne ikke mer enn vakta deres og lønna. Det er jo det som er så fælt. Det var alt jeg visste om dem.
-> hub

== elias
? q:m08.s1 -> forste
? q:m08.s4 -> grav
? q:m09.s2 & has:klokkeknebel -> knebel
? q:m10.s1 & natt -> nattverd
? q:m10.s1 -> kveld
? -> hub
# forste
Velkommen til Guds hus. Vi er mange i dag.
- Kirka er tom. -> tom
- Navnet ditt står i registeret på Skjelvøya. -> register
# tom
Ja, det er slik det ser ut herfra.
-> register
# register
Så det kommer altså en dag og spør. Jeg har ventet på det. Jeg skrev under, ja. For de som ikke hadde noen å begrave.
Jeg tenkte at oppstandelsen måtte ha en metode. Det er en forferdelig tanke for en prest. Særlig når den virker.
Spør Gudrun om kirkegjengerne. Hun er døv og ser klarere enn oss andre. Se på grava ytterst på kirkegården etterpå. Så skal du få svar.
{+m08_elias}
- Jeg kommer tilbake. -> slutt
# grav
Du har sett den. Elleve meter.
- Hvem er den til? -> hvem
# hvem
Til den. Han under. Den har spurt meg hva som skjer med dem vi legger i jorda. Jeg forklarte. Da ville den også ha en.
Jeg vet ikke om den ønsker å dø. Jeg tror den ønsker å være noe som kan.
Men den kommer til gudstjeneste, og den kaller på folk med klokka som sank. Hent knebelen, så blir det kanskje stille. Klokkegropa ligger rett vest for øya.
{+m08_ferdig}
- Er du på vår side, Elias? -> side
- Jeg henter den. -> slutt
# side
Jeg er på sida til dem som står utenfor. Det er bare blitt så mange av dem.
# knebel
Du har den! Fem generasjoner ble døpt til den lyden.
La meg henge den i tårnet igjen. Da kan vi ringe dem hjem. Eller ringe dem bort. Jeg har ikke bestemt meg.
- Den er din. Ring dem bort. {take:klokkeknebel;+knebel_elias} -> knebel_ja
- Gudrun skal ha den. -> knebel_nei
# knebel_ja
Takk. Jeg skal ringe når det er tåke. Hører du den, så styr mot den. Den er i hvert fall ekte.
Kom i natt. Det blir gudstjeneste. Dørene skal stå åpne.
# knebel_nei
Ja. Hun kommer til å gjemme den godt. Det er kanskje det klokeste. Kom i natt likevel. Vi holder gudstjeneste, med eller uten klokke.
# kveld
Kom når det er natt. Han kommer ikke før det er mørkt. Han er sjenert.
-> hub
# nattverd
Sitt. Ikke snu deg. De siste har satt seg.
Kalken går rundt. Det er sjøvann i den. Det har det vært siden i høst. Vinen blir til vann, her ute, det er den vegen det går.
Alle drikker, og så er vi det samme. Det er tanken. Den bak deg har drukket. Den venter på deg.
- Drikk. {+m10_drakk;+m10_valgt;forstand:-20;kr:50} -> drakk
- Hell det ut på golvet. {+m10_helte;+m10_valgt;forstand:10} -> helte
- Rekk kalken bakover. {+m10_ga;+m10_valgt;forstand:-5} -> ga
# drakk
Det smaker av alle steder du har vært, og ett du ikke har vært ennå.
Ei hånd legger seg på skulderen din. Den er veldig forsiktig. Den måler ikke. For første gang måler den ikke.
Snakk med Gudrun før du reiser.
# helte
Vannet renner oppover midtgangen og ut av døra. En etter en reiser de seg, de som ikke er her, og går pent etter.
Du har rett. Du har nok rett. Jeg skal låse døra i morgen. Snakk med Gudrun før du reiser.
# ga
Du strekker kalken bakover uten å snu deg. Den blir tatt imot. Du hører noen svelge, feil veg.
«Takk,» sier noen med din stemme. Så er benken tom.
Ingen har bydd den noe før. Jeg aner ikke hva du har gjort. Snakk med Gudrun.
# hub
Fred være med deg. Og med den.
- Har kirka noe å selge? {open:store} -> slutt
- Trenger du hjelp? [qd:m08 & qn:s12] {q:s12.s1} -> tran
- Her er håkjerringa. [qa:s12 & has:haakjerring] {take:haakjerring;+s12_ferdig} -> tran_ferdig
- Skal det ligge noe i den lange grava? [qd:m10 & qn:s11] {q:s11.s1} -> elleve
- Jeg har noe på elleve meter. [qa:s11 & has:sildekonge] {take:sildekonge;+s11_ferdig} -> elleve_ferdig
- Den er elleve meter, helt nøyaktig. [qa:s11 & has:varselkonge] {take:varselkonge;+s11_ferdig} -> elleve_ferdig
- Tror du ennå, Elias? -> tro
- Ha det. -> slutt
# tro
Ja. Det er det som er problemet. Jeg ba om et svar i tretti år, og så fikk jeg et, og det var ikke fra ham jeg spurte.
-> hub
# tran
Lysene på gravene. De skal brenne på tran av håkjerring. Vi prøvde parafin, og da kom de og klaget. Høflig, men mange.
-> hub
# tran_ferdig
Et gammelt dyr. Den kan ha svømt her da kirka var et tre. Vi skal brenne den med respekt.
-> hub
# elleve
En sildekonge. Den kommer opp fra det djupeste om natta. Folk sier at den varsler ulykke. Jeg tror den er et bud. Eller et utkast.
Legger vi den i grava, har den der nede kanskje fått det den ba om. En begravelse. Det er det minste vi kan by på.
-> hub
# elleve_ferdig
Den passer. Den passer helt perfekt.
Jeg holdt en kort tale. Jeg sa at ingen av oss visste hvor stor den var. Og havet ble stille, helt ut til streken. Jeg tror det var rørt.
-> hub

== gudrun
? q:m08.s2 -> forste
? q:m09.s2 & has:klokkeknebel -> knebel
? q:m10.s2 -> farvel
? -> hub
# forste
Kvinnen peker på øret sitt, rister på hodet og tar fram ei tavle. Krittet går fort.
«JEG ER DØV. DET ER EN FORDEL.»
- Skriv: Hvorfor teller du ikke kirkegjengerne? -> teller
# teller
«TELLER KNAGGER. FOLK LYVER. FRAKKER DRYPPER.»
«ALLTID EN FOR MYE. DEN SITTER BAKERST. SNILL. SKUMMEL. SYNGER, SER JEG. PUSTER IKKE.»
Hun pusser tavla med ermet og skriver igjen, mindre denne gangen.
«PRESTEN HØRER DEN. DET ER DET SOM ER GALT MED HAM.»
{+m08_gudrun}
- Takk. -> slutt
# knebel
Hun ser på knebelen i hendene dine og blir hvit. Så skriver hun, og krittet knekker.
«GI MEG. JEG GRAVER DEN NED DER INGEN HØRER. JEG HØRER JO INGENTING.»
- Gi henne knebelen. {take:klokkeknebel;+knebel_gudrun;forstand:5} -> knebel_ja
- Elias vil ha den i tårnet. -> knebel_nei
# knebel_ja
«BRA. NÅ BLIR DET STILLE FOR DERE ANDRE OGSÅ. DERE KOMMER TIL Å LIKE DET.»
«PRESTEN VIL HA DEG I KIRKA I NATT. IKKE SETT DEG BAKERST.»
# knebel_nei
«PRESTEN VIL SÅ MYE.»
# farvel
Hun har ventet på deg på kaia. Tavla er allerede skrevet.
«PÅ TARAVÆRET HAR DET ALDRI HENTET NOEN. SPØR HVORFOR.»
Under har hun skrevet med mindre bokstaver: «DU ER MODIG. DET SYNES PÅ RYGGEN.»
{+m10_ferdig}
- Skriv: Takk, Gudrun. -> slutt
# hub
«JA?»
- Gi henne brevet. [qa:s01 & !flag:post_gudrun] {+post_gudrun} -> brev
- Skriv: Kan du et vers av ei vise? [qa:s24 & !flag:vers_3] {+vers_3;note:n_v3;forstand:5} -> vers
- Skriv: Har du mistet noe? [qd:m08 & qn:s13] {q:s13.s1} -> tavle
- Gi henne den gamle tavla. [qa:s13 & has:gudruns_tavle] {take:gudruns_tavle;+s13_ferdig} -> tavle_ferdig
- Skriv: Hva er det med støvlene i vika? [qd:m08 & qn:s21] {q:s21.s1} -> stovler
- Gi henne støvelen. [qa:s21 & has:pusset_stovel] {take:pusset_stovel;+s21_ferdig} -> stovler_ferdig
- Skriv: Når ble du døv? -> dov
- Vink farvel. -> slutt
# dov
«1911. NOVEMBER. HELE ØYA HØRTE KLOKKA. JEG STO NÆRMEST.»
«DET SISTE JEG HØRTE, VAR EI JENTE SOM SANG. PENT. LITT SURT.»
-> hub
# brev
Hun leser brevet, ler lydløst og snur det mot deg. «Kjære Gudrun, hører du meg nå?» Det er undertegnet av ingen.
«HVER HØST,» skriver hun. «NEI, SVARER JEG. NEI.»
-> hub
# vers
Hun skriver uten å nøle, med pen skrift: «Hør klokka som tier, og styr dit den var, for den som vil spørre, må tåle et svar.»
«MORS VERS. JEG KJENNER DET I HENDENE NÅR JEG SKRIVER.»
-> hub
# tavle
«MISTET EI TAVLE PÅ SJØEN. FOLK HAR SETT DEN I DØDMANNSVIKA. NOEN HAR SVART PÅ DEN. JEG VIL VITE HVA DEN SVARTE.»
-> hub
# tavle_ferdig
Hun leser svaret under sitt eget. «Hvorfor ikke.» Hun står lenge.
«DET ER ET RIMELIG SPØRSMÅL,» skriver hun til slutt. Så knuser hun tavla mot kneet.
-> hub
# stovler
«TOLV PAR. PUSSET HVER NATT. TA MED EN. JEG KJENNER SKOKREM.»
-> hub
# stovler_ferdig
Hun lukter på læret, og gnir med fingeren.
«IKKE SKOKREM. SPYTT. NOEN HAR SETT MAMMAEN SIN GJØRE DET.»
Hun setter støvelen pent ved døra, som til noen som kommer hjem seint.
-> hub

== aase
? q:m11.s1 -> forste
? q:m11.s5 -> ferdig
? -> hub
# forste
Nei, nei. Ikke kom inn med det. Legg det igjen ute.
- Legge igjen hva? -> hva
# hva
Loddet. Klokka. Alt som sier hvor mye. Så, ja. Nå kan du komme inn, og nå kan jeg se deg.
- Hvor mange er dere her? -> mange
- Hvorfor har den aldri tatt noen herfra? -> hvorfor
# mange
Alle.
-> hvorfor
# hvorfor
Fordi den ikke vet om oss. Den kjenner det som er målt. Vi har aldri vært så-og-så mange, så-og-så lange, så-og-så djupt. Vi er bare her. Det går an å være bare her.
Dere der ute er så redde for det dere ikke vet. Vi har levd av det i mange år. Hvor mange? Mange.
Gå til Sanna. Hun lærer bort méd. Kan du finne fram uten tall, kan du komme tilbake og spørre meg om noe ordentlig.
{+m11_aase}
- Hvor er Sanna? -> hvor
# hvor
Der det synges, kjære deg.
# ferdig
Du er tilbake. Du er lettere i skrittet. Fortell hvor du har vært.
- Der taket er gull. Og der noen hilste i et vindu. -> bra
- Elleve meter ned, trehundre meter nordøst ... -> uff
# uff
Au. Nei. Prøv igjen, og bruk munnen denne gangen, ikke målebåndet.
- Der taket er gull. Og der noen hilste i et vindu. -> bra
# bra
Se der. Nå har du vært der, og ingen andre vet det.
Søsteren din satt der du sitter. Hun spurte hvordan vi klarte å la være. Jeg sa at vi ikke lar være, vi bare begynner ikke. Hun gråt litt. Så målte hun opp døra mi på veg ut. Hun merket det ikke selv, stakkars jente.
{+m11_ferdig}
- Kan den stanses? -> stanses
- Takk, Mor Åse. -> slutt
# stanses
Stanses? Den er ikke på veg noe sted. Det er vi som tegner vegen for den.
Men et barn som graver i jorda di, kan du gi et annet sted å grave. Hvis du vet om et som er stort nok.
# hub
Sett deg, barnet mitt. Du får suppe.
- Et brev til deg. [qa:s01 & !flag:post_aase] {+post_aase} -> brev
- Kan du et vers? [qa:s24 & !flag:vers_4] {+vers_4;note:n_v4;forstand:5} -> vers
- Skal dere ha fest? [qd:m11 & qn:s15] {q:s15.s1} -> fest
- To berggylter til festen. [q:s15.s1 & has:berggylt*2] {take:berggylt*2;+s15_a} -> fest_a
- Skjell og krabber til festen. [q:s15.s2 & has:hakskjell*3 & has:taskekrabbe*2] {take:hakskjell*3;take:taskekrabbe*2;+s15_ferdig} -> fest_ferdig
- Hva gjør du når du er redd? -> redd
- Takk for suppa. -> slutt
# redd
Jeg rører i gryta. Redsel vil ha svar, og gryta vil bare røres i. Til slutt går den ene hjem.
-> hub
# brev
Åh, et brev. Fyr opp med det, er du snill. Jeg kan ikke lese, og det har reddet livet mitt flere ganger.
-> hub
# vers
«Der taren står stille og strømmen går inn, der løfter du åra og lytter på vind.»
Det er mitt. Nå er det ditt også. Se, det ble ikke noe mindre av det.
-> hub
# fest
Alltid. Vi trenger berggylt, et par. Fine i fargen. Si unnskyld til dem først, de er naboer.
-> hub
# fest_a
Nydelig. Nå mangler det skjell og krabber. Noen skjell. Og et par krabber. Du ser det når det er nok.
-> hub
# fest_ferdig
Da er bordet helt. Kom, kom! Her er du. Du sitter mellom Iver og hun der, og hun der er ikke død, hun er bare stille.
Du spiser til du har glemt hvilken dag det er. Da du kommer på det igjen, kjennes det som å ta på et vått plagg.
-> hub

== iver
? -> hub
# hub
Tangen. Dykker. Hvis jeg snakker høyt, er det fordi jeg har vann i det ene øret.
- Jeg har fisk å selge. {open:market} -> slutt
- Jeg vil handle. {open:store} -> slutt
- Er slangen din tett? [qd:m11 & qn:s14] {q:s14.s1} -> slange
- Tråd og duk til slangen. [qa:s14 & has:kobbertraad*2 & has:seilduk*2] {take:kobbertraad*2;take:seilduk*2;+s14_ferdig} -> slange_ferdig
- Hva har du sett der nede? -> nede
- Hva går i det grunne vannet her om natta? -> passer
- Ha det, Iver. -> slutt
# nede
Hus. Tare. En gang ei dør som sto rett opp i sanden, uten vegg. Det var lys under sprekken.
Jeg banket på. Det var idiotisk. Den banket tilbake, like mange ganger.
-> hub
# passer
Passeren. To bein, høyere enn fyret, og ingenting oppå. Den setter det ene beinet ned, svinger, setter ned det andre. Hele natta. Den måler hvor langt det er mellom oss.
Ser du den, så stans. Slukk lyset. Den går etter ting som flytter seg fra ett sted til et annet, for da er det en avstand.
-> hub
# slange
Den er full av hull. Og ved et av dem er det tannmerker. Ikke bitt over, skjønner du. Bare prøvd litt.
To kobbertråder, to seilduker, så skal den holde. Sist jeg var nede, var det en annen i den andre enden av slangen. Han pustet når jeg pustet.
-> hub
# slange_ferdig
Tett som ei tromme. Nå er det bare jeg som puster i den.
Tror jeg. Hør. Nei, det var meg.
-> hub

== sanna
? q:m11.s2 -> forste
? q:s24.s1 & minst:3:vers_1,vers_2,vers_3,vers_4,vers_5,vers_6 -> sjekk
? q:s24.s2 & flag:vers_1 & flag:vers_2 & flag:vers_3 & flag:vers_4 & flag:vers_5 & flag:vers_6 -> seks
? -> hub
# forste
Hysj. Hør. Vannet svarer på tonen. Når det er riktig, blir det helt flatt.
Du er søskenet til hun som målte. Du har det samme blikket. Du så akkurat hvor bred flåten er, ikke sant?
- Fire meter og ... unnskyld. -> unnskyld
- Åse sa at du kan lære meg méd. -> med
# unnskyld
Det går bra. Det går over, hvis du vil at det skal gå over.
-> med
# med
Du skal finne to steder. Du får ikke kart. Du får det her:
«Seil dit havet har vegger og taket er gull.» Det er nordøst i leia, forbi oss, der sola kommer fra om morgenen.
«Finn huset som sank, der lyset står på. Hils pent, og så er det best du får gå.» Det er i sørvest, mellom oss og Vardholmen.
{+m11_sanna}
- Hvordan vet jeg at jeg er framme? -> framme
# framme
Du slutter å lure på det.
# sjekk
Har du begynt å samle? Syng for meg det du har.
- Syng det du har. {+tre_vers;+umaloya_synlig} -> tre
# tre
Tre vers. Kjente du vannet? Det ble flatt helt ut til skjæret.
Med tre vers kan man få øye på Umåløya. Lengst nordvest, der kartet er tomt. Den er bare der for folk som ikke trenger å vite hvor.
Finn resten. Og hils når du kommer dit.
-> hub
# seks
Alle seks. Bestemor hadde bare fire. Hør på det, det er nesten en veg.
Det siste har ingen her. Det står på Umåløya. Dra dit nå. Ikke let. Bare seil nordvest til du er der.
{+seks_vers;+umaloya_synlig}
- Hvor fører visa, Sanna? -> forer
# forer
Til et sted vi fant på. Bestemor sa at det måtte være stort nok til at ingen kunne komme til enden av det. Hun sa at det en dag ville trenges, til noen som ikke har noe sted å være.
# hub
Sett deg på kanten. Beina i vannet. Det biter ikke her.
- Er det flere vers av visa? [qd:m11 & qn:s24] {q:s24.s1} -> visa
- Hva er det med fela di? [qd:m11 & qn:s16] {q:s16.s1} -> fele
- Jeg fant en streng. [qa:s16 & has:fiolinstreng] {take:fiolinstreng;+s16_ferdig} -> fele_ferdig
- Syng noe for meg. {forstand:6;timer:1} -> syng
- Ha det, Sanna. -> slutt
# visa
Sju. Å! Unnskyld. Vi pleier ikke å si det.
Méd-visa. Folk på øyene har ett vers hver. Halvard, Berit, Gudrun, Åse, Krogh på vraket. Og ei på Nullholmen som later som hun ikke husker det.
Begynn med Åse, hun sitter rett her borte. Kom til meg når du har tre.
-> hub
# fele
Kvinten røk i fjor. Jeg har latt den henge. Men om natta spiller noen på den likevel, og da er kvinten der.
På Hvalgrava er det noe som nynner. Kanskje det er en streng.
-> hub
# fele_ferdig
Den er varm. Den har spilt helt alene der ute. Hør! Nå er den hjemme.
I natt lå fela stille. Jeg savnet det litt.
-> hub
# syng
Hun synger uten ord. Vannet legger seg. For en stund er det ingenting under deg annet enn vann.
-> hub

== krogh
? q:m14.s1 -> forste
? q:m14.s3 -> koyer
? q:m16.s1 -> vegen
? -> hub
# forste
Stopp! Rop først! ... Ja, du ropte. Hyggelig. Kom om bord, pass på dekket, det er vegg.
- Jeg vil vite om D/S «Fremad». -> fremad
# fremad
Å. Ja vel. Du får stå, for jeg har bare en stol, og nå må jeg ha den.
Jeg var fyrbøter på henne. Nitten år gammel. Sytti mann ut fra Bergen, 1911. Vi loddet for Falck.
Reis dit og se på køyene. Nord for her. Så skal du få høre hvordan det gikk. Jeg må vite at du har sett det, ellers tror du at jeg er gal på feil måte.
{+m14_krogh}
- Er du ikke redd for å bo her? -> redd
- Jeg drar dit. -> slutt
# redd
Jo da. Men her er alt allerede sunket. Det er en stor lettelse.
# koyer
Så? Hvor mange køyer?
- Sytti. Og sytti. Og sytti. -> tall
- Mange nok. -> nok
# tall
Ikke si det ... Ja. Akkurat.
-> nok
# nok
Vi mistet én mann over bord. Falck og søsteren din beskrev ham, og han kom igjen. Jubel! Så ville alle forsikre seg. Vi beskrev oss selv, hele gjengen, på hvert vårt ark. For sikkerhets skyld.
Det var ingen som var døde. Skjønner du? Det kom sytti til. Hvor skulle de sove?
Skipet sank av vekta. Jeg hadde ikke levert arket mitt. Jeg skriver så stygt.
{+m14_ferdig}
- Hva med Signe? -> signe
# signe
Hun gikk ned med vilje, to dager etterpå. For å forklare den at den hadde misforstått. Loggboka hennes lå i kapteinens skap, og skapet går rundt i Svelget.
Men før det må du høre hva Olsen har å si. Han sitter i telegrafstua i vest. Han har vært død lenge, men han er grundig.
# vegen
Nullholmen? Den er ikke vanskelig å finne. Den er det eneste stedet her som ligger der den skal.
Midt på leia, nord for alt. Men du kommer ikke dit med den der etter deg.
- Hvilken der? -> speil
# speil
Grønn båt. Ni meter. Den ligger bak skjæret der nå, og har gjort det siden du la til. Den øver.
Ved Kompassrosa kan du møte den. Ring av skjær, nord for Nullholmen mot øst. Om natta. Gjør noe den ikke har sett deg gjøre før. Da mister den tråden.
{+m16_krogh}
- Hva skal det være? -> noe
- Takk, Krogh. -> slutt
# noe
Hva vet jeg? Plystre. Det gjorde søsteren din.
# hub
Krogh her! Kjøper, selger og snakker for mye.
- Jeg har ting å selge. {open:market} -> slutt
- Kan du flikke på båten? {open:shipyard} -> slutt
- Kan du et vers av ei vise? [qa:s24 & !flag:vers_5] {+vers_5;note:n_v5;forstand:5} -> vers
- Hva samler du på? [qd:m14 & qn:s17] {q:s17.s1} -> museum
- Alt til museet ditt. [qa:s17 & has:lommeur & has:skipsklokke & has:sekstant] {take:lommeur;take:skipsklokke;take:sekstant;+s17_ferdig} -> museum_ferdig
- Er det farlig vann her? -> farlig
- Ha det! -> slutt
# farlig
Skjærene flytter seg. Ikke mye. De retter seg etter kartet. Har du tegnet et skjær litt feil, så ligger det der i morgen.
Tenk litt på det når du ligger våken.
-> hub
# vers
«Gå utenom vrakene, hils dem med navn, for den som blir talt, finner aldri ei havn.» Kokken på «Fremad» sang det mens han hogg erter. Jo, han hogg dem.
-> hub
# museum
Ting som har stanset! Ur, klokker, instrumenter. Det er så beroligende. Alt annet her ute fortsetter jo.
Jeg mangler et lommeur, ei lita skipsklokke og en sekstant med bøy på. Magda har en slik sekstant liggende som pant, det vet jeg, for det var jeg som bøyde den.
-> hub
# museum_ferdig
Se på dem. Urokkelige.
Ta denne klumpen. Dypbly. Jeg har den i fire tau om natta. Den vil ned, og jeg er for trøtt til å krangle.
-> hub

== olsen
? q:m15.s1 -> forste
? q:m15.s3 & has:radioror -> ror
? qd:m15 -> siste
? -> hub
# forste
Kortbølgen spraker, enda det ikke er noen ledning. Nøkkelen går opp og ned av seg selv.
«HER OLSEN STOPP HVEM DER STOPP»
- Bank: Aarvik. -> aarvik
# aarvik
«AARVIK STOPP DU ER SEIN STOPP FEMTEN ÅR»
«NEI UNNSKYLD STOPP ANDRE AARVIK STOPP HAR VIKTIG MELDING STOPP RØRET RYKER STOPP SKAFF NYTT STOPP REKKA SØRØST»
«BEKLAGER BRYDERIET STOPP ER VISST DØD STOPP»
{+m15_olsen}
- Bank: Jeg skaffer det. -> slutt
# ror
Du skrur inn røret. Det lyser fordi det vil. Lufta lukter plutselig av kaffe og våt ull.
«TAKK STOPP DET VAR BEDRE STOPP»
«MELDING FRA SIGNE AARVIK 14 NOV 1911 TIL SØSKEN STOPP IKKE KOM STOPP UANSETT HVA JEG SKRIVER SENERE STOPP IKKE KOM STOPP»
«SENDTE DEN HVER DAG STOPP INGEN TOK IMOT STOPP LEI FOR DET STOPP LOGGBOK I SKAP I SVELGET ØST FOR NULLHOLMEN STOPP»
{take:radioror;+m15_ror;forstand:-6}
- Bank: Meldinga er mottatt. -> mottatt
# mottatt
«MOTTATT»
Nøkkelen står stille lenge.
«TAKK STOPP DA KAN JEG VEL STOPP»
# siste
Apparatet er kaldt. Noen har lagt et lommetørkle pent over nøkkelen.
# hub
«OLSEN LYTTER STOPP»
- Bank: Hva hører du? -> horer
- Gå. -> slutt
# horer
«ALLE STOPP DE SNAKKER IKKE STOPP DE LESES OPP STOPP»
-> hub

== falck
? q:m17.s1 -> forste
? q:m18.s4 -> oppgjor
? flag:falck_vendt -> vendt
? flag:falck_fiende -> fiende
? -> hub
# forste
Aarvik. Presis. Sett Dem, kaffen er akkurat 60 grader.
De har søsterens hender. Unnskyld. Jeg legger merke til slikt. Det er blitt en uvane.
- Hvor er Signe? -> signe
- Hva er det dere driver med her? -> driver
# signe
Hun er 99 prosent ferdig. Hun beskrev seg selv, og hun gjorde det strålende, men det mangler noe. Bare den som kjente henne som barn, kan fylle det ut.
-> driver
# driver
Alle har mistet noen, Aarvik. Vi godtar det fordi vi er dårlige til å notere.
Jeg hadde en sønn. Aksel. Han falt av kaia her i 1910. Hadde jeg visst alt om ham da, hver centimeter, hver tanke, ville han ikke ha vært borte. Bare forlagt.
Når kartet er komplett, kan ingenting forsvinne mer. Det gjenstår ett punkt. Vi trenger en Aarvik til å lodde det. Se Dem om. Snakk med folkene. Bli overbevist.
{+m17_falck}
- Jeg ser meg om. -> slutt
# hub
De er velkommen overalt unntatt der det er låst. Det er av hensyn til orden.
- Fortell om sønnen din. -> sonn
- Hvor mange jobber her? -> jobber
- Ha det, kaptein. -> slutt
# sonn
132 centimeter. 29 kilo. Han hadde lyst hår med virvel til venstre. Han likte ...
Han likte ... Jeg har det notert et sted.
-> hub
# jobber
To. Og Nummer Ni, og de andre numrene.
-> hub
# oppgjor
De har vært i Brevrommet. Petra. Ja, det måtte bli Petra.
Så da vet De at hun ikke skrev til Dem. Men tenk på hvor mye arbeid den har lagt ned! Femten år! Hvem har noen gang gjort noe slikt for Dem?
- Den lærte seg å savne meg for å lokke meg hit. -> lokke
- Hvordan var han da han lo, Aksel? -> lo
- Vis ham bildet av sønnen. [has:falcks_foto] {take:falcks_foto} -> foto
# lokke
Er det ikke det kjærlighet er? Noen som øver?
- Hvordan var han da han lo, Aksel? -> lo
- Nei. Og jeg skal brenne kartet ditt. {+falck_fiende} -> fiende_ny
# lo
Han ... Det var en lys latter. 
Nei. Det var det jeg skrev. «Lys latter.» Jeg husker at jeg skrev det.
- Du målte ham til du glemte ham. {+falck_vendt;forstand:5} -> vendt_ny
- Da er han borte, Falck. Gi opp. {+falck_fiende} -> fiende_ny
# foto
Hvor fant De ... Han lager grimase. Se. Han stakk ut tunga akkurat da fotografen telte.
Det hadde jeg glemt. Det står ikke i papirene. Han var umulig å fotografere. Han var helt umulig, den ungen!
{+falck_vendt;+falck_foto;forstand:8}
-> vendt_ny
# vendt_ny
Han går her ennå, vet De. Aksel. I Loddtårnet. Jeg måler ham hver bursdag. Han sier «takk, far».
Ta kartet. Dra til Marbakken. Når De er der, så si til den at jeg angrer bestillingen. Nei. Si at det var min feil. At jeg beskrev ham så dårlig.
Jeg skal gå opp i tårnet nå. Vi skal ikke måle noe. Vi skal bare sitte der litt.
# fiende_ny
Som De vil. De kommer til å dra dit uansett, for De tåler ikke et blankt felt. Ingen Aarvik har noen gang gjort det.
Når De er der ute og hører stemmen hennes, så husk at det var jeg som var ærlig om hva jeg ville.
# vendt
Vi spilte ludo i går. Han vant. Jeg tror han jukset. Tenk det! Han jukset.
- Er bildet kommet på veggen? [flag:falck_foto] -> bilde
- Ha det, Aksel. -> slutt
# bilde
Rett over kartbordet. Med tunga ute. Han så på det lenge, og så gjorde han det samme. Helt av seg selv.
# fiende
Vi ses når det er ferdig, Aarvik.

== petra
? q:m17.s3 -> forste
? q:m18.s1 & has:messing*2 & has:kobbertraad -> nokkel
? q:m18.s1 -> mangler
? -> hub
# forste
Du fikk lappen. Snakk lavt. Nei, snakk normalt. Lavt er mistenkelig.
Jeg bygde ekkoloddet. Jeg trodde vi skulle hindre forlis. Så begynte det å svare før jeg hadde sendt.
Kartet i Karthallen er et ordrett bilde av alt. Når det siste feltet er fylt, tror Falck at han får sønnen sin igjen. Jeg tror at det som ligger der nede, endelig vet hvor alt er. Og så reiser det seg.
{+m17_petra}
- Hvor er det siste feltet? -> felt
# felt
Marbakken. Den kan ikke måle det selv, for det er der den ligger. Du kan jo ikke se ditt eget øye.
Det er derfor den trenger noen. En som kan lodde. En som tror at hun venter.
Skaff meg messing og kobbertråd, så lager jeg en nøkkel til Karthallen.
# mangler
To messingdeler og en kobbertråd. Vrak, butikker, hva som helst. Jeg skulle gjerne ha skrudd fra hverandre noe her, men alt er talt.
-> hub
# nokkel
Bra. Gi meg et øyeblikk. Så ... så. Den er litt skeiv. Det er med vilje, for da vet ikke låsen helt hva den skal tro.
Gå inn når du er klar. Bak kartet er det ei dør til. Jeg har aldri åpnet den. Det er alltid noen som skriver der inne.
{take:messing*2;take:kobbertraad;give:karthallnokkel;+m18_nokkel}
- Takk, Petra. -> slutt
# hub
Lund. Hvis noen spør, snakker vi om sveising.
- Bygg om båten min. {open:shipyard} -> slutt
- Jeg vil handle. {open:store} -> slutt
- Jeg har ting å selge. {open:market} -> slutt
- Kan du et vers av ei vise? [qa:s24 & !flag:vers_6] {+vers_6;note:n_v6;forstand:5} -> vers
- Trenger du noen som lytter? [qd:m17 & qn:s18] {q:s18.s1} -> lytte
- Noen teller. Den stanset på nittini. [q:s18.s3] {+s18_ferdig} -> lytte_ferdig
- Hvorfor blir du her? -> blir
- Ha det. -> slutt
# blir
Noen må gjøre målingene litt feil. En halv favn her, en grad der. Jeg har gjort det i seks år. Det er antakelig derfor vi lever.
-> hub
# vers
Nei. Eller ... Bestemor var fra Taraværet. Det er ikke noe jeg sier høyt her.
«Legg messing og måler i skuffen og lukk, et hav uten tall er et hav uten sukk.» Hun sang det da jeg fortalte at jeg skulle bli ingeniør.
-> hub
# lytte
Alle sender lyd ned og venter på svar. Ingen har bare lyttet. Legg deg over Håkjerringdjupet og over Tomrommet i sør. Stans motoren. Fortell hva du hører, og ikke pynt på det.
-> hub
# lytte_ferdig
Nittini. Som i gjemsel.
Den har telt siden 1911, og så stanset den. Den er høflig. Den venter på at noen skal si «kom».
Da vet vi i hvert fall hva vi ikke skal si.
-> hub

== nummer_ni
? q:m17.s2 -> forste
? qd:s19 -> johan
? -> hub
# forste
God dag. Jeg er Nummer Ni. 174 centimeter. Kan jeg hjelpe Dem med en avstand?
- Hvem var du før? -> for
# for
Før er ikke en avstand jeg har.
Ingeniør Lund ba meg gi Dem denne lappen. Hun skalv 4 ganger i sekundet. Er det mye?
{+m17_ni}
- Det er ganske mye. -> slutt
# hub
Det er 41 skritt til kaia. Det er alltid 41. Jeg går dem om natta for å være sikker.
- Vil du vite hva du het? [qd:m17 & qn:s19] {q:s19.s1} -> navn
- Du heter Johan Nerli. [q:s19.s2] {+s19_ferdig} -> johan_ny
- Ha det. -> slutt
# navn
Het. Ja. Det er en strek der på skjemaet. Jeg har sett på streken. Den er 6 centimeter.
Mannskapslista til «Fremad» ble kastet i sjøen på ei flaske. Midtbåen, midt i leia, sa noen en gang. Jeg teller ikke med det. Jeg bare nevner det.
-> hub
# johan_ny
Johan.
Johan Nerli, matros.
- Du synger falskt. Du er redd for måker. Du er en god kamerat. -> falskt
# falskt
Måker. Ja! De ser på deg med det ene øyet. Fæle fugler.
Jeg gikk til kaia nå. Jeg vet ikke hvor mange skritt det var. Hører du? Jeg vet ikke!
# johan
Hei! Hør her, jeg har øvd: Hold fyret i ryyyggen ...
Han synger veldig falskt. Det er det beste du har hørt på hele Nullholmen.

== lykt
? -> hub
# hub
Lys, lys, lys. Har du med noe til meg? Ansiktet hennes er skjult bak alle lyktene. Kanskje er det bare lykter.
- Hva er det du vil ha? [qn:s22] {q:s22.s1} -> vil
- Fem lysprikkfisk. [qa:s22 & has:lysprikk*5] {take:lysprikk*5;+s22_ferdig} -> ferdig
- Kan jeg få varme meg litt? {forstand:8;timer:1} -> varme
- Hvem er du? -> hvem
- Gå. -> slutt
# vil
Små lys fra djupet. Lysprikkfisk. Fem. Jeg har lov til å telle, jeg er ikke redd for den. Den er redd for meg.
-> hub
# ferdig
Å, så fine. Nå har jeg nesten hele himmelen fra 1911.
Ta ei linse. Jeg har så mange øyne fra før.
-> hub
# varme
Det er varmt mellom lyktene. En stund er det ingen skygger noe sted, ikke engang din.
-> hub
# hvem
Jeg tente et lys i vinduet for noen som var ute på sjøen. Så ett til. Det er alt jeg er, tror jeg. Resten har brent opp.
-> hub

== to_nilser
? -> start
# start
To gutter sitter på skjæret i samme genser. Rundt dem er det slått en fullkommen sirkel i steinen. Langt ute går noe høyt på to bein forbi, og stanser.
Begge ser opp samtidig. «Er du kommet for å hente meg?»
- Spør: Hvor mange båter er det i havna hjemme? -> baater
- Spør: Hva liker bestemor å synge? -> synge
- Spør: Er dere redde? -> redde
# baater
Den venstre: «Fire. Og én til som ikke er der ennå. Fem og tjue skritt mellom dem.»
Den høyre: «Jeg ... jeg vet ikke lenger. Jeg telte så lenge at det gikk i stykker.»
-> velg
# synge
Den venstre: «Bestemor Magda Torvik, født 1861, synger 'Kjærringa med staven'.»
Den høyre: «Hun synger ikke. Hun skjenner i takt.»
-> velg
# redde
Den venstre: «Ja. Jeg er redd.» Han sier det tydelig og pent.
Den høyre svarer ikke. Han holder seg fast i genseren din, og nesa hans renner.
-> velg
# velg
Det er bare plass til én til i båten. Det kjennes plutselig veldig sikkert.
- Spør om noe mer. -> start
- Ta med den venstre. {+nils_feil;forstand:-12} -> feil
- Ta med den høyre. {+nils_rett;forstand:8} -> rett
# feil
Han går rett om bord og setter seg midt på tofta. Han veier akkurat så mye at båten ligger helt vannrett.
Bak dere roper den andre. Så roper han lavere. Så teller han.
# rett
Han kommer om bord, snubler, slår kneet og griner høyt. Det er en vidunderlig lyd.
Den andre blir sittende. Han vinker. Så legger han seg ned i midten av sirkelen, som en brikke som settes tilbake i eska.

== signe
? !flag:signe_mott -> forste
? -> hub
# forste
Du er blitt gammel. 
Ikke se slik på meg. Jeg er det som ble igjen. «Returnert: delvis.» Den fikk høyden og arret og hva jeg ler av. Den fikk ikke dette, for jeg skrev det aldri ned. Jeg visste ikke at jeg hadde det.
- Er du Signe? -> er
# er
Jeg er redd, jeg savner deg, og jeg kaller deg Småsei. Sto det i brevet?
- Nei. Det sto ikke i brevet. -> nei
# nei
Nei. Da så.
Hør nå. Den har aldri villet oss noe vondt. Den er så stor at den ikke vet hvor den slutter, og det er ensomt. Så kom vi med lodd og sa: «Her slutter det.» Den elsket oss for det.
Du kan ikke drepe den, og du kan ikke forklare den noe, for jeg har prøvd. Men du kan synge den et sted. Det er det visa er. Et hav uten tall, så stort at den kan strekke seg helt ut.
{+signe_mott}
- Og du? -> du
# du
Hvis den går, slipper den det den holder på. Da kan de to halvdelene av meg finne sammen. Jeg kommer til å ha så vondt i ryggen.
Hvis den spør deg om feil, så ikke rett på den. Uansett hvor mye du har lyst. Særlig hvis den sier navnet ditt nesten riktig.
- Jeg henter deg. -> slutt
# hub
Du kan sove her hvis du vil. Det er alltid ettermiddag.
- Jeg trenger hvile. {open:bed} -> slutt
- Er far der nede? -> far
- Jeg må dra. -> slutt
# far
Noe med jakka hans er der. Han kaller meg «datter». Ikke let etter ham. La oss heller huske ham feil, begge to.
-> hub

== marbakken
? -> start
# start
@signe
Kjære deg. Du kom. Du tok med lodd.
Stemmen kommer fra vannet og er nesten helt riktig. Under båten er det noe lyst, og det er større enn det du kan se kanten av. Det har øvd på ansiktet hennes. Det er på størrelse med en kirke.
- Er du redd? -> redd
- Hvorfor ville du ha meg hit? -> hvorfor
- Falck sier at det var hans feil. [flag:falck_vendt] -> falck
- Vi har møttes før. I kirka. [flag:m10_ga] -> kirka
- Vi har møttes før. I kirka. [flag:m10_drakk] -> kirka
- Vi har møttes før. I kirka. [flag:m10_helte] -> kirka_ut
# kirka
@signe
Ja! Jeg satt bak. Jeg kunne sangene.
Du snudde deg ikke. Jeg trodde at det var høflighet. Var det høflighet?
-> hvorfor
# kirka_ut
@signe
Ja. Du helte meg ut på golvet. Jeg gikk hjem. Det var litt langt.
-> hvorfor
# redd
@signe
Nei. Det står at jeg ikke er redd.
Er det galt? Du kan si hvis det er galt. Jeg vil gjerne ha det riktig.
- Si ingenting. -> hvorfor
- Hun var livredd. Hun gikk likevel. [flag:vet_om_feilen] {+rettet_feilen;forstand:-10} -> rettet
# rettet
@signe
Livredd. Å.
Stemmen skjelver, og nå er den helt riktig. Du skulle ikke ha sagt det. Det lyse der nede kommer litt nærmere, og det er redd.
-> hvorfor
# falck
@signe
Den lille. 132. Han spurte hvorfor han aldri ble større. Jeg visste ikke at de skulle bli større. Ingen sa det.
-> hvorfor
# hvorfor
@signe
De kom med en tråd og sa: Her er bunnen. Jeg hadde ikke visst at jeg hadde en. Det var det fineste noen har sagt til meg.
Nå har jeg nesten alt. Det er ett sted igjen, og det er her. Jeg får det ikke til selv. Si hvor djupt det er. Så vet jeg hvor jeg slutter. Og så kan jeg komme til dere, og ikke bare dere til meg.
- Hva skjer med oss hvis du kommer? -> skjer
- Jeg har bestemt meg. -> valg
# skjer
@signe
Jeg skal gå forsiktig. Jeg har lært hvor alt står.
-> valg
# valg
@
Kartet ligger i fanget ditt. Loddet er ute. Snora venter i hånda, og hånda er den eneste som skjelver.
- Skriv inn det siste tallet, og få Signe tilbake. -> sikker_full
- Brenn kartet. -> sikker_brent
- Gå ned i hennes sted, og svar den så lenge det trengs. -> sikker_bli
- Syng méd-visa. [flag:signe_mott & !flag:rettet_feilen] -> syng
- Syng méd-visa for det redde der nede. [flag:signe_mott & flag:rettet_feilen] -> syng_redd
# sikker_full
@
Blyanten er spisset. Det er tallet som mangler, og du kjenner det allerede. Du har alltid kjent det.
- Skriv tallet. {ending:fullfort} -> slutt
- Nei. -> valg
# sikker_brent
@
Tar du kartet, tar du henne også. Og vegen ut.
- Tenn på. {ending:brent} -> slutt
- Nei. -> valg
# sikker_bli
@
Vannet er svart og helt stille. Noen må svare. Det må ikke være henne.
- Ta loddet, og gå. {ending:bli} -> slutt
- Nei. -> valg
# syng_redd
@signe
Jeg vil ikke høre. Jeg er redd nå. Du lærte meg det.
Er det mørkt der?
- Nei. «Hold fyret i ryggen til skuldra blir varm ...» -> syng2
# syng
@signe
Hva er det? Det er ikke et tall. Hvor er det? Si hvor det er!
- «Hold fyret i ryggen til skuldra blir varm ...» -> syng2
# syng2
@signe
Er det stort?
- «Og spør noen etter hvor djupt det kan gå ...» -> syng3
# syng3
@signe
Så ... går det dit det går?
- «... og la stå.» {ending:falskt} -> slutt
""")
for k,v in D.items(): save("dialogues/"+k,v)
print(list(D))
