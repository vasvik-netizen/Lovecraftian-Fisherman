from lib import *
D=dialogues("""
== magda
? qa:m13 & flag:nils_feil -> nils_feil
? q:m13.s3 -> nils_rett
? q:m12.s2 -> savnet
? q:m01.s1 -> velkommen
? q:m01.s4 -> fangst
? qa:m13 -> venter
? natt -> kveld
? -> hub
# velkommen
Vi har stengt. Nei, vent. Snu deg mot lyset.
Herregud. Du har haka til Signe.
- Jeg leter etter henne. Hun skrev til meg. -> brevet
- Hvem er du? -> hvem
# hvem
Magda Torvik. Jeg eier butikken, kaffen og gjelda til de fleste. Og du er en Aarvik, for ingen andre står i døra og drypper på akkurat den måten.
- Signe skrev til meg. -> brevet
# brevet
Skrev til deg. Når da?
Femten år er lang tid i posten. Selv for Ellen.
- Brevet er tre uker gammelt. -> tre_uker
# tre_uker
Da skal du gjøre som jeg sier. Du legger det brevet innerst i lomma, og du leser det ikke høyt i nærheten av sjøen.
Båten hennes, Terna, kom inn i september. Alene. Den var nytjæret, og snørene var våte. Jørn har den på slippen. Han har ikke turt å ta betalt for plassen.
Vil du bli her, må du leve av noe. Jeg kjøper fisk. Jeg kjøper ikke historier.
{+m01_magda;give:signes_brev}
- Takk, Magda. -> slutt
# fangst
Få se. Ja. Det er fisk, ikke noe tull med den.
Tell den på disken, ikke om bord. Det er en regel, og jeg spøker ikke, for det er dårlig for forretningen.
Halvard på fyret har sett lys i båten din. Gå opp til ham før det blir kveld. Han kjente Signe bedre enn han vil si.
{+m01_levert}
- Hva slags regel er det? -> regel
- Jeg går til Halvard. -> slutt
# regel
På land kan du telle alt du vil. Jeg gjør ikke annet. Men ute på sjøen lar vi det være.
Mannen min telte sild. Han kom til fire hundre. Så hørte vi noen si «fire hundre og én».
-> hub
# savnet
Han var i senga klokka åtte. Jeg sjekket. Klokka ni var senga redd opp.
Nils har aldri redd opp ei seng i hele sitt liv.
Han telte båter fra Minnesteinen om kveldene. Jeg syntes det var bra for regninga hans. Jeg syntes det var bra.
{+m12_magda}
- Jeg finner ham. -> finn
# finn
Du er en Aarvik. Dere finner ting. Det er det å la dem ligge dere aldri har fått til.
Gå nå. Jeg skal ha kakao klar. Jeg skal ha den klar hver kveld.
# venter
Jeg har kakao på ovnen. Ikke stå her.
- Jeg trenger varer. {open:store} -> slutt
- Jeg går. -> slutt
# nils_rett
Nils! Å, din forferdelige, elendige, velsignede unge.
Kjenn på ham. Han har snørr. Han har ulike sokker. Han er helt håpløs.
{+nils_hjemme;take:nils_hefte}
- Han vet ikke hvor mange båter det er. -> glemt
# glemt
Bra. Han skal få bli noe annet. Han kan bli maler. De trenger ikke å kunne noen verdens ting.
Vent. Heftet hans. Det står noe bakpå om «Fremad». Det var skipet til Signe. Reidar Krogh bor i vrakene der ute. Han er gal, men han er vår.
# nils_feil
Nils. Der er du. Å, takk.
Du har så ren krage.
@nils
Hei, bestemor. Du er 164 centimeter.
@magda
Ja. Ja, det er jeg vel. Kom inn, gutten min. Kom inn, da.
{+nils_hjemme;take:nils_hefte;forstand:-15}
- Magda ... -> ikke_si
# ikke_si
Ikke si noe. Jeg er butikkdame. Jeg ser når jeg får feil vare.
Jeg tar den likevel. Hører du? Jeg tar den likevel.
Heftet hans har noe om «Fremad» bakpå. Reidar Krogh på Villskjera kjenner det skipet. Gå og gjør ferdig det du kom for.
# kveld
Det er sent. Hvis du skal handle, så handle. Og lukk døra ordentlig.
-> hub
# hub
Torvik Landhandel. Kontant eller med dårlig samvittighet.
- Jeg har fisk å selge. {open:market} -> slutt
- Jeg vil handle. {open:store} -> slutt
- Skylder Signe deg penger? [qd:m01 & qn:s02] {q:s02.s1} -> gjeld
- Jeg vil betale Signes gjeld. [qa:s02 & money:400] {kr:-400;+s02_ferdig} -> gjeld_betalt
- Trenger du hjelp med noe? [qd:m02 & qn:s03] {q:s03.s1} -> hummer
- Her er hummeren. [qa:s03 & has:hummer*2] {take:hummer*2;+s03_ferdig} -> hummer_ferdig
- Hvordan har Nils det? [flag:nils_hjemme] -> nils_naa
- Fortell om stedet. -> stedet
- Ha det. -> slutt
# stedet
Nattværet. Det heter ikke det på papiret. På papiret heter det ingenting, for det finnes ikke noe papir. Det har vi sørget for.
Skjelvøya i vest lukter penger. Klokkarøya lukter røkelse. Taraværet lukter tare, og der er folk enten kloke eller fulle. Nordover har du ikke noe å gjøre.
-> hub
# gjeld
Fire hundre kroner. Mest snor.
Ei jente som kjøper seks hundre favner snor på ei uke, og aldri spør om prisen. Jeg skulle ha nektet henne. I stedet ga jeg rabatt.
-> hub
# gjeld_betalt
Da er boka gjort opp. Her. Hun satte igjen denne som pant.
Og ta arket fra kontoen hennes. Les den siste linja når du er alene. Eller helst når du ikke er det.
-> hub
# hummer
Gamle Peder skal begraves på lørdag. Han har bedt om hummer til kaffen. Han kommer innom og minner meg på det.
Nei, han er død. Det er det jeg sier. To hummer, så gir han seg kanskje.
-> hub
# hummer_ferdig
Fine dyr. Peder blir fornøyd.
Han sto her i går og målte disken med hendene. Jeg sa: «Peder, dette er ikke din butikk.» Og så ble han så lei seg, stakkar.
-> hub
# nils_naa
Han spiser. Han sover. Mer ber jeg ikke om.
-> hub

== jorn
? q:m01.s2 -> terna
? gal:30 -> gal
? -> hub
# gal
Du ser ut som noe jeg ville ha brukt til opptenning. Sett deg. Drikk noe. Så snakker vi båt.
-> hub
# terna
Du er søskenet. Ja, jeg ser det. Du ser på båten som om den skylder deg noe.
Terna, ni meter, grønn ripe. Jeg bygde henne for Signe i 1909. Hun har ligget på bunnen i femten år, etter det alle vet. Nå er hun tørr som ei fyrstikkeske og har bedre sting i seilet enn jeg får til.
Jeg har gått over henne med hammer. Det er ikke en feil på henne. Jeg liker det ikke. Jeg gjorde to feil da jeg bygde henne.
{+terna_faatt}
- Kan jeg bruke henne? -> bruk
# bruk
Hun er din. Snøre ligger i kassa. Prøv rundt holmen her først, der bunnen er snill. Og kom inn før det mørkner.
Skal du ha henne bygd om, tar jeg penger og materialer. Kom gjerne med dårlig materiale. Jeg vil at det skal være noe å utsette på henne.
# hub
Slippen er åpen. Hva har du ødelagt?
- Jeg vil bygge om Terna. {open:shipyard} -> slutt
- Trenger du noe? [qd:m01 & qn:s04] {q:s04.s1} -> planker
- Tre eikeplanker, tørre. [qa:s04 & has:planke*3] {take:planke*3;+s04_ferdig} -> planker_ferdig
- Hva er den største fisken du har tatt? [qd:m04 & qn:s23] {q:s23.s1} -> storje
- Se her, Jørn. [qa:s23 & has:storje] {take:storje;+s23_ferdig} -> storje_ferdig
- Hvem var Signe, da du kjente henne? [qd:m01] -> signe
- Ha det. -> slutt
# signe
Hun plystret mens hun jobbet. Det gjør man ikke i båt. Hun sa at hvis havet ikke tålte plystring, fikk det si ifra.
Jeg tror det var der det begynte. Hun mente det, skjønner du. Hun ville virkelig at det skulle si ifra.
-> hub
# planker
Tre eikeplanker. Lange nok til en person, brede nok til ... Ja. Lange nok til en person.
Ingen har bestilt den. Jeg våknet i natt og hadde begynt.
-> hub
# planker_ferdig
Perfekt. Nei, ikke perfekt! Bra nok. Kvist her og her. Herlig.
Jeg gjør den litt for kort, så blir det ikke noe av.
-> hub
# storje
Den største? En størje. Tre hundre kilo! Nei, fire! Den slepte meg til Klokkarøya og tilbake.
Det var ei hyse. Jeg har løyet i tjue år, og nå har den begynt å dukke opp, for folk har jo beskrevet den så nøye. Kan du ikke være så snill å fange en ordentlig en? Så er det i hvert fall noen som eier den.
-> hub
# storje_ferdig
Å, se på den. Den er mindre enn min.
Neida. Takk. Den andre har sluttet å gå rundt huset mitt om natta. Jeg tror den er fornøyd med å ha rett.
-> hub

== ellen
? q:m12.s1 -> telegram
? -> hub
# telegram
Der er du. Sett deg. Nei, ikke sett deg.
Nils er borte. Magda har ikke sagt et ord siden i går, og det har aldri skjedd før.
Jeg gikk ut for å lete, og jeg så fyret blinke fem. Jeg er en voksen kvinne, og jeg snudde. Du må snakke med henne.
{+m12_ellen}
- Jeg går til Magda nå. -> slutt
# hub
Kvam, postfører. Alt kommer fram. Jeg lover ikke til hvem.
- Har du arbeid til meg? [qd:m04 & qn:s01] {q:s01.s1;give:postsekk} -> post
- Sekken er tom. [q:s01.s4] {take:postsekk;+s01_ferdig} -> post_ferdig
- Hvem leverte brevet fra Signe? -> brevet
- Hvem bor hvor her ute? -> folk
- Kan du ta meg med hjem? [qd:m04 & !flag:hjem_spurt] {+hjem_spurt} -> hjem
- Jeg vil hjem, Ellen. Nå. [flag:hjem_spurt] -> hjem2
- Ha det. -> slutt
# brevet
Det lå i sekken da jeg kom på morgenen. Tørr sekk, vått brev. Jeg tok betalt av meg selv for portoen, så det skulle være i orden.
Det er mange slike om høsten. Jeg pleier å levere dem tilbake.
- Tilbake til hvem? -> tilbake
# tilbake
Over ripa, nord for Klokkarøya. Jeg sier «ukjent adressat» når jeg slipper dem.
Ditt klarte jeg ikke å slippe. Unnskyld for det.
-> hub
# folk
Doktor Winge på Skjelvøya er fornuftig. Gudrun på Klokkarøya er den eneste der som sover om natta. Åse på Taraværet vet alt, men du må spørre pent og ikke bruke tall.
Krogh bor i et vrak. Han er hyggelig hvis du roper før du klatrer.
-> hub
# post
Berit Solhaug, Gudrun Moe, Mor Åse. Tre brev. Jeg skal til tannlegen.
Finner du et brev i sekken med ditt eget navn, så la det ligge. Det blir borte av seg selv hvis ingen åpner det.
-> hub
# post_ferdig
Lett sekk. Bra jobba.
Var det noe til deg i den? Nei, ikke svar. Du er blek nok.
-> hub
# hjem
Ja. Når som helst. Det er plass, og det er gratis. Jeg har kjørt mange ut, og jeg skulle ønske flere spurte om å få bli med tilbake.
Men du kan ikke ta med det kartet. Og du kommer ikke til å finne vegen hit igjen.
Tenk på det. Si det høyt når du er sikker.
-> hub
# hjem2
Da kaster jeg loss. Hvis du går om bord nå, er det slutt her. Er du sikker?
- Ja. Ta meg hjem. {ending:hjem} -> slutt
- Nei. Ikke ennå. -> hub

== nils
? flag:nils_feil & q:s05.s1 & has:ulke -> ulke_feil
? flag:nils_feil & q:s05.s2 & has:knurr -> knurr_feil
? q:s05.s1 & has:ulke -> ulke
? q:s05.s2 & has:knurr -> knurr
? flag:nils_feil -> feil
? flag:nils_rett -> rett
? -> hub
# hub
Hei! Det er fire båter i havna. Og én til, men den er ikke her ennå.
- Hva samler du på? [qn:s05] {q:s05.s1} -> samler
- Hvilken båt er ikke her ennå? -> femte
- Har du hørt noe rart på sjøen? -> rart
- Ha det, Nils. -> slutt
# samler
Stygge fisk! Jeg har tegnet breiflabb og rognkjeks og læreren. Men jeg mangler ulke. Alle sier den er styggest.
Kan du ta en? Jeg skal ikke ha den. Jeg skal bare se på den til den ser bort.
-> hub
# femte
Den kommer etter deg. Den er grønn, akkurat som din. Den venter til du har gått i land.
-> hub
# rart
Når jeg teller båtene, er det noen som teller med. Han er kjempeflink. Han kan tall som ikke har navn.
Bestemor sier jeg ikke skal svare. Men jeg svarer jo ikke. Jeg bare teller.
-> hub
# ulke
Åååå. Den er så stygg! Se på munnen! Den ser ut som læreren når han spiser.
Vet du hva som er enda bedre? Knurr. Den kan snakke. Kan du ta en knurr? Så kan vi spørre den om ting.
{take:ulke;+s05_ulke}
- Jeg skal prøve. -> slutt
# knurr
Hysj. Den sier noe.
Den sier ... «gå inn». Den sier det mange ganger. Hvor da inn?
Du kan få kula mi. Det er vær inni. Jeg tør ikke ha den på rommet lenger, for det regner bare når jeg sover.
{take:knurr;+s05_ferdig}
- Takk, Nils. Gå inn, du. -> slutt
# rett
Hei. Bestemor sier at jeg skal bli maler. Jeg har malt båten din. Jeg vet ikke hvor mange årer den har, så jeg malte bare noen.
- Samler du på noe? [qn:s05] {q:s05.s1} -> samler
- Det ble fint. -> slutt
# feil
God dag. Du har gått 4 112 skritt i dag.
Bestemor er lei seg klokka sju og klokka ni. Jeg har lært å si «så, så». Er det riktig?
- Si det litt saktere. -> saktere
- Samler du på noe? [qn:s05] {q:s05.s1} -> samler_feil
- Gå fra ham. -> slutt
# samler_feil
Gutten som bodde her, samlet på stygge fisk. Lista er ikke ferdig. Det mangler én ulke.
Jeg liker ikke når det mangler én.
- Jeg skal se. -> slutt
# ulke_feil
Dette er en ulke. Den er stygg. Jeg har lært at man skal si «åååå».
Åååå. Neste på lista er knurr. Den lager lyd. Gutten ville spørre den om ting.
{take:ulke;+s05_ulke}
- Jeg skal prøve. -> slutt
# knurr_feil
Den sier «gå inn». Den snakker til meg.
Du kan få kula hans. Det er vær inni. Den regner bare når noen sover, og det gjør jeg ikke.
{take:knurr;+s05_ferdig}
- Ta kula og gå. -> slutt
# saktere
Så ... så.
Takk. Det er notert.

== halvard
? q:m02.s1 -> forste
? q:m02.s3 -> snora
? q:m04.s1 -> nokkel
? q:m04.s3 -> kart
? q:m15.s5 -> sannhet
? q:m19.s1 -> siste
? natt -> natt
? -> hub
# forste
Du går tungt i trappa. Signe gikk tungt i trappa.
Kom inn. Ikke tell trinnene når du går ned igjen.
- Når så du henne sist? -> sist
- Hvorfor skal jeg ikke telle? -> telle
# sist
Trettende november 1911. Hun rodde nordover med lodd og lykt, og hun sang.
Hver november siden har jeg stått her og hørt etter. I år hørte jeg noe.
-> telle
# telle
Det ligger noe under oss. Ikke ondt, tror jeg. Bare stort, og nysgjerrig på hvor det slutter.
Når noen sier et tall over djupt vann, hører det etter. Det som er målt, er kjent. Det som er kjent, kan nås. Det er det hele. Det er derfor vi ennå er her, og derfor du ikke har hørt om oss.
- Det høres ut som overtro. -> overtro
- Hva kan jeg gjøre? -> olje
# overtro
Ja, ikke sant? Så fint det ville ha vært.
-> olje
# olje
Lykta på Sørskjeret er slukket. Kneet mitt orker ikke stigen. Ta med oljen her, tenn den og kom rett tilbake.
Vær ferdig før det blir natt. Og blir du ikke det: Kommer det noe opp langs båten, så stå stille. Tenk på ei fjøsdør. Det pleier å hjelpe meg.
{+m02_halvard;give:lampeolje}
- Jeg drar nå. -> slutt
# snora
Du er blek. Den har kjent på båten.
- Det kom et lodd opp av havet. -> lodd
# lodd
Ja. Vi lodder nedover, og den lodder oppover. Det er bare rimelig, når du tenker over det.
Den har målt Terna hundre ganger. Det nye er deg. Neste gang vil den vite hvor høy du er.
Her er reglene. Jeg har skrevet dem ned, uten tall. Unntatt fyret. Fire blink. Det tallet har jeg lånt bort til folk, og det angrer jeg på.
{+m02_ferdig}
- Det står en mann på kaia og spør etter meg. -> mann
- Takk, Halvard. -> slutt
# mann
Dybdekompaniet. Pene sko. Han kommer til å tilby deg penger for å måle noe.
Jeg kan ikke nekte deg. Du må jo spise. Men husk at ingen kan kontrollere hvilket tall du gir ham. Det er bare én som vet hvor djupt det er.
# nokkel
Du målte. Jeg så det herfra. Havet la seg flatt rundt båten, som når noen holder pusten.
Bua til Signe, ja. Jeg har hatt nøkkelen i femten år. Hver uke feier jeg trappa. Hver uke er det sand på innsida av vinduet.
{+m04_nokkel;give:kistenokkel}
- Har du ikke gått inn? -> ikke_inn
- Takk. -> slutt
# ikke_inn
Det er lys der inne enkelte kvelder. Jeg har vært redd for at det skulle være henne. Og så har jeg vært redd for at det ikke skulle være det.
# kart
Legg det bort. Jeg vil ikke se det. Hvor mye er hvitt?
- Det meste. -> hvitt
- Mindre enn i går. -> hvitt
# hvitt
Så lenge det er hvitt, er det vårt.
Hva står det nederst? «Hva Anton veier.» Ja. Anton Solhaug druknet i 1919. Jeg bar kista. Den var tom.
Han kom hjem i våres. Dra til Skjelvøya, i vest. Snakk med doktoren før du snakker med kona. Og ta med deg noe varmt å drikke.
{+m04_ferdig}
- Han kom hjem? -> hjem
- Jeg drar til Skjelvøya. -> slutt
# hjem
Gikk rett opp av sjøen og hengte fra seg lua. Folk gråt av glede. Så begynte de å snakke lavere.
# sannhet
Det er loggboka hennes. Ja. Da vet du det.
- Hun skriver at du leste beskrivelsen. -> feilen
# feilen
Hun kom hit den siste kvelden. Hun hadde skrevet ned seg selv på fire ark. Høyde, vekt, arr, hva hun ler av. Hun spurte om jeg fant noen feil.
Jeg fant én. Hun hadde skrevet at hun ikke var redd.
Jeg sa det til henne. Hun sa: «La det stå, så kommer jeg modigere hjem.» Og jeg lot henne gå, fordi jeg var glad i henne og ikke hadde fått sagt det. Så det sto ikke på arkene, det heller.
{+m15_ferdig;+vet_om_feilen}
- Så det var hun som fant opp det hele. -> metode
# metode
Hun ville ha faren deres hjem. Falck ville ha gutten sin. De var ikke onde. De var bare nøyaktige.
Nå må du nordover. Krogh vet vegen til Nullholmen. Vær forsiktig på sjøen. Det har ligget en båt utenfor i natt, og jeg trodde det var din.
# siste
Så. Marbakken.
Jeg har tenkt på hva jeg skulle si. Jeg har hatt femten år på meg, og det ble ikke bedre enn dette: Den kommer til å ha stemmen hennes. Den kommer til å mene det den sier. Du skal være snill mot den. Men du skal ikke hjelpe den med noe.
- Hva hvis det er henne? -> hvis
- Hva ville du ha gjort? -> gjort
# hvis
Spør den om den er redd. Signe var livredd. Det var det fineste ved henne.
-> gjort
# gjort
Kartet må ikke bli ferdig. Om du brenner det, blir vi borte for verden, og det kan jeg leve med.
Og kan du hele visa, så syng. Det er alt jeg vet. Dra nå, før jeg blir gammel.
{+m19_halvard}
- Tenn lykta for meg. -> slutt
# natt
Hysj. Hør. Fire. Ja, det var fire.
-> hub
# hub
Sett deg i vinduet hvis du vil. Der er det tørt.
- Kan du et vers av ei gammel vise? [qa:s24 & !flag:vers_1] {+vers_1;note:n_v1;forstand:5} -> vers
- Trenger fyret noe? [qd:m02 & qn:s06] {q:s06.s1} -> linse
- Jeg har ei linse til deg. [qa:s06 & has:linse] {take:linse;+s06_ferdig} -> linse_ferdig
- Har du sett noe merkelig der ute? [qd:m04 & qn:s20] {q:s20.s1} -> faering
- Årene rodde av seg selv. [qa:s20 & has:tomfering_aare] {take:tomfering_aare;+s20_ferdig} -> faering_ferdig
- Fortell om Signe. [qd:m02] -> signe
- Hva er den femte blinken? [qd:m02] -> femte
- Ha det, Halvard. -> slutt
# signe
Hun kunne se på vannet og si hvor djupt det var. På favnen. Du kan det du også, ikke sant? Du har bare vett til å tie om det.
Hun lo høyt i kirka. Hun kokte kaffe som smakte tau. Hun rettet på folk. Alle trodde det var fordi hun var stolt, men hun kunne ikke la en feil ligge der helt alene.
-> hub
# femte
Fire blink er mine. Mellom dem er det mørkt. Noen netter kommer det en til, litt lenger nord, i samme takt.
Den prøver å være et fyr. Jeg tror den mener det godt. To båter har styrt etter den.
-> hub
# vers
Å, den. Mor sang den. «Hold fyret i ryggen til skuldra blir varm, og skjæret med lykt under venstre arm.»
Resten har jeg ikke. Vi fikk ett hver, slik at ingen skulle kunne miste alt.
-> hub
# linse
Det er en sprekk i linsa. Når lyset går gjennom den, blir det nesten en blink til. Jeg vil ikke hjelpe den.
Det sto ei linse i Blindfyret, utenfor Villskjera. Det fyret har aldri gjort noen nytte. Ta den.
-> hub
# linse_ferdig
Ren som en vintermorgen. Se nå. Fire. Og så skikkelig mørkt.
Du aner ikke hvor godt et skikkelig mørke er.
-> hub
# faering
En færing sør for oss. Tom. Den går mot strømmen, og årene ror.
Jeg vil vite hvem sin den er. Var. Er.
-> hub
# faering_ferdig
Den er varm. Dette er Peders åre. Se, han risset inn initialene.
Han ror hjem. Han har bare ikke fått med seg at han ikke er der. Vi lar ham holde på.
-> hub

== agent
? q:m03.s1 -> tilbud
? q:m03.s5 -> rapport
? qa:m03 -> venter
? qd:m03 -> etter
? -> avvis
# avvis
God dag. Fint vær. Jeg venter på noen. Jeg har god tid.
# tilbud
Aarvik. Kaptein Falck hilser. Vi i Dybdekompaniet satte stor pris på søsteren Deres.
Tre punkter, tre dybder. Hundre og tjue kroner. De har allerede loddet om bord, ser jeg. Terna er godt utstyrt.
- Hva skal dere med tallene? -> hvorfor
- Greit. Jeg gjør det. {+m03_tatt} -> avtale
# hvorfor
Et kart. Det finnes ikke kart over Nattværet. Det er en skam, synes De ikke? At det skal finnes et sted der folk kan bli borte.
Tenk om det gikk an å slippe å miste noen. Det er alt kapteinen vil.
- Greit. Jeg gjør det. {+m03_tatt} -> avtale
# avtale
Utmerket. Kryssene er merket av. Hestebåen, Lomsrenna, og ett til. Det siste har ikke noe navn. Vi venter på forslag.
# venter
Tre punkter. Ta den tida De trenger. Jeg har allerede notert når De blir ferdig.
# rapport
De er tilbake. To minutter etter skjema. Hvor djupt er det?
- Oppgi de riktige tallene. {+tall_ekte;kr:120;forstand:-10} -> ekte
- Dikt opp tre tall. {+tall_falske;kr:120;forstand:5} -> falske
# ekte
Takk. Sytten. Tjuefire. Og ... ja. Den siste skriver jeg med blyant.
Kjente De det? Det var akkurat som om noen svelget. Kapteinen gleder seg til å møte Dem.
# falske
Ni. Tretti. Og sju hundre og tolv.
Interessant. Det er ikke de tallene vi hadde. Men De er en Aarvik, så da er det vel bunnen som tar feil.
Jeg noterer det. Jeg noterer det med blekk.
# etter
Kapteinen er på Nullholmen. Når De er klar, finner De vegen. Eller den finner Dem.
""")
for k,v in D.items(): save("dialogues/"+k,v)
print(list(D))
