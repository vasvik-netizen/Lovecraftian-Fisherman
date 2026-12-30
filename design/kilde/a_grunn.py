from lib import *
save("game",{"title":"Marbakken","subtitle":"Det som er målt, er kjent. Det som er kjent, kan nås.","start_harbor":"vardhamna","start_money":60,"start_quest":["m01","s1"],
"intro":["Høsten 1911 reiste søsteren din, Signe Aarvik, ut til Nattværet for å lodde dybder for Dybdekompaniet. Hun skrev hver uke. I november sluttet brevene å komme.",
"Du sørget. Du ble voksen. Du lærte å leve av fisk og ikke av svar.",
"Så, i oktober 1926, kom det et brev til. Hennes håndskrift. Hennes måte å sette komma på. Blekket var ikke tørt.",
"«Kjære deg. Det er førti favner under kjølen i dag. I går var det trettiåtte. Kom og se. Ta med lodd.»",
"Postbåten satte deg av i Vardhamna i grålysninga, og snudde uten å legge til."]})
I=lambda id,name,x,z,r,h,seed,b,ro,desc:dict(id=id,name=name,x=x,z=z,radius=r,height=h,seed=seed,biome=b,rough=ro,desc=desc)
save("islands",[
I("vardholmen","Vardholmen",0,650,200,38,1911,"gress",.4,"Den ytterste holmen med folk på, sier de som bor her. Husene står med ryggen til havet."),
I("skjelvoya","Skjelvøya",-950,350,230,62,1734,"stein",.55,"Hermetikkfabrikken går døgnet rundt. Ingen husker sist noen ble ansatt, men det blir stadig flere på skiftet."),
I("klokkaroya","Klokkarøya",-850,-600,190,78,1613,"furu",.6,"En kirke, en kirkegård og et prestegjeld uten barn. Klokka i tårnet er stum. Den under vannet er ikke det."),
I("taravaeret","Taraværet",850,500,170,10,77,"myr",.3,"Pålehus og flåter i en skog av tare. Spør du hvor mange de er, svarer de: alle."),
I("villskjera","Villskjera",1000,-450,160,24,404,"stein",1.0,"Svart berg og rustne skrog. Vrakene ligger der de ble talt."),
I("nullholmen","Nullholmen",100,-650,150,34,1000,"aske",.15,"Dybdekompaniets målestasjon. Alt her er nøyaktig, også det som ikke burde være det."),
I("sorskjeret","Sørskjeret",-250,1150,60,11,12,"stein",.8,"Et skjær med ei parafinlykt og ingen grunn til å bli."),
I("hvalgrava","Hvalgrava",-1250,1050,85,14,52,"aske",.5,"Ribbein høye som kirkespir. Noen har sortert dem etter lengde."),
I("passergrunnen","Passergrunnen",1250,-1100,80,8,2,"stein",.7,"Lav grunne med to rader hull i berget, jevne som sting."),
I("umaloya","Umåløya",-1250,-1250,130,30,7,"gress",.35,"Finnes ikke på kartet. Finnes ikke mens du ser på kartet, heller."),
])
H=lambda id,name,isl,a,b,s,desc:dict(id=id,name=name,island=isl,angle=a,buildings=b,services=s,music="harbor",desc=desc)
save("harbors",[
H("vardhamna","Vardhamna","vardholmen",180,["shop","boathouse","house_a","tavern","house_b"],["market","shipyard","store","bed"],"Rødmalte buer, tørrfisk på hjell og lys i alle vinduer unntatt ett."),
H("skjelvika","Skjelvika","skjelvoya",150,["shop","house_a","house_b","boathouse","house_c"],["market","store","bed"],"Betongkai med skinner rett ut i sjøen. Skrittene i gata går i takt."),
H("klokkarhamna","Klokkarhamna","klokkaroya",120,["church","house_c","house_a"],["store","bed"],"Steintrapp rett opp til kirka. Tangen vokser på feil side av flomålet."),
H("flatehamna","Flåtehamna","taravaeret",250,["house_c","boathouse","house_b","tavern"],["market","store","bed"],"Hytter på påler, lykter av fiskeskinn, sang. Ingen klokker."),
H("kroghs_vrak","Kroghs vrak","villskjera",230,["boathouse","house_c"],["market","shipyard","bed"],"Halvparten av et lasteskip, kilt fast i berget. Det ryker fra skorsteinen."),
H("nullkaia","Nullkaia","nullholmen",180,["shop","house_a","house_b","lighthouse"],["market","shipyard","store","bed"],"Vannstanden er malt på kaia. Den stemmer alltid."),
H("umalhamna","En kai","umaloya",135,["house_a"],["bed"],"Noen har lagt fram ei trosse til deg."),
])
def N(id,name,title,h,b,model,tint,**k):
    d=dict(id=id,name=name,title=title,harbor=h,building=b,model=model,tint=tint,dialogue=id); d.update(k)
    return {a:v for a,v in d.items() if v is not None or a=="building" and h}
save("npcs",[
N("magda","Magda Torvik","Landhandler","vardhamna",0,"woman_b","#7a3b2e"),
N("jorn","Jørn Sletta","Båtbygger","vardhamna",1,"man_b","#4f5b45"),
N("ellen","Ellen Kvam","Postfører","vardhamna",3,"woman_a","#2f4a66"),
N("nils","Nils Torvik","Magdas barnebarn","vardhamna",None,"child","#b5893c",**{"if":{"any":[{"quest_not":"m12"},{"flag":"nils_hjemme"}]}}),
N("halvard","Halvard Brekke","Fyrvokter",None,None,"elder","#3a4450",island="vardholmen",angle=330,dist=.55),
N("alma","Doktor Alma Winge","Distriktslege","skjelvika",1,"woman_a","#8a8f8c"),
N("berit","Berit Solhaug","Enke, inntil nylig","skjelvika",2,"woman_b","#a08a4a"),
N("anton","Anton Solhaug","Kom igjen","skjelvika",4,"man_a","#5f6b6e",**{"if":{"not_flag":"anton_borte"}}),
N("rustad","Disponent Konrad Rustad","Rustad Canning","skjelvika",0,"man_b","#4a3f36"),
N("elias","Sokneprest Elias Thorsen","Sokneprest","klokkarhamna",0,"priest","#1d1d22"),
N("gudrun","Gudrun Moe","Klokker","klokkarhamna",1,"woman_b","#56634f"),
N("aase","Mor Åse","Eldst på Taraværet","flatehamna",0,"elder_woman","#8c6a2f"),
N("iver","Iver Tangen","Dykker","flatehamna",1,"man_a","#3f6b5c"),
N("sanna","Sanna","Visesanger","flatehamna",3,"woman_a","#a4552f"),
N("krogh","Reidar Krogh","Vrakplukker","kroghs_vrak",0,"man_b","#6e4a30"),
N("olsen","Telegrafist Olsen","På lufta siden 1911",None,None,"robed","#26343a",island="villskjera",angle=300,dist=.6),
N("falck","Kaptein Aksel Falck","Dybdekompaniet","nullkaia",1,"man_a","#23303f"),
N("petra","Ingeniør Petra Lund","Dybdekompaniet","nullkaia",0,"woman_a","#66727a"),
N("nummer_ni","Nummer Ni","Målemann","nullkaia",None,"man_a","#c9ccc6"),
N("agent","Falcks utsending","Dybdekompaniet","vardhamna",None,"man_a","#23303f",**{"if":[{"quest_done":"m02"},{"quest_not":"m17"}]}),
N("lykt","Lyktekona","Handler om natta",None,None,"lykt","#c9a24a",island="hvalgrava",angle=90,dist=.8,**{"if":{"time":"natt"}}),
N("to_nilser","To like gutter","Nils og Nils",None,None,"child","#b5893c",island="passergrunnen",twin=True,angle=200,dist=.6,**{"if":[{"quest":["m13","s2"]},{"not_flag":"nils_rett"},{"not_flag":"nils_feil"}]}),
N("signe","Signe Aarvik","Søsteren din","umalhamna",0,"woman_a","#7f97a3",**{"if":{"flag":"alle_vers"}}),
])
# id|navn|latin|soner|tid|pris|kg|str|styrke|vanlighet|farger|form|tekst
F="""sei|Sei|Pollachius virens|kyst sokkel|alle|8|1-6|2x1|3|1|#4a5a5c #c4ccc6|torsk|Arbeidsfisk. Biter på alt, også skuffelse.
torsk|Torsk|Gadus morhua|kyst sokkel|alle|12|2-14|2x1|4|.9|#7d7a4e #d9d3b0|torsk|Landet er bygd på denne. Du merker det på lukta.
hyse|Hyse|Melanogrammus aeglefinus|kyst sokkel|dag|11|1-4|2x1|3|.8|#6b6a72 #d8d8d8|torsk|Den svarte flekken heter fingermerket. Ingen her vil si hvem sin finger.
hvitting|Hvitting|Merlangius merlangus|fjaere kyst|alle|6|0.3-1|1x1|1|.9|#9aa09a #e8e8e2|torsk|Liten, blek og alltid blant de første til å gi opp.
lyr|Lyr|Pollachius pollachius|kyst|dag|10|1-6|2x1|4|.7|#6e6a35 #b9ad6a|torsk|Står i tareskogen og ser ut som den venter på noen.
lange|Lange|Molva molva|sokkel djup|alle|27|3-20|3x1|5|.6|#6a6152 #c9bfa4|aal|Lang nok til at gamlekara kalte den «et par».
brosme|Brosme|Brosme brosme|sokkel djup|alle|15|1-8|2x1|4|.6|#7a5c38 #c8b48c|torsk|Bunnfisk med ansikt som ei stengt dør.
lysing|Lysing|Merluccius merluccius|sokkel|natt|16|1-7|2x1|4|.5|#5c6468 #cfd4d4|torsk|Kommer opp om natta. Tennene er vendt innover, som på alt som vil beholde.
sild|Sild|Clupea harengus|fjaere kyst|alle|4|0.1-0.4|1x1|1|1|#44627a #dfe7ea|sild|Havets småpenger.
makrell|Makrell|Scomber scombrus|fjaere kyst|dag|7|0.3-1.2|1x1|2|.8|#2f6a62 #dfe6df|sild|Spis den aldri i måneder du ikke vet navnet på.
brisling|Brisling|Sprattus sprattus|fjaere kyst|alle|3|0.02-0.05|1x1|1|.9|#5b7586 #e4e9ea|sild|Bestemt for boks. Den vet det, tror du.
horngjel|Horngjel|Belone belone|fjaere kyst|dag|9|0.3-1|2x1|3|.5|#3e7a6d #d6e6df|aal|Grønne bein. Det er helt normalt. Dette er normalt.
rodspette|Rødspette|Pleuronectes platessa|fjaere kyst|dag|10|0.5-3|1x1|2|.8|#6a5236 #c2612c|flyndre|Oransje prikker, spredt uten mønster. Nyt det så lenge det varer.
smorflyndre|Smørflyndre|Glyptocephalus cynoglossus|sokkel|alle|13|0.4-2|1x1|2|.6|#8a7660 #cbb99c|flyndre|Tynn som et brev.
piggvar|Piggvar|Scophthalmus maximus|kyst|alle|52|2-9|2x2|5|.3|#6d6248 #a2946e|flyndre|En verdifull stein som svømmer.
kveite|Kveite|Hippoglossus hippoglossus|sokkel djup|dag|170|15-150|3x3|8|.18|#4c4a3a #e6e2d4|flyndre|Helligfisk. Første fangst skal du takke for. Ikke spør hvem.
blakveite|Blåkveite|Reinhardtius hippoglossoides|djup|alle|62|2-10|2x2|5|.4|#33383f #6b727a|flyndre|Mørk på begge sider. Har ingenting å skjule, bare ingen å vise det til.
steinbit|Steinbit|Anarhichas lupus|kyst sokkel|alle|28|2-12|2x1|6|.5|#56636a #8c989c|aal|Knuser skjell med tenner som gravstøtter.
uer|Uer|Sebastes norvegicus|sokkel djup|alle|22|1-6|1x1|3|.6|#c23b22 #f0b79a|torsk|Øynene er store fordi den har sett det som er under.
breiflabb|Breiflabb|Lophius piscatorius|sokkel djup|natt|70|5-30|2x2|6|.35|#4d4033 #9a8566|dyphav|Fisker etter andre med sitt eget lys. Yrkesstolthet.
rognkjeks|Rognkjeks|Cyclopterus lumpus|fjaere kyst|dag|12|0.5-4|1x1|2|.5|#5d7a80 #a8584a|torsk|Hannen passer eggene til han dør. Så passer han dem litt til.
berggylt|Berggylt|Labrus bergylta|fjaere kyst myr|dag|11|0.5-3|1x1|3|.6|#3c7c56 #c98b3a|torsk|Fargerik og bofast. Taraværingene hilser på den.
ulke|Vanlig ulke|Myoxocephalus scorpius|fjaere kyst|alle|2|0.1-0.5|1x1|1|.8|#5c4a38 #a08a6a|torsk|Stygg, sint og uskyldig.
knurr|Knurr|Eutrigla gurnardus|kyst sokkel|alle|8|0.2-1|1x1|2|.5|#8a4e44 #d9bdae|torsk|Lager lyd når du tar den opp. Lytt ikke etter ord.
tobis|Tobis|Ammodytes tobianus|fjaere|dag|3|0.01-0.04|1x1|1|.7|#7f9a94 #e3ebe6|aal|Graver seg ned når noe går forbi. Følg med på sanden.
sjoorret|Sjøørret|Salmo trutta|fjaere|dag|24|0.5-5|2x1|5|.35|#7c8a8c #e5e6e0|torsk|Blank som en ny unnskyldning.
laks|Laks|Salmo salar|fjaere kyst|dag|58|3-16|2x1|7|.18|#5b7588 #e0e4e6|torsk|Finner alltid hjem. Det er ikke alltid en god egenskap.
aal|Ål|Anguilla anguilla|fjaere myr|natt|18|0.3-2|2x1|3|.6|#3a3c28 #8c8650|aal|Ingen har sett dem gyte. De som bor her, har sluttet å lete.
haval|Havål|Conger conger|kyst sokkel|natt|42|5-35|3x1|7|.35|#3b4046 #7c848a|aal|Bor i vrak. Betaler ikke leie.
pigghaa|Pigghå|Squalus acanthias|kyst sokkel|alle|14|1-7|2x1|4|.5|#5d6468 #cdd2d2|hai|Går drektig i to år. Tålmodig folk.
haakjerring|Håkjerring|Somniosus microcephalus|djup avgrunn|alle|180|150-700|4x2|10|.12|#4b4a48 #7d7a74|hai|Den eldste av dem svømte her før fyret, kirka og ordene for dem.
skate|Storskate|Dipturus batis|sokkel djup|alle|95|10-60|3x2|7|.25|#5a5044 #b0a48e|rokke|Kommer opp av mørket som et flygende gulv.
piggskate|Piggskate|Raja clavata|kyst|natt|34|1-8|2x2|4|.4|#76633f #b79d63|rokke|Tornene er til å lese med, sier de blinde.
taskekrabbe|Taskekrabbe|Cancer pagurus|fjaere kyst|natt|14|0.3-2|1x1|2|.7|#a4512c #2b1d18|krabbe|Fullest ved fullmåne. Går aldri rett på sak.
hummer|Hummer|Homarus gammarus|kyst|natt|45|0.5-4|1x1|3|.25|#1f3350 #c86a3a|krabbe|Blåsvart ridder av kjelleren.
trollkrabbe|Trollkrabbe|Lithodes maja|sokkel djup|alle|52|0.5-3|2x2|3|.4|#b1452e #e39b76|krabbe|Navnet er gitt av folk som ikke hadde sett ekte troll.
sjokreps|Sjøkreps|Nephrops norvegicus|sokkel|natt|26|0.05-0.3|1x1|1|.5|#d9764a #f2c7a4|krabbe|Tynne klør, dyre vaner.
akkar|Akkar|Todarodes sagittatus|kyst sokkel djup|natt|17|0.3-2|1x1|4|.6|#8f3f3a #e2b9a6|blekksprut|Kommer til lyset. Blir når det slukkes.
attearma|Åttearma blekksprut|Eledone cirrhosa|kyst sokkel myr|natt|23|0.3-1.5|1x1|3|.35|#a8562e #e0a678|blekksprut|Teller til åtte uten å mene noe med det.
havmus|Havmus|Chimaera monstrosa|djup|alle|20|0.5-2.5|2x1|3|.5|#8a7f8e #d8d2da|dyphav|Leveren ble brukt som lampeolje. Lyset var visst rart.
skolest|Skolest|Coryphaenoides rupestris|djup avgrunn|alle|16|0.5-1.6|2x1|2|.6|#5a5458 #948c90|dyphav|Mest hode og hale, som en dårlig fortelling.
vassild|Vassild|Argentina silus|djup|alle|13|0.3-1.5|1x1|2|.6|#8f8a62 #ded9b4|sild|Lukter agurk. Ingen vet hvorfor. La det ligge.
kolmule|Kolmule|Micromesistius poutassou|sokkel djup|natt|7|0.1-0.5|1x1|1|.8|#3f5566 #c9d3d8|torsk|Svart i kjeften, som om den har smakt på noe.
lysprikk|Lysprikkfisk|Benthosema glaciale|djup avgrunn|natt|9|0.01-0.03|1x1|1|.7|#1f2f3f #7fd6e0|dyphav|Små stjerner i feil himmel.
svarthaa|Svarthå|Etmopterus spinax|djup avgrunn|natt|21|0.3-1|1x1|3|.5|#17191d #4fb0b8|hai|Lyser på undersida, for å skjule at den er der.
hakskjell|Kamskjell|Pecten maximus|fjaere myr|dag|13|0.1-0.4|1x1|1|.5|#b36a4a #ead2b6|krabbe|Har opptil to hundre øyne. De fleste er vennlige.
laksestorje|Laksestørje|Lampris guttatus|djup|dag|260|20-80|3x3|8|.05|#b2452f #7a8fb0|flyndre|Rund og rød som en solnedgang ingen har bestilt.
storje|Makrellstørje|Thunnus thynnus|kyst sokkel|dag|320|120-400|4x2|10|.05|#1f3550 #c4ccd4|sild|Går den, så går du med.
sildekonge|Sildekonge|Regalecus glesne|avgrunn|natt|340|20-90|5x1|9|.03|#b9c4cc #c2332b|aal|Når den viser seg i overflata, er det enten uvær eller besøk.
stordypulke|Paddeulke|Cottunculus microps|djup avgrunn|alle|15|0.1-0.6|1x1|1|.5|#8a6f70 #c2a8a4|dyphav|Bløt og trist. Har gitt opp formen under trykket."""
# målte (forvrengte): id|navn|original|pris|str|styrke|vanlighet|farger|tekst
A="""gradsei|Gradert sei|sei|26|2x1|4|.5|#3b4a52 #f0f0e4|Sidelinja har fått streker. Ti små, én lang, ti små. Den er nøyaktig én meter. Det er de alle.
talltorsk|Talltorsk|torsk|38|2x1|5|.5|#8a865a #1b1b1b|Flekkene på flanken er tall. De teller nedover fra halen mot hodet.
handhyse|Håndhyse|hyse|36|2x1|4|.4|#74727c #2a2226|Fingermerket er blitt til fem. Det er hånda til noen du kjenner.
toelyr|Lyr og lyr|lyr|34|2x1|5|.4|#7a7540 #d2c67a|To like fisk, vokst sammen på midten. Den ene er speilvendt og litt bedre utført.
favnlange|Favnlange|lange|70|4x1|7|.4|#5e5546 #ded2b2|Nøyaktig en favn. Den strakte ut noe som lignet armer for å vise det.
laasbrosme|Låst brosme|brosme|48|2x1|5|.4|#6a4e2e #c49a3a|Ansiktet er ei stengt dør. Nå har døra nøkkelhull.
rutesild|Rutesild|sild|14|1x1|1|.5|#3a566c #e8eef0|Skjellene danner et rutenett. Hver tiende rute er tom.
kursmakrell|Kursmakrell|makrell|24|1x1|3|.5|#23584f #d8b04a|Strekene på ryggen peker mot nord uansett hvordan du snur den. Den snur seg selv om du venter.
passerflyndre|Passerflyndre|rodspette|32|1x1|3|.5|#5a452c #d9e0dc|Prikkene står i fullkomne sirkler. I midten av hver er det et lite stikk.
brevflyndre|Brevflyndre|smorflyndre|40|1x1|2|.4|#d8caa8 #2b2a33|Buken er dekket av skrift. «Kjære deg», begynner den. Den begynner bare.
kartkveite|Kartkveite|kveite|380|3x3|9|.3|#3b4238 #d6e2cc|Undersida viser et kystkart. Du kjenner igjen øyene. Det er tegnet inn en til.
vaterkveite|Vaterkveite|blakveite|135|2x2|6|.4|#2b3038 #9fd0c0|Ligger alltid vannrett, også når du holder den etter halen.
kapittelbit|Tannrekka|steinbit|56|2x1|7|.4|#4a565c #efe9d8|Tennene er nummerert. Nummer fjorten mangler. Tunga di finner hullet i din egen munn.
okularuer|Okularuer|uer|64|1x1|4|.4|#b03018 #e0d090|Øynene kan stilles inn. Den stiller inn på deg.
fyrflabb|Fyrflabb|breiflabb|150|2x2|7|.35|#3f342a #ffe08a|Lykta på panna blinker fire ganger, og så en gang til.
faderkjeks|Faderkjeks|rognkjeks|38|1x1|3|.4|#4d6a70 #c86a5a|Den har egg i kjeften. Hvert egg har et lite, ferdig ansikt. Det er hans.
urgylt|Urgylt|berggylt|36|1x1|4|.4|#2f6a48 #d8b84a|Tikker. Åse nekter å ha den i huset.
ordknurr|Ordknurr|knurr|30|1x1|2|.4|#7a3e36 #e4ccc0|Den lager lyd når du tar den opp. Du lyttet etter ord.
hjemlaks|Hjemlaks|laks|150|2x1|8|.3|#4a6478 #f0e6da|Den har merke fra elva hjemme hos dere. Den elva ble lagt i rør i 1909.
snoraal|Snorål|aal|60|3x1|5|.4|#14140f #f4f0dc|Svart og hvit i jevne felt, som ei målesnor. Den har ingen hale. Den har en ende til.
retthaa|Retthå|pigghaa|46|2x1|5|.4|#4e565a #e2e6e6|Bare rette vinkler. Det er vondt å se på den svinge.
eldstekjerring|Eldstekjerringa|haakjerring|420|4x2|10|.25|#3a3836 #a09a8c|Det er skåret streker i huden, én for hvert år. De eldste er eldre enn kniver.
teppeskate|Kartrulla|skate|210|3x2|8|.3|#4a4036 #e2d6ba|Vingene ruller seg ut og blir ikke ferdige.
tellekrabbe|Tellekrabbe|taskekrabbe|44|1x1|3|.45|#8a3e20 #f0e0c0|Ti bein. Så elleve. Den venter til du har sett det før den lager det tolvte.
rettkreps|Vinkelhummer|hummer|140|1x1|4|.3|#152640 #c8c0a0|Klørne er et skyvelær. Det passer til håndleddet ditt.
nulltrollkrabbe|Tom trollkrabbe|trollkrabbe|110|2x2|2|.35|#a03a26 #17100e|Bare skallet. Det går videre likevel, med stor plikt.
blekkakkar|Blekkakkar|akkar|52|1x1|5|.4|#1c1420 #d0c0d0|Blekket størkner i setninger. Den er i gang med å rette på noe.
kjennemus|Kjennemus|havmus|66|2x1|4|.4|#6e6474 #f0e8f0|Ansiktet er blitt mye likere et ansikt. Den har øvd.
sistelest|Sisteslest|skolest|58|2x1|3|.4|#484246 #b8b0b4|Halen smalner av i det uendelige. Du har ennå ikke funnet slutten på den.
varselkonge|Målebåndskongen|sildekonge|700|5x1|10|.4|#dfe4e6 #d02a22|Elleve meter. Nøyaktig. Den legger seg pent langs rekka og venter på å bli lest av."""
fish=[]; base={}
sz=lambda s:[int(v) for v in s.split("x")]
for l in F.split("\n"):
    i,n,la,z,t,p,kg,s,st,r,c,sh,d=l.split("|"); c=c.split()
    f=dict(id=i,name=n,latin=la,zone=z.split(),time=t,price=int(p),kg=[float(v) for v in kg.split("-")],size=sz(s),strength=int(st),rarity=float(r),color=c[0],color2=c[1],shape=sh,desc=d,aberration_of=None); base[i]=f; fish.append(f)
for l in A.split("\n"):
    i,n,o,p,s,st,r,c,d=l.split("|"); c=c.split(); b=base[o]
    fish.append(dict(id=i,name=n,latin=b["latin"]+" mensurata",zone=b["zone"],time=b["time"],price=int(p),kg=b["kg"],size=sz(s),strength=int(st),rarity=float(r),color=c[0],color2=c[1],shape=b["shape"],desc=d,aberration_of=o))
save("fish",fish)
def IT(id,name,kind,price,size,desc,use=None):
    d=dict(id=id,name=name,kind=kind,price=price,size=sz(size),desc=desc)
    if use: d["use"]=eff(use)
    return d
save("items",[
IT("signes_brev","Signes brev","quest",0,"1x1","«Kjære deg. Det er førti favner under kjølen i dag.» Blekket smitter fortsatt av."),
IT("handlodd","Signes handlodd","quest",0,"1x1","Et blylodd på ei snor. Snora er tørr, uansett hvor nylig den har vært i sjøen."),
IT("lampeolje","Lampeolje til Sørskjeret","quest",0,"1x1","Tre liter. Halvard sa ikke tallet. Han viste med hendene."),
IT("kistenokkel","Kistenøkkel","quest",0,"1x1","Passer til kista i kahytten på Terna."),
IT("iskjellernokkel","Nøkkel til iskjelleren","quest",0,"1x1","Så kald at den kjennes våt."),
IT("register","Registeret over gjenfunne","quest",0,"1x2","Navn, lengde, vekt, arr. Til slutt en rubrikk: «Avvik»."),
IT("klokkeknebel","Knebelen fra kirkeklokka","quest",0,"1x2","Støpt i 1613. Noe har tygd på den, forsiktig, som på ei skje."),
IT("nils_hefte","Nils sitt regnehefte","quest",0,"1x1","Først epler. Så båter. Så bare tall, nedover."),
IT("radioror","Radiorør","quest",0,"1x1","Glasset er varmt. Det er ikke koblet til noe."),
IT("signes_dagbok","Signes loggbok","quest",0,"1x1","Permen er merket D/S «Fremad», 1911."),
IT("karthallnokkel","Petras nøkkel","quest",0,"1x1","Messing. Filt for hånd om natta."),
IT("brevutkast","Bunke med brevutkast","quest",0,"1x2","«Kjære de.» «Kjære dæg.» «Kjære deg.»"),
IT("sjokartet","Det hele kartet","quest",0,"2x2","Alt er med. Bare ett felt er blankt."),
IT("postsekk","Postsekk","quest",0,"1x2","Ellen sier du ikke skal lese brevene som er adressert til deg."),
IT("fiolinstreng","Felestreng","quest",0,"1x1","Av tarm. Fra hva, står ikke på pakka."),
IT("falcks_foto","Bildet av Falcks sønn","quest",0,"1x1","En gutt ved siden av en målestokk. 132 cm, står det på baksida."),
IT("gudruns_tavle","Gudruns gamle tavle","quest",0,"1x1","«IKKE SVAR DEN», med store bokstaver."),
IT("dukke","Tredukke","quest",0,"1x1","Skåret av Anton før han druknet. Hendene er feil. De er fine likevel."),
IT("tomfering_aare","Åre fra den tomme færingen","quest",0,"1x2","Håndtaket er varmt av hender."),
IT("pusset_stovel","Pusset støvel","quest",0,"1x1","Høyre fot. Den er like tung som om den var full."),
IT("blaaskjellpram","Leirfigur","quest",0,"1x1","En liten mann av leire. Nøyaktig i målestokk 1:10. Av hvem, ser du etter hvert."),
IT("planke","Eikeplanke","material",25,"2x1","Tørr, rett og uten kvist. Sjelden vare i et land uten trær."),
IT("skrapjern","Skrapjern","material",18,"1x1","Var noe en gang. Kan bli noe igjen, i motsetning til de fleste."),
IT("messing","Messingdeler","material",45,"1x1","Fra instrumenter som ikke lenger ville stemme."),
IT("seilduk","Seilduk","material",22,"1x1","Bøtt av noen med pene sting."),
IT("kobbertraad","Kobbertråd","material",35,"1x1","Nynner svakt ved nordavind."),
IT("linse","Fresnellinse","material",120,"1x1","Samler lys. Samler også andre ting, hvis du glemmer å dekke den til."),
IT("hvalbein","Hvalbein","material",40,"2x1","Lett, seigt og til å sørge over."),
IT("dypblyet","Dypbly","material",90,"1x1","Bly som har vært under tusen favner. Det veier litt mer hver dag."),
IT("ambra","Ambra","relic",240,"1x1","Lukter hav, hest og penger."),
IT("lommeur","Stanset lommeur","relic",70,"1x1","Stanset på det klokkeslettet du fant det."),
IT("solvskilling","Sølvskilling fra 1734","relic",60,"1x1","Kongen på forsida har lukkede øyne. Det hadde han ikke i går."),
IT("tinnknapp","Uniformsknapp","relic",20,"1x1","Fra D/S «Fremad». De ble laget sytti av dem. Du er ikke den første som har funnet nitti."),
IT("skipsklokke","Liten skipsklokke","relic",110,"1x1","Slår ett slag når du ikke ser på den."),
IT("sekstant","Bøyd sekstant","relic",140,"1x1","Viser riktig, men for et annet sted."),
IT("glasskule","Garnkule med noe i","relic",80,"1x1","Grønt glass. Inni er det vær."),
IT("blyfigur","Blyfigur","relic",95,"1x1","En båt med en person i. Den er av deg. Støpt for lenge siden."),
IT("kompass_syd","Kompass uten nord","relic",130,"1x1","Har alle de andre retningene, og noen til."),
IT("kaffe","Kokekaffe","consumable",12,"1x1","Svart som marbakken, men den har en bunn.","forstand:12"),
IT("lefse","Lefse med smør og sukker","consumable",10,"1x1","Det finnes ingen ondskap som er dypere enn ei god lefse.","forstand:10"),
IT("brennevin","Heimbrent","consumable",22,"1x1","Demper både det ene og det andre. Hodet betaler i morgen.","forstand:25;timer:2"),
IT("bek","Bek og drev","consumable",25,"1x1","Tetter det meste. Gjelder båter.","skrog:30"),
IT("reparasjonssett","Båtsmannskiste","consumable",60,"2x1","Alt du trenger for å holde havet på utsida.","skrog:70"),
IT("talglys","Vigslet talglys","consumable",30,"1x1","Elias har velsignet det. Gudrun har kontrollert.","forstand:30"),
IT("tarete","Tarete","consumable",15,"1x1","Smaker som å bli tilgitt av ei fjære.","forstand:16"),
IT("sovedraaper","Doktor Winges dråper","consumable",28,"1x1","Ti dråper. Ikke tell dem høyt.","forstand:40;timer:4"),
])
def U(id,name,slot,tier,price,val,desc,**m): return dict(id=id,name=name,slot=slot,tier=tier,price=price,materials=m,value=val,desc=desc)
save("upgrades",[
U("motor_1","Semidiesel, én sylinder","engine",1,120,8,"Dunker så jevnt at folk går i takt med den.",skrapjern=2),
U("motor_2","Semidiesel, to sylindere","engine",2,380,10.5,"Dobbelt så mye å skjenne på.",skrapjern=3,messing=2),
U("motor_3","Råoljemotor fra «Fremad»","engine",3,900,13,"Den gikk da de fant den. Under vann.",messing=4,kobbertraad=2),
U("motor_4","Kompaniets stille motor","engine",4,1500,16,"Lager ingen lyd. Etter en stund savner du lyden.",messing=5,dypblyet=1),
U("skrog_1","Ny hud i baugen","hull",1,100,130,"Jørn spikrer og ber, i den rekkefølgen.",planke=2),
U("skrog_2","Doble bord","hull",2,340,170,"To båter i én. Ingen av dem vil synke.",planke=4,seilduk=1),
U("skrog_3","Ishud av jern","hull",3,820,220,"Laget for is. Virker mot det meste med kanter.",planke=4,skrapjern=5),
U("skrog_4","Spant av hvalbein","hull",4,1400,280,"Skroget gir etter, som om det puster.",hvalbein=4,skrapjern=4),
U("snore_1","Juksa med svivel","rod",1,90,4,"For kyst og sokkel. Ei ærlig snor.",messing=1),
U("snore_2","Dorg og hampeline","rod",2,300,6,"Når ned til der lyset gir opp.",messing=2,seilduk=1),
U("snore_3","Djupvinsj","rod",3,850,8,"Stålvaier. Holder lenger enn du gjør.",skrapjern=4,messing=3),
U("snore_4","Marbakkesnora","rod",4,1500,10,"Spleiset av Signe. Du vet ikke hvor lang den er. La det være sånn.",kobbertraad=3,dypblyet=1),
U("lykt_1","Karbidlykt","light",1,80,45,"Hvitt lys og litt eksplosjonsfare.",messing=1),
U("lykt_2","Baugskinner","light",2,280,70,"Så sterkt at skjærene ser bort.",messing=2,kobbertraad=1),
U("lykt_3","Fyrlinse i miniatyr","light",3,760,100,"Halvards gamle reservelinse. Den blinker aldri én gang for mye.",linse=1,messing=2),
U("lykt_4","Taralykta","light",4,1250,130,"Brenner uten å måles i lys. Tingene der ute liker den ikke.",linse=2,kobbertraad=3),
U("rom_1","Større kasser","hold",1,110,30,"Plass til mer fisk og mindre bein.",planke=2),
U("rom_2","Utvidet lasterom","hold",2,360,42,"Jørn fant plass der det ikke var noen. Han vil ikke snakke om det.",planke=4,skrapjern=1),
U("rom_3","Lasterom med is","hold",3,880,56,"Isen er fra Skjelvøya. Sjekk den før du legger fisk i.",planke=5,skrapjern=3),
U("rom_4","Rommet under rommet","hold",4,1400,72,"Det er større enn båten. Ikke mål det.",planke=6,hvalbein=2),
U("lodd_1","Snorlodd med talg","sonar",1,70,40,"Talgen tar med seg litt av bunnen opp. Bunnen tar med seg litt av talgen ned.",skrapjern=1),
U("lodd_2","Loddmaskin","sonar",2,320,80,"Messingtrommel med telleverk. Dekk til telleverket.",messing=2,kobbertraad=1),
U("lodd_3","Ekkolodd, prøvemodell","sonar",3,980,140,"Sender en lyd og venter på svar. Du får alltid svar.",messing=3,kobbertraad=3),
U("lodd_4","Lyttelodd","sonar",4,1400,220,"Sender ikke noe. Hører bare etter. Petra mener det er høfligst.",kobbertraad=4,dypblyet=1),
])
print(len(fish),"fisk")
