from lib import *
NN=[]
def n(id,t,a,*x): NN.append(dict(id=id,title=t,author=a,text=list(x)))
n("n_regler","Regler for folk i båt","Halvard Brekke","Si ikke dybden høyt. Si at det er nok, eller at det ikke er nok.","Tell ikke fangsten før du er i land. Tell ikke båter på sjøen. Tell aldri folk.","Fyret blinker fire ganger. Hvis det blinker fem, er det ikke jeg som har gjort det siste. Styr ikke etter det.","Kommer det ei snor opp, så stå stille og tenk på noe annet. Den kjenner bare på båten. Foreløpig.")
n("n_loddsnora","Loddsnora","Min egen dagbok","Vi slipper lodd for å finne ut hvor djupt det er. Jeg har gjort det hele livet, og aldri tenkt på at noen kunne gjøre det samme fra den andre sida.","Hvor grunt er det her oppe, sett derfra?")
n("n_trekryss","Tre kryss","Min egen dagbok","Bunnen ved det tredje krysset flyttet seg da jeg målte. Ikke som om den flyktet. Som om den ville se hvor langt jeg hadde snor.","I brevet skrev Signe: «Førti favner i dag. I går trettiåtte.» Hun må ha ligget akkurat der. Hun må ha ligget der nå i høst.")
n("n_signe_1","Kartet i kista","Signe Aarvik","Kartet blir til mens jeg seiler. Hver gang jeg har vært et sted, kommer det en strek, og så et lite tall.","Det er hennes hånd. Det er hennes sjutall. Hun var alltid så stolt av å gjøre ting ferdig.")
n("n_kart","Det halve kartet","Min egen dagbok","Halvard ville ikke se på kartet. Han spurte bare hvor mye som var igjen av det hvite.","«Så lenge det er hvitt, er det vårt,» sa han.")
n("n_journal","Journal, A. Solhaug","Dr. Alma Winge","Mann, 41 år ved død. 41 år ved undersøkelse, sju år senere. 178 cm. 81,000 kg. Vekten er lik hver dag, før og etter mat.","Pasienten husker bryllupet, men bare det kona har fortalt om. Han ler på riktig sted i historien. Hvis jeg forteller den feil, ler han på samme sted.","Jeg har ingen diagnose. Jeg har et ord, og det er «nesten».")
n("n_register","Registeret over gjenfunne","Rustad Canning, avdeling for is","Framgangsmåte: Den etterlatte beskriver den savnede så nøyaktig som mulig. Beskrivelsen festes til lodd og senkes ved Marbakken. Ventetid seks dager.","Merknad: Ikke beskriv noe du ikke er sikker på. Det blir med.","Merknad 2: Ikke la barn beskrive.","Godkjent: A. Falck. Metode: S. Aarvik.")
n("n_boks","Etikett","Rustad Canning","ALLTID LIKE MANGE I BOKSEN.","På innsida av etiketten, i speilvendt trykk: «ALLTID LIKE MANGE PÅ ØYA.»")
n("n_brakka","Skiftlista","Rustad Canning","Skift 1: 20 mann. Skift 2: 20 mann. Skift 3: 20 mann.","Det bor tjue mann i brakka.")
n("n_bronn","Notat ved brønnen","Sokneprest Thorsen","Jeg satte opp kikkerten for å se hvor djup brønnen er. Det var hovmod.","Den som ser, blir sett. Jeg hadde trodd det var en trøst.")
n("n_nattverd","Den ekstra","Min egen dagbok","Vi var elleve i kirka. Jeg telte ikke, jeg så på knaggene. Det hang tolv våte frakker.","Presten delte ut til tolv. Den tolvte satt bak meg og sang med. Den kunne alle versene, men ikke når man skal puste.")
n("n_med","Om méd","Sanna, etter hukommelsen","Kart sier hvor alt er. Méd sier hvordan du kommer dit. Det er ikke det samme.","Du trenger ei odde, en skorstein og ei tante å tenke på. Når de står rett over hverandre, er du framme.","Det kan ikke skrives ned som tall. Det er derfor vi fortsatt har det for oss selv.")
n("n_nils","Regneheftet","Nils Torvik","12 epler – 5 epler = 7 epler.","4 båter i dag. 4 båter i dag. 5 båter i dag.","Han som teller nede sier at jeg er flink. Han sier jeg kan få telle noe større.")
n("n_fremad","Messa på «Fremad»","Min egen dagbok","Sytti mann reiste ut, og sytti kom inn. Så kom det sytti til. Kompaniet betalte lønn til alle, for papirene stemte.","Det var sikkert i den rekkefølgen det gikk galt: først stemte papirene.")
n("n_signe_2","Loggboka","Signe Aarvik","12. november 1911. Far kom tilbake på tirsdag. Han druknet da jeg var ni. Han har riktig jakke. Han kaller meg «datter», for jeg skrev ikke ned at han kalte meg Lillelodd.","Den der nede mener ikke noe vondt. Den vet ikke hvor den selv slutter, og den spør oss, fordi vi virker så sikre på det.","Jeg går ned og forklarer. Halvard har lest gjennom beskrivelsen. Han fant én feil. Jeg lot den stå.")
n("n_speil","Speilbåten","Min egen dagbok","Den løftet hånda litt før meg. Den gjettet riktig.","Jeg har begynt å gjøre små ting jeg ikke pleier. Går opp trappa med feil fot. Hilser på folk jeg ikke liker.")
n("n_karthall","Golvet i Karthallen","Min egen dagbok","Falck tror at det som er helt nøyaktig beskrevet, ikke kan gå tapt. Derfor har han laget hele verden en gang til, i bly.","Jeg tror det er omvendt. Den der nede har lært å bruke kartet. Den dagen det er ferdig, trenger den ikke lodd lenger. Da kan den bare gå.")
n("n_utkast","Brevutkastene","«Signe»","«Kjære de. Det er førti under kjølen.»","«Kjære dæg. Det er førti favner under kjølen i dag. Jeg er Signe. Jeg har arr.»","«Kjære deg. Det er førti favner under kjølen i dag. I går var det trettiåtte. Kom og se. Ta med lodd.»","Det var aldri henne som skrev. Den lærte seg å savne meg, for å få meg hit.")
n("n_konto","Signes konto","Magda Torvik","Kaffe, kr 2. Snor, 200 favner, kr 31. Snor, 200 favner, kr 31. Snor, 200 favner, kr 31.","Siste post er fra september i år: «Blyant, kr 0,20. Kunden våt.»")
n("n_fiskedoktor","Om de målte fiskene","Dr. Alma Winge","De er ikke syke. De er rettet på.","Noe tar opp en torsk og har et spørsmål om den. Når torsken kommer tilbake, er svaret skrevet på. Jeg kan lese enkelte av dem. Det er dybder, og de blir mindre.")
n("n_kjennemus","Kjennemusa","Dr. Alma Winge","Den har ansiktet til min mor. Ikke slik hun var. Slik jeg pleide å beskrive henne.","Jeg har lagt den tilbake på sprit og skrevet en ny beskrivelse, med alle feilene hennes. Den blir ikke sendt. Den er til meg.")
n("n_liste","Mannskapsliste, D/S «Fremad»","Ukjent","9. Johan Nerli, matros. Synger falskt. Redd for måker. God kamerat.","Noen har strøket ut «god» og skrevet «min».")
n("n_flaske1","Flaskepost, 1888","Ukjent","Jeg er på et skjær vest for Taraværet. Jeg har mat til tre dager. Skynd deg.")
n("n_flaske2","Flaskepost, samme hånd","Ukjent","Takk for at du ikke skyndte deg. Det går fint nå. Vi er mange.")
n("n_taarn","Telleverket","Dybdekompaniet","Avlest 1912: 9 999 favner. Avlest 1919: 99 999 favner. Avlest 1926: se vedlagte ark. Se vedlagte ark. Se vedlagte ark.")
n("n_hole","Klokkerhola","Min egen dagbok","Fire tusen år gamle hender, og den siste er perfekt. Folk har tegnet for den hele tida. Den har bare aldri fått et kart før nå.")
V=[("Halvards vers","Halvard Brekke","Hold fyret i ryggen til skuldra blir varm, og skjæret med lykt under venstre arm."),
("Berits vers","Berit Solhaug","Når røyken fra Skjelvøya legger seg ned, da snur du mot landet og lar den få fred."),
("Gudruns vers","Gudrun Moe","Hør klokka som tier, og styr dit den var, for den som vil spørre, må tåle et svar."),
("Åses vers","Mor Åse","Der taren står stille og strømmen går inn, der løfter du åra og lytter på vind."),
("Kroghs vers","Reidar Krogh","Gå utenom vrakene, hils dem med navn, for den som blir talt, finner aldri ei havn."),
("Petras vers","Petra Lunds bestemor","Legg messing og måler i skuffen og lukk, et hav uten tall er et hav uten sukk."),
("Det siste verset","Signe Aarvik","Og spør noen etter hvor djupt det kan gå, så si at det går dit det går. Og la stå.")]
for i,(t,a,x) in enumerate(V): n(f"n_v{i+1}",t,a,x)
n("n_vise","Méd-visa, hel","Alle",*[v[2] for v in V])
save("notes",NN)
save("endings",[
dict(id="brent",title="Hvitt papir",text=["Kartet brenner dårlig, for det er vått tvers gjennom. Men det brenner.","Strek for strek blir Nattværet borte fra papiret. Så fra radioen. Så fra andres hukommelse. Under deg stanser noe stort og leter etter stedet der du var.",
 "Signe sier navnet ditt én gang til, nesten riktig. Så er snora slakk.","Du finner hjem til Vardhamna på røyklukt og hundeglam. Magda skriver deg opp på ny konto. Postbåten kommer aldri mer. Den vet ikke hvor den skal.",
 "Om kvelden blinker fyret fire ganger. Dere teller ikke. Men dere hører etter."]),
dict(id="fullfort",title="Retur: fullstendig",text=["Du skriver det siste tallet. Det er ikke stort. Det er bare det siste.","Signe kommer opp av vannet og er tørr. Hun har arret. Hun har latteren. Hun kaller deg det hun kalte deg da dere var små, for du skrev det ned.",
 "Dere seiler sørover sammen i verdens fineste vær. Bak dere legger havet seg helt flatt, slik man glatter ut et kart før man reiser.","Den første natta hjemme våkner du av at det går i trappa. Tunge, tålmodige skritt. De stanser på hvert trinn for å kjenne hvor høyt det er.","«Ikke vær redd,» sier Signe fra mørket. «Den vil bare se hvor vi bor.»"]),
dict(id="bli",title="Målemannen",text=["«Den spør fordi ingen svarer ordentlig,» sier du. «Jeg kan svare.»","Du tar loddet i hendene og går over ripa. Det er ikke kaldt. Det er bare langt.",
 "Signe slipper snora. Femten år renner av henne på ett sekund, og hun puster inn som en som har ventet på tur. Det er Krogh som finner henne, i Terna, med hendene fulle av hvitt papir.","Der nede forteller du. Du begynner med lefsa og dårlig vær. Du passer på å gjøre noen feil hver dag, så det aldri blir ferdig.",
 "I oktober får Signe et brev. Håndskrifta er din. Hun legger det uåpnet i ovnen, slik dere avtalte, og gråter litt, og hogger ved."]),
dict(id="falskt",title="Et hav som ikke finnes",text=["Du synger. Stemmen din er ikke pen, men visa er ikke laget for pene stemmer.","Sju vers uten et eneste tall. Den der nede lytter, slik den alltid har lyttet, og begynner å følge vegen: fyret i ryggen, røyken som legger seg, klokka som var. Visa har aldri handlet om dette havet. Den handler om et annet, som taraværingene fant på til den.",
 "Det er større enn verden, og det er ingen bunn i det. Det er det første stedet noen har beskrevet som er stort nok.","Snorene slakner, én etter én, som når noen endelig setter seg. Så er den borte. Den er ikke død. Den er framme.",
 "På kaia i Vardhamna står Signe, førtifire år gammel, med grått i håret som ingen har beskrevet. «Du er blitt gammel,» sier hun. «Du er blitt frekk,» sier du.","Fyret blinker fire ganger. Så er det bare mørkt, slik det skal være."]),
dict(id="hjem",title="Postbåten",text=["Du går om bord hos Ellen med kofferten og uten kartet. Ingen bebreider deg. Halvard løfter lua fra fyrtrappa.","Du får arbeid i en by med trikk. Du sover godt. Du lærer deg å si at du hadde en søster.",
 "I oktober året etter ligger det et brev på dørmatta. «Kjære deg. Det er fire trinn opp til døra di. I går var det fem.»"]),
])
