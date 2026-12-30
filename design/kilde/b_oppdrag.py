from lib import *
Q=[]
def quest(id,title,typ,giver,summary,stages,reward=""):
    # steg: (tekst, vilkår, markør "npc:x", virkninger når steget er ferdig)
    st=[]
    for i,s in enumerate(stages):
        t,c,m,*e=s; d=dict(id=f"s{i+1}",text=t,done_if=cond(c),next=f"s{i+2}" if i+1<len(stages) else None)
        if m: a,b=m.split(":"); d["marker"]={a:b}
        if e: d["do"]=eff(e[0])
        st.append(d)
    Q.append(dict(id=id,title=title,type=typ,giver=giver,summary=summary,stages=st,reward=eff(reward)))
M=lambda *a,**k: quest(a[0],a[1],"main",*a[2:],**k)
S=lambda *a,**k: quest(a[0],a[1],"side",*a[2:],**k)
# --- KAPITTEL 1: Vardholmen
M("m01","Brevet","magda","Signe skrev at du skulle komme. Noen i Vardhamna må vite hvor hun er.",[
 ("Spør på Torvik Landhandel etter Signe.","flag:m01_magda","npc:magda"),
 ("Magda sier Signes båt ligger på slippen. Snakk med Jørn Sletta.","flag:terna_faatt","npc:jorn"),
 ("Ta Terna ut og fisk. Et par sei, torsk, hyse, hvitting, sild eller makrell holder.","(has:sei*2|has:torsk*2|has:hyse*2|has:hvitting*2|has:sild*2|has:makrell*2|has:lyr*2|has:brisling*2)","island:vardholmen"),
 ("Vis Magda fangsten før det blir mørkt.","flag:m01_levert","npc:magda")],"kr:40;give:kaffe*2;q:m02.s1")
M("m02","Ikke si tallet","halvard","Fyrvokter Halvard Brekke kjente Signe. Han kjenner også reglene her ute.",[
 ("Gå opp til fyret på nordsida av Vardholmen og snakk med Halvard.","flag:m02_halvard","npc:halvard"),
 ("Fyll olje på lykta på Sørskjeret. Halvard ba deg være ferdig før natta. Han så ikke ut som han trodde på det.","seen:sorskjer_lykt","poi:sorskjer_lykt"),
 ("Fortell Halvard om snora som kom opp av havet.","flag:m02_ferdig","npc:halvard")],"kr:60;note:n_regler;give:lefse*2;q:m03.s1")
M("m03","Tre kryss på kartet","agent","En velkledd mann på kaia betaler godt for tre dybdemålinger. Det er tre målinger for mye, spør du folk her.",[
 ("Snakk med mannen fra Dybdekompaniet på kaia i Vardhamna.","flag:m03_tatt","npc:agent"),
 ("Mål dybden ved Hestebåen, vest for Vardholmen.","seen:lodd_a","poi:lodd_a"),
 ("Mål dybden i Lomsrenna, øst for Vardholmen.","seen:lodd_b","poi:lodd_b"),
 ("Mål dybden ved det tredje krysset, nord for fyret.","seen:lodd_c","poi:lodd_c"),
 ("Gi tallene til utsendingen. Hvilke tall er din sak.","(flag:tall_ekte|flag:tall_falske)","npc:agent")],"q:m04.s1")
M("m04","Femten års støv","halvard","Signes bu har vært låst siden 1911. Trappa er nyfeid.",[
 ("Spør Halvard om nøkkelen til Signes bu.","flag:m04_nokkel","npc:halvard"),
 ("Åpne kista i Signes bu, vest på Vardholmen.","seen:signes_kiste","poi:signes_kiste"),
 ("Vis Halvard kartet som tegner seg selv.","flag:m04_ferdig","npc:halvard")],"forstand:-5;note:n_kart;q:m05.s1")
# --- KAPITTEL 2: Skjelvøya
M("m05","Hva Anton veier","alma","Nederst på kartet sto det med fersk skrift: «Spør legen på Skjelvøya hva Anton veier.»",[
 ("Finn legen på Skjelvøya.","flag:m05_alma","npc:alma"),
 ("Snakk med Berit Solhaug om mannen hennes, som druknet i 1919.","flag:m05_berit","npc:berit"),
 ("Snakk med Anton Solhaug, som druknet i 1919.","flag:m05_anton","npc:anton"),
 ("Se hva Anton gjør på hvalplanet.","seen:hvalplanet","poi:hvalplanet"),
 ("Fortell doktor Winge hva du så.","flag:m05_ferdig","npc:alma")],"kr:80;note:n_journal;q:m06.s1")
M("m06","Nesten","berit","Mål mannen, og du får mannen. Nesten. Noen må avgjøre hva nesten er verdt.",[
 ("Bestem hva som skal skje med Anton. Snakk med ham eller Berit.","(flag:anton_borte|flag:anton_blir)","npc:berit")],"q:m07.s1")
M("m07","Alltid like mange i boksen","rustad","Doktor Winge tror svaret ligger på is. Disponent Rustad har nøkkelen til kjelleren.",[
 ("Be disponent Rustad om å få se iskjelleren.","flag:m07_rustad","npc:rustad"),
 ("Rustad vil ha tre fisk fra sokkelen først: ei lange, en brosme og en uer. Langa drar hardt, så et bedre snøre fra Jørn hjelper.","flag:m07_levert","npc:rustad"),
 ("Gå ned i iskjelleren på Skjelvøya.","seen:iskjeller","poi:iskjeller"),
 ("Vis registeret til doktor Winge.","flag:m07_ferdig","npc:alma")],"kr:120;give:sovedraaper;q:m08.s1")
# --- KAPITTEL 3: Klokkarøya
M("m08","En for mye","elias","I registeret står det «ref. Thorsen, Klokkarøya» ved hver fjerde drukning. Presten har skrevet under for de døde.",[
 ("Snakk med sokneprest Elias Thorsen på Klokkarøya.","flag:m08_elias","npc:elias"),
 ("Klokker Gudrun Moe teller ikke kirkegjengerne. Spør henne hvorfor.","flag:m08_gudrun","npc:gudrun"),
 ("Se på den lange grava ytterst på kirkegården.","seen:lang_grav","poi:lang_grav"),
 ("Be presten forklare grava.","flag:m08_ferdig","npc:elias")],"q:m09.s1")
M("m09","Klokka under vann","gudrun","Kirkeklokka sank i 1734. Den ringer til gudstjeneste ennå, og noen møter opp.",[
 ("Hent opp knebelen fra klokka i Klokkegropa, vest for Klokkarøya.","seen:klokkegropa","poi:klokkegropa"),
 ("Gi knebelen til Gudrun, som vil gjemme den, eller til Elias, som vil henge den opp.","(flag:knebel_gudrun|flag:knebel_elias)","harbor:klokkarhamna")],"kr:90;give:talglys;q:m10.s1")
M("m10","Nattverd","elias","Det holdes gudstjeneste i natt. Dørene står åpne mot sjøen.",[
 ("Kom til Elias i kirka når det er natt.","flag:m10_valgt","npc:elias"),
 ("Snakk med Gudrun før du reiser.","flag:m10_ferdig","npc:gudrun")],"note:n_nattverd;q:m11.s1")
# --- KAPITTEL 4: Taraværet
M("m11","De talløse","aase","Gudrun skrev én setning på tavla: «På Taraværet har det aldri hentet noen. Spør hvorfor.»",[
 ("Finn den eldste på Taraværet.","flag:m11_aase","npc:aase"),
 ("Lær av Sanna hva ei méd-vise er.","flag:m11_sanna","npc:sanna"),
 ("Følg visa: «Der havet har vegger og taket er gull.»","seen:med_gull","poi:med_gull"),
 ("Følg visa: «Der huset har sunket, men lyset står på.»","seen:med_hus","poi:med_hus"),
 ("Fortell Mor Åse hvor du har vært, uten å bruke et eneste tall.","flag:m11_ferdig","npc:aase")],"give:tarete*2;note:n_med;q:m12.s1")
M("m12","Telegram fra Vardhamna","ellen","Ellen Kvam har seilt hele natta for å finne deg. Hun gjør ikke slikt for et brev.",[
 ("Reis tilbake til Vardhamna og snakk med Ellen.","flag:m12_ellen","npc:ellen"),
 ("Snakk med Magda.","flag:m12_magda","npc:magda")],"q:m13.s1")
M("m13","Nils teller ned","magda","Nils telte båter hver kveld. I går begynte noen å telle tilbake.",[
 ("Let etter spor etter Nils ved Minnesteinen på Vardholmen.","seen:nils_spor","poi:nils_spor"),
 ("Regneheftet peker mot Passergrunnen, langt nord i øst. Finn Nils.","(flag:nils_rett|flag:nils_feil)","npc:to_nilser"),
 ("Ta med Nils hjem til Magda.","flag:nils_hjemme","npc:magda")],"kr:150;q:m14.s1")
# --- KAPITTEL 5: Villskjera
M("m14","Skipet som ble talt","krogh","På ryggen av regneheftet: «D/S Fremad, 1911. 70 mann ut. 70 mann inn. 70 mann inn. 70 mann inn.»",[
 ("Finn vrakplukkeren Reidar Krogh på Villskjera.","flag:m14_krogh","npc:krogh"),
 ("Undersøk vraket av D/S «Fremad», nord for Villskjera.","seen:fremad","poi:fremad"),
 ("Fortell Krogh hvor mange køyer du så.","flag:m14_ferdig","npc:krogh")],"kr:130;q:m15.s1")
M("m15","Død manns signal","olsen","Noen sender morse fra ei telegrafstue uten tak, uten strøm og uten folk.",[
 ("Gå til telegrafstua vest på Villskjera.","flag:m15_olsen","npc:olsen"),
 ("Finn et radiorør i Rekka, vrakene sørøst for Villskjera.","seen:rekka","poi:rekka"),
 ("Sett røret i apparatet hos Olsen.","flag:m15_ror","npc:olsen"),
 ("Finn skapet fra «Fremad» som går rundt i Svelget.","seen:svelget","poi:svelget"),
 ("Vis Signes loggbok til Halvard på Vardholmen.","flag:m15_ferdig","npc:halvard")],"forstand:-10;q:m16.s1")
M("m16","Speilbåten","krogh","Krogh vet vegen til Nullholmen. Det gjør båten som har fulgt etter deg også.",[
 ("Be Krogh om vegen til Nullholmen.","flag:m16_krogh","npc:krogh"),
 ("Møt det som følger etter deg, ved Kompassrosa om natta.","seen:kompassrosa","poi:kompassrosa")],"give:bek*2;q:m17.s1")
# --- KAPITTEL 6: Nullholmen
M("m17","Nullpunktet","falck","Dybdekompaniet har ventet på deg. De har til og med dekket på.",[
 ("Møt kaptein Aksel Falck på Nullholmen.","flag:m17_falck","npc:falck"),
 ("Snakk med målemannen de kaller Nummer Ni.","flag:m17_ni","npc:nummer_ni"),
 ("Ingeniør Lund ga deg en lapp med hånda skjelvende. Finn henne.","flag:m17_petra","npc:petra")],"q:m18.s1")
M("m18","Det blanke feltet","petra","Alt i Nattværet er målt, unntatt ett punkt. Petra vet hvor kartet henger.",[
 ("Skaff Petra to messingdeler og en kobbertråd, så lager hun en nøkkel.","flag:m18_nokkel","npc:petra"),
 ("Gå inn i Karthallen.","seen:karthallen","poi:karthallen"),
 ("Åpne døra innerst i Karthallen.","seen:brevrommet","poi:brevrommet"),
 ("Konfronter Falck.","(flag:falck_vendt|flag:falck_fiende)","npc:falck")],"q:m19.s1")
# --- KAPITTEL 7: Marbakken
M("m19","Marbakken","halvard","Signe er der nede, eller noe som har øvd på å være henne. Det finnes ett sted igjen uten tall.",[
 ("Snakk med Halvard en siste gang.","flag:m19_halvard","npc:halvard"),
 ("Seil til Kanten, nord for Nullholmen.","seen:kanten","poi:kanten"),
 ("Seil inn i Det blanke feltet.","seen:blanke_felt","poi:blanke_felt")],"")
# --- SIDEOPPDRAG
S("s01","Postrunden","ellen","Ellen har for mange brev og for få armer.",[
 ("Lever brev til Berit på Skjelvøya.","flag:post_berit","npc:berit"),
 ("Lever brev til Gudrun på Klokkarøya.","flag:post_gudrun","npc:gudrun"),
 ("Lever brev til Mor Åse på Taraværet.","flag:post_aase","npc:aase"),
 ("Kom tilbake til Ellen med tom sekk.","flag:s01_ferdig","npc:ellen")],"kr:180;give:kaffe*3")
S("s02","Signes konto","magda","Signe skylder 400 kroner i landhandelen. Renta er av det menneskelige slaget.",[
 ("Betal Signes gjeld hos Magda: 400 kr.","flag:s02_ferdig","npc:magda")],"give:sekstant;note:n_konto")
S("s03","Hummer til begravelsen","magda","Det skal begraves en mann. Han har bedt om hummer.",[
 ("Skaff to hummer til Magda. De tas på kysten om natta.","flag:s03_ferdig","npc:magda")],"kr:160;give:lefse*3")
S("s04","Tørt trevirke","jorn","Jørn trenger tre eikeplanker og ingen spørsmål.",[
 ("Skaff Jørn tre eikeplanker.","flag:s04_ferdig","npc:jorn")],"kr:140;give:reparasjonssett")
S("s05","Nils vil se en ulke","nils","Nils samler på stygge fisk. Han mangler den styggeste.",[
 ("Fang en ulke i fjæra eller på kysten, og vis den til Nils.","flag:s05_ulke","npc:nils"),
 ("Nå vil Nils se en knurr, for han har hørt at den kan snakke. Den tas på kysten og sokkelen.","flag:s05_ferdig","npc:nils")],"give:glasskule")
S("s06","Reservelinsa","halvard","Fyrlinsa har fått en sprekk. Halvard vil ikke at den femte blinken skal få hjelp.",[
 ("Finn ei fresnellinse. Blindfyret utenfor Villskjera hadde ei.","flag:s06_ferdig","npc:halvard")],"kr:200;give:talglys*2")
S("s07","Fiskedoktoren","alma","Doktor Winge vil studere fisk som har begynt å stemme for godt.",[
 ("Skaff doktor Winge en gradert sei. Den går blant annen sei på kysten og sokkelen.","flag:s07_a","npc:alma"),
 ("Skaff doktor Winge en talltorsk. Den går blant annen torsk på kysten og sokkelen.","flag:s07_b","npc:alma"),
 ("Skaff doktor Winge ei passerflyndre. Let i fjæra og på kysten om dagen.","flag:s07_ferdig","npc:alma")],"kr:220;note:n_fiskedoktor;give:sovedraaper*2")
S("s08","Djupe prøver","alma","Tallene i fiskene fortsetter nedover. Doktor Winge må vite hvor de begynner.",[
 ("Skaff doktor Winge en okularuer fra sokkelen eller djupet.","flag:s08_a","npc:alma"),
 ("Skaff doktor Winge ei kjennemus fra djupet.","flag:s08_ferdig","npc:alma")],"kr:380;give:dypblyet;note:n_kjennemus")
S("s09","Ekstra prima","rustad","Rustad mangler råstoff til jubileumsboksen. Han vil ikke si hva jubileet gjelder.",[
 ("Lever fire brosmer fra sokkelen eller djupet til Rustad.","flag:s09_ferdig","npc:rustad")],"kr:170;note:n_boks")
S("s10","Dukka","berit","Anton skar ei dukke før han druknet. Berit husker hendene på den bedre enn hendene hans.",[
 ("Finn tredukka på Ternebåen, øst for Vardholmen.","has:dukke","poi:ternebaaen"),
 ("Gi dukka til Berit.","flag:s10_ferdig","npc:berit")],"kr:60;give:ambra")
S("s11","Elleve meter","elias","Den lange grava er tom. Presten vet hva som skal ligge der, og det er ikke noe menneske.",[
 ("Fang en sildekonge om natta der det er aller djupest, og gi den til Elias. En målebåndskonge duger også. Du trenger Djupvinsj eller sterkere snøre.","flag:s11_ferdig","npc:elias")],"kr:700;give:kompass_syd")
S("s12","Olje til de døde","elias","Lysene på kirkegården går på håkjerringtran. De døde liker ikke parafin.",[
 ("Skaff Elias ei håkjerring fra djupet. Du trenger Djupvinsj eller sterkere snøre.","flag:s12_ferdig","npc:elias")],"kr:320;give:talglys*2")
S("s13","Tavla i vika","gudrun","Gudrun mistet ei tavle på sjøen. Noen har svart på den.",[
 ("Finn Gudruns gamle tavle i Dødmannsvika, på Klokkarøya.","has:gudruns_tavle","poi:dodmannsvika"),
 ("Gi tavla til Gudrun.","flag:s13_ferdig","npc:gudrun")],"kr:110;give:lefse*2")
S("s14","Luft til Iver","iver","Dykkerslangen til Iver har hull. Det har vært noen andre i den andre enden.",[
 ("Skaff Iver to kobbertråder og to seilduker.","flag:s14_ferdig","npc:iver")],"kr:160;give:messing*2")
S("s15","Hele bordet","aase","Det er fest på Taraværet. Åse sier hvem som kommer: alle.",[
 ("Skaff Mor Åse to berggylter. De tas på grunna om dagen.","flag:s15_a","npc:aase"),
 ("Skaff Mor Åse tre kamskjell og to taskekrabber. Skjellene tas på grunna om dagen, krabbene ved land om natta.","flag:s15_ferdig","npc:aase")],"forstand:40;kr:150;give:tarete*3")
S("s16","Strengen som mangler","sanna","Fela til Sanna har stått uten kvint siden i fjor. Noen spiller den om natta likevel.",[
 ("Let etter en felestreng på Hvalgrava, sørvest.","has:fiolinstreng","poi:hvalribbein"),
 ("Gi strengen til Sanna.","flag:s16_ferdig","npc:sanna")],"kr:120;forstand:20")
S("s17","Kroghs museum","krogh","Krogh samler på ting som har stanset.",[
 ("Skaff Krogh et stanset lommeur, ei liten skipsklokke og en bøyd sekstant.","flag:s17_ferdig","npc:krogh")],"kr:450;give:dypblyet")
S("s18","Lytteposten","petra","Petra vil høre hva djupet sier når ingen spør.",[
 ("Ligg stille over Håkjerringdjupet, vest i havet.","seen:lytt_a","poi:lytt_a"),
 ("Ligg stille over Tomrommet, sør i havet.","seen:lytt_b","poi:lytt_b"),
 ("Fortell Petra hva du hørte.","flag:s18_ferdig","npc:petra")],"kr:260;give:kobbertraad*2")
S("s19","Navnet til Nummer Ni","nummer_ni","Han husker målene sine på en brøkdel. Navnet står det bare strek ved.",[
 ("Finn mannskapslista på Midtbåen, midt i leia.","seen:midtbaaen","poi:midtbaaen"),
 ("Si navnet hans høyt.","flag:s19_ferdig","npc:nummer_ni")],"kr:100;forstand:15;give:messing*3")
S("s20","Den tomme færingen","halvard","En færing driver mot strømmen sør for Vardholmen. Årene går.",[
 ("Finn den tomme færingen, sør i havet.","seen:tomfaering","poi:tomfaering"),
 ("Vis åra til Halvard.","flag:s20_ferdig","npc:halvard")],"kr:90;give:blyfigur")
S("s21","Tolv par støvler","gudrun","Støvlene i Dødmannsvika er alltid pusset. Gudrun vil vite hvem som pusser.",[
 ("Ta med en støvel fra Dødmannsvika til Gudrun.","flag:s21_ferdig","npc:gudrun")],"kr:80;give:solvskilling")
S("s22","Lys til Lyktekona","lykt","Hun kjøper lys. Hun betaler med ting som er blitt lyst på.",[
 ("Gi Lyktekona fem lysprikkfisk. De tas i djupet om natta.","flag:s22_ferdig","npc:lykt")],"give:linse;kr:80")
S("s23","Den største","jorn","Jørn har løyet om ei makrellstørje i tjue år. Han vil gjerne slutte.",[
 ("Fang ei makrellstørje, så Jørn slipper å lyve. Den jager på kysten og sokkelen om dagen, og du trenger Djupvinsj eller sterkere snøre.","flag:s23_ferdig","npc:jorn")],"kr:550;give:reparasjonssett*2")
S("s24","Méd-visa","sanna","Visa har sju vers, sier Sanna, og ser skamfull ut etterpå. Folk på øyene har ett hver.",[
 ("Finn tre vers. Spør dem som har bodd her lenge.","flag:tre_vers","npc:sanna"),
 ("Finn seks vers i alt.","flag:seks_vers","npc:sanna"),
 ("Finn det siste verset på øya som ikke er på kartet, lengst nordvest.","flag:alle_vers","island:umaloya"),
 ("Snakk med den som bor på Umåløya.","flag:signe_mott","npc:signe")],"forstand:50;note:n_vise")
# Fisk som trengs i hvert steg. Motoren gjør den vanligere jo flere kast du bommer (Game.quest_fish).
FISK={"m07.s2":dict(lange=1,brosme=1,uer=1),"s03.s1":dict(hummer=2),"s05.s1":dict(ulke=1),"s05.s2":dict(knurr=1),"s07.s1":dict(gradsei=1),
 "s07.s2":dict(talltorsk=1),"s07.s3":dict(passerflyndre=1),"s08.s1":dict(okularuer=1),"s08.s2":dict(kjennemus=1),"s09.s1":dict(brosme=4),
 "s11.s1":dict(sildekonge=1),"s12.s1":dict(haakjerring=1),"s15.s1":dict(berggylt=2),"s15.s2":dict(hakskjell=3,taskekrabbe=2),"s22.s1":dict(lysprikk=5),"s23.s1":dict(storje=1)}
for q in Q:
    for s in q["stages"]:
        f=FISK.pop(q["id"]+"."+s["id"],None)
        if f: s["fish"]=f
assert not FISK
save("quests",Q)
json.dump(Q,open("/tmp/q.json","w"))
# --- STEDER
PO=[]
def P(id,typ,name,where,text,do="",after="",hint="",c=""):
    d=dict(id=id,type=typ,name=name)
    w=where.split()
    if len(w)==3: d.update(island=w[0],angle=int(w[1]),dist=float(w[2]))
    else: d.update(x=int(w[0]),z=int(w[1]))
    d["text"]=text if isinstance(text,list) else [text]
    if c: d["if"]=cond(c)
    if do: d["do"]=eff(do)
    if after: d["after"]=[after]
    if hint: d["hint"]=hint
    PO.append(d)
# historiesteder
P("sorskjer_lykt","lighthouse","Sørskjer lykt","sorskjeret 0 0",["Lykta er tom. Du heller i oljen og tenner veken. Lyset faller utover vannet, og vannet flytter seg litt unna.",
 "Da ser du snora. Den står rett opp av havet ved siden av båten din, stram som ei felestreng, uten noe som holder i den øvre enden.","Så kommer loddet opp. Det kjenner seg langsomt langs skroget på Terna, fra akter til baug. Det stanser ved årefestet. Det kjenner på det to ganger.","Så går det ned igjen. Noen der nede har fått målt det de skulle."],
 "take:lampeolje;forstand:-12;event:loddsnor;note:n_loddsnora","Lykta brenner rolig. Du ser ikke på vannet, og det er nok gjensidig.","Lykta på Sørskjeret er slukket.","flag:m02_halvard")
P("lodd_a","stone","Målepunkt: Hestebåen","-420 560",["Du lar loddet gå. Snora stanser der den skal. Talgen har tatt med seg sand, skjellbiter og et hestehår.","Sytten favner. Et helt vanlig tall. Du skriver det ned og får lyst til å stryke det ut."],"forstand:-3","Sytten favner. Du kan ikke la være å huske det.","Falcks første kryss.","flag:m03_tatt")
P("lodd_b","stone","Målepunkt: Lomsrenna","400 470",["Tjuefire favner. Da du haler inn, er knutene på snora knyttet på nytt. De er penere nå.","Talgen har et avtrykk. Det er av en tommel."],"forstand:-5","Tjuefire favner, og en tommel.","Falcks andre kryss.","flag:m03_tatt")
P("lodd_c","stone","Målepunkt: Uten navn","-60 250",["Førti favner. Du måler en gang til for å være sikker.","Førtien.","Du måler en gang til. Førtitre. Ikke fordi snora sklir. Du kjenner bunnen gå fra deg, høflig, som når noen flytter seg på en benk for å gi plass.","Signe skrev om dette stedet. Hun skrev det for tre uker siden."],"forstand:-10;note:n_trekryss;event:fog","Du har sluttet å måle her. Bunnen har ikke sluttet.","Det tredje krysset. Fiskerne ror utenom.","flag:m03_tatt")
P("signes_kiste","chest","Signes bu","vardholmen 255 0.6",["Bua er tørr og ryddig. Senga er redd opp. På bordet ligger en blyant som er spisset i dag tidlig.","I kista ligger et sjøkart over Nattværet. Det er halvferdig. Mens du ser på det, kommer det til en strek ved Sørskjeret, der du var i går. Så et lite, ryddig dybdetall. Signes sjutall har alltid hatt strek.",
 "Nederst står det med fersk skrift: «Spør legen på Skjelvøya hva Anton veier.»"],"take:kistenokkel;give:handlodd;forstand:-10;note:n_signe_1","Blyanten er spisset igjen.","Signes bu. Noen har feid trappa.","flag:m04_nokkel")
P("hvalplanet","ruin","Hvalplanet","skjelvoya 265 0.7",["Knoklene ligger sortert etter lengde. Midt på planet står Anton Solhaug med ryggen til.","Han legger seg ned ved siden av det første ribbeinet, stivt og rett. Reiser seg. Går til neste. Legger seg igjen. Han leter etter det som er like langt som ham.","Han har gjort dette mange ganger. Det er slitt et mannsformet merke i bakken ved hvert bein."],"forstand:-8;give:hvalbein","Det er tretti merker i bakken. Ett av dem er ditt mål. Du sjekket ikke. Du bare vet det.","Gammel flenseplan. Noen er der om kvelden.")
P("iskjeller","cave","Iskjelleren","skjelvoya 200 0.45",["Isblokkene er stablet pent i to høyder. Mellom dem ligger det frakker, støvler og lommebøker, merket med nummer.","På en pult ligger et register. «Solhaug, Anton. 178 cm. 81 kg. Arr høyre kne. Beskrevet av: hustru. Bestilt: 3. mai. Returnert: 9. mai. Avvik: vet ikke hvorfor han ler.»","Du blar til A. «Aarvik, Signe. 171 cm. 61 kg. Arr venstre hånd. Beskrevet av: seg selv. Returnert: delvis.»"],"take:iskjellernokkel;give:register;forstand:-12;note:n_register","Det er kaldere nå. Noen har lagt fram ei tom kasse med ditt etternavn på.","Tung dør. Kald luft gjennom nøkkelhullet.","flag:m07_levert")
P("lang_grav","grave","Den lange grava","klokkaroya 60 0.62",["Alle gravene her er korte. Det er plass til støvler og litt til. Folk begraver det havet gir tilbake.","Ytterst ligger en som er elleve meter lang. Steinen er blank, bortsett fra ett ord: «RESERVERT».","Jorda er løs. Den er blitt snudd fra undersida."],"forstand:-6","Grava er tolv meter nå. Du telte ikke. Du tok bare noen skritt.","Ei grav for noe som ikke er et menneske.")
P("klokkegropa","well","Klokkegropa","-1160 -560",["Du slipper dreggen, og den får tak med én gang, som om noen rakk den noe.","Opp kommer knebelen fra kirkeklokka. Den er blank av bruk.","Så slår klokka der nede. Uten knebel. Det er ikke lyden av metall. Det er lyden av noen som sier «bong», veldig nøyaktig."],"give:klokkeknebel;forstand:-10;event:calm","Klokka øver fortsatt. Den er blitt flinkere.","Kirkeklokka sank her i 1734.","qa:m09")
P("med_gull","shrine","Gullbotn","1110 360",["Her står taren tett på alle kanter, og sola faller rett ned til bunnen. Havet har vegger, og taket er gull.","Du fant det uten kart. Du kjenner etter, og oppdager at hodet er stille for første gang på mange dager."],"forstand:20","Taket er like gyllent. Du blir litt.","«Der havet har vegger og taket er gull.»","flag:m11_sanna")
P("med_hus","wreck","Den druknede stua","620 700",["Et helt hus står på bunnen, med gardiner. Det lyser i vinduet.","Visa sa at du skal hilse og ikke stanse. Du hilser. Ei hånd bak gardinen hilser tilbake, og lar det være med det."],"give:lommeur;forstand:-4","Det lyser fortsatt. Du hilser. Det er folkeskikk.","«Der huset har sunket, men lyset står på.»","flag:m11_sanna")
P("nils_spor","stone","Minnesteinen","vardholmen 40 0.45",["Navn på dem havet tok. Noen av navnene er hogd bort igjen, fra den dagen de kom hjem.","Ved foten ligger regneheftet til Nils. Første side: epler. Så båter. Så bare tall, nedover, side etter side. De siste er ikke skrevet av et barn.","På siste side er det tegnet en passer, og et skjær langt nord i øst."],"give:nils_hefte;forstand:-6;note:n_nils","Det er hogd inn et nytt navn. Det er bare begynt på: «N».","Steinen med alle navnene.","qa:m13")
P("fremad","wreck","D/S «Fremad»","1180 -800",["Skipet står rett opp og ned på grunna, som om det er lagt til kai. Lanternene brenner.","I mannskapslugaren er det sytti køyer. Bak den er det en lugar til, med sytti køyer. Bak den igjen er det en til. Alle er varme.","I messa er det dekket til én person. Kortet ved tallerkenen har etternavnet ditt."],"give:tinnknapp;forstand:-14;note:n_fremad;event:ghost_ship","Noen har spist opp maten din.","Et målefartøy fra 1911 med lys i lanternene.","flag:m14_krogh")
P("rekka","wreck","Rekka","1290 -250",["Sju vrak på rekke, med det minste først. Noen har ryddet.","I det midterste finner du et radiorør. Glasset er varmt."],"give:radioror;give:skrapjern*3;give:skipsklokke","Det er åtte vrak nå. Det siste er malt som Terna.","Vrak på rekke, sortert etter størrelse.","flag:m15_olsen")
P("svelget","wreck","Svelget","640 -260",["Malstrømmen går rundt feil vei. I midten driver et stålskap, tålmodig, runde etter runde.","Skapet åpner seg før du rører det. Loggboka til Signe er tørr.","«12. november 1911. De vi har beskrevet, kommer tilbake. Nesten. Det mangler alltid det ingen kom på å skrive ned. Jeg vet hvordan jeg kan fikse det. Noen må gå ned og forklare.»","«Jeg har beskrevet meg selv så godt jeg kan. Søskenet mitt vil finne feilene.»"],"give:signes_dagbok;forstand:-12;note:n_signe_2","Skapet går fortsatt rundt. Du ser i hvert fall ikke etter om det er tomt.","Hold deg i ytterkant.","flag:m15_ror")
P("kompassrosa","stone","Kompassrosa","560 -1130",["Trettito skjær i ring. Kompasset snurrer pent hele vegen rundt.","På den andre sida av ringen ligger en båt. Den er lik Terna. Den har en person i oljehyre om bord, og personen løfter hånda når du gjør det, et lite øyeblikk før.","Den er nesten riktig. Den står bare litt for stille. Du skjønner at den har fulgt etter deg for å øve."],"forstand:-15;event:speilbaat;note:n_speil","Ringen er tom. Du løfter hånda for sikkerhets skyld. Ingenting er litt før deg.","Et møtested. Bare om natta.","flag:m16_krogh & natt")
P("karthallen","ruin","Karthallen","nullholmen 60 0.35",["Kartet dekker hele golvet. Det er ikke tegnet. Det er støpt i bly, med hver stein og hver båt. Vannet er ekte.","En liten båt ligger ved en liten kai. Den gynger i takt med Terna utenfor.","Langt nord er det ett felt uten noe. Metallet rundt er slitt blankt av fingre."],"forstand:-10;give:dypblyet;note:n_karthall","Den lille båten har fått en liten person. Den ser opp.","Låst. Petra kan lage nøkkel.","flag:m18_nokkel")
P("brevrommet","cave","Brevrommet","nullholmen 85 0.25",["Hyller fra golv til tak, og alle er fulle av brev til deg.","De eldste er bare streker. Så kommer bokstaver, speilvendt. «Kjære de.» «Kjære dæg.» Hundrevis med «Kjære deg», hvert litt likere hennes hånd. Femten år med øving.","Det nyeste er brevet du fikk. På bordet ligger det neste, ferdig skrevet. Det er til noen andre, og det er fra deg."],"take:karthallnokkel;give:brevutkast;give:sjokartet;forstand:-20;note:n_utkast","Du trenger ikke lese flere. Du vet hvordan de slutter.","Ei dør innerst i Karthallen.","seen:karthallen")
P("kanten","stone","Kanten","150 -1130",["Her går bunnen rett ned. Fugl, bølger og vind stanser ved en strek i vannet, som om noen har tegnet den.","På den andre sida henger målesnorer fra himmelen, i tusentall. De er stramme."],"forstand:-10;event:calm","Streken er rett. Alle de andre strekene i verden er litt skeive, ser du nå.","Marbakken begynner her.","flag:m19_halvard")
PO.append({"id":"blanke_felt","type":"well","name":"Det blanke feltet","x":100,"z":-1380,"text":["Kompasset peker på deg. Loddet hos deg begynner å gå ut av seg selv.","Snora går lenge. Så blir den stram, og noen i den andre enden napper to ganger, slik Signe gjorde da dere var små."],
 "if":cond("seen:kanten & flag:m19_halvard"),"do":[{"event":"leviathan"},{"talk":"marbakken"}],"hint":"Det siste stedet uten tall."})
# sidesteder
P("ternebaaen","wreck","Ternebåen","330 760",["En færing på grunna, full av sirlig stablet stein. Under tofta ligger ei tredukke pakket i seilduk."],"give:dukke;give:seilduk;give:skrapjern","Steinene er stablet på nytt. Pyramide denne gangen.","En sunket færing.")
P("dodmannsvika","camp","Dødmannsvika","klokkaroya 250 0.9",["Støvler på rad i fjæra. Alltid par, alltid pusset.","Ved den siste ligger Gudruns tavle. «IKKE SVAR DEN», står det med hennes skrift. Under, med ei annen: «Hvorfor ikke»."],"give:gudruns_tavle;give:pusset_stovel;forstand:-5","Støvelen du tok, er erstattet. Den nye er i din størrelse.","Noe blankt i fjæra.")
P("hvalribbein","shrine","Hvalgrava","hvalgrava 0 0.2",["Ribbeina står i ring og nynner når vinden kommer. Mellom to av dem er det spent en felestreng.","Du løsner den. Ringen fortsetter å nynne, en kvint for lavt."],"give:fiolinstreng;give:hvalbein*2","Ribbeina nynner. Du kjenner igjen melodien, men ikke hvorfra.","Ribbein høye som kirkespir.")
P("blindfyr","lighthouse","Blindfyret","700 -760",["Et fyr som sender mørke. Det står på om dagen, og skyggen sveiper over sjøen, presis som en klokke.","Du skrur ut linsa. Dagen blir litt lysere, og et eller annet sted blir noen skuffet."],"give:linse;forstand:-6","Fyret er slukket. Det mørkner likevel litt hver gang det skulle ha gjort det.","En mørk stråle over vannet.")
P("lytt_a","well","Håkjerringdjupet","-1300 -150",["Du stanser motoren og lytter. Lenge er det ingenting.","Så hører du din egen motor, der nedenfra. Så hører du deg selv lytte."],"forstand:-6","Stille. Eller høflig.","Petra vil høre hva som er her.","qa:s18")
P("lytt_b","well","Tomrommet","250 1380",["Du stanser motoren og lytter. Noen teller, dypt og tålmodig, slik man teller for et barn som har gjemt seg.","Den stanser på nittini."],"forstand:-9","Den er ennå på nittini.","Petra vil høre hva som er her.","qa:s18")
P("midtbaaen","bottle","Midtbåen","-420 -100",["En flaske står i ei sprekk. I den ligger mannskapslista fra «Fremad», skrevet av noen med dårlig tid.","«1. Falck, A. 2. Olsen, P.» Og lenger ned: «9. Johan Nerli, matros. Synger falskt. Redd for måker. God kamerat.»"],"note:n_liste;give:solvskilling","Tom flaske. Vinden låter litt falskt i halsen på den.","Noe glimter på grunna.")
P("tomfaering","wreck","Den tomme færingen","-60 1410",["Færingen driver mot strømmen. Årene går, jevnt og pent, uten noen som ror.","Du griper den ene. Den stanser og venter, slik ei hånd gjør når du tar den."],"give:tomfering_aare;forstand:-8","Den ror med én åre nå. Den kommer seg fram likevel.","En båt uten folk, med fart.")
P("jarnkista","chest","Smuglerkista","vardholmen 100 0.85",["Ei kiste under ei presenning. Heimbrent, bek og en lapp: «Halvard: jeg har IKKE telt flaskene. M.»"],"give:brennevin*2;give:bek","Kista er tom. Lappen er byttet ut: «Halvard: JEG har.»","En presenning i steinura.")
P("skjelv_boyer","stone","Bøyerekka","-1330 260",["Tolv bøyer på rett linje. I går var det elleve, sier folk.","Den tolvte har et ansikt malt på seg. Eller holdt opp mot innsida."],"forstand:-6;give:kobbertraad","Tretten.","Bøyer på rett linje.")
P("brakka","camp","Arbeiderbrakka","skjelvoya 230 0.75",["Tjue senger, redd opp likt. På veggen henger skiftlista. Alle vaktene er fylt ut i ti år framover, og ingen har fri.","Under en madrass har noen gjemt et barnslig risset ord i treverket: «HVEM»."],"give:messing;note:n_brakka","«HVEM» er strøket over. Under står det: «SKIFT 2».","Lys i vinduene, ingen lyd.")
P("sthans","shrine","Sankthanssteinen","klokkaroya 0 0.8",["Flat stein med merker etter bål, og groper etter knær. Gropene vender mot sjøen.","I midten ligger en skilling med kongen på. Han har lukkede øyne."],"give:solvskilling;give:talglys","Bålplassen er varm.","En stein der noen har bedt.")
P("prestebronn","well","Prestebrønnen","klokkaroya 170 0.5",["Det står en kikkert på stativ, rettet ned i brønnen. Du ser i den.","Du ser et fyr. Fire blink, pause. Så én til. Fyret er veldig langt nede, og noen i vinduet ser opp i en kikkert."],"forstand:-8;note:n_bronn","Du ser ikke ned. Du vinker litt, bare for å være høflig.","En kikkert ved brønnen.")
P("aarnes_flaske","bottle","Flaskepost","430 60",["«Til den som finner denne: Jeg er på et skjær vest for Taraværet. Jeg har mat til tre dager. Skynd deg. Datert 1888.» Blekket er vått."],"note:n_flaske1;give:glasskule","Ei ny flaske er drevet inn. Du lar den ligge.","Ei flaske i dønningen.")
P("flaske_2","bottle","Enda en flaskepost","-560 -1130",["«Til den som finner denne: Jeg er på et skjær vest for Taraværet. Takk for at du ikke skyndte deg. Det går fint nå. Vi er mange.»"],"note:n_flaske2;kr:35","Tom.","Ei flaske til.","seen:aarnes_flaske")
P("taredukkene","shrine","Taremennene","taravaeret 140 0.7",["Figurer flettet av tare står på påler, ansiktene vendt utover. Folk her sier de er pynt.","De har ikke noe ansikt på baksida. Det er derfor de fungerer, sier folk."],"forstand:12;give:tarete","De har snudd seg litt. Fortsatt utover. Bra.","Flettede figurer på påler.")
P("leirleir","camp","Leirmannens leir","villskjera 90 0.7",["Et forlatt telt. På ei kasse står femti små leirfigurer, i nøyaktig målestokk. Fiskere, prester, et barn.","Den siste er ikke ferdig. Den har oljehyre som ditt. Noen har strevd med hendene."],"give:blaaskjellpram;give:planke;forstand:-7","Figuren har fått hender.","Et telt som slår i vinden.")
P("holke","ruin","Loddtårnet","nullholmen 330 0.7",["Snora har gått ut i fjorten år. Trommelen er like full.","Telleverket står på 99999. Noen har limt på en ekstra plass, for hånd, og så en til."],"forstand:-7;give:messing*2;note:n_taarn","Det er limt på enda en plass.","Et tårn med ei snor rett ned i berget.")
P("maaltavla","stone","Høydemerket","nullholmen 240 0.8",["Hvite streker i berget, slik man måler barn mot et dørkarm. «Aksel jr. 1908. 1909. 1910.»","Så fortsetter det. 1911. 1920. 1926. Høyden er 132 cm, hvert år."],"forstand:-5;give:falcks_foto","132 cm. Fortsatt.","Streker i berget.")
P("havhest","wreck","Isfarten","-430 940",["Et isskip som aldri kom fram. Lasten har ikke smeltet. I den midterste blokka er det et tomrom, formet som en som sover."],"give:planke*2;give:skrapjern*2;forstand:-4","Tomrommet har snudd seg på den andre sida.","Master over vannflata.")
P("bruk","wreck","Tømmerlekteren","500 900",["En lekter full av eik på grunn. Mannskapet forlot den med middagen på bordet. Det gjør folk visst her."],"give:planke*4;give:seilduk*2","Middagen er ryddet av bordet. Oppvasken er tatt.","En lekter på grunna.")
P("gruveinn","cave","Klokkerhola","klokkaroya 300 0.75",["Ei smal hole med rissinger i berget: båter, sol, hval. Så en hånd. Så en litt bedre hånd. Så en perfekt hånd.","Rissingene er fire tusen år gamle. Den øver ennå."],"note:n_hole;forstand:-8;give:hvalbein","Det er risset inn et lodd.","Ei sprekk i berget.")
P("sommertreet","shrine","Visetreet","umaloya 0 0.1",["Ei bjørk full av bånd. Ett for hvert vers noen har husket.","Bak treet er det sommer hele vegen ned til sjøen. Du er ikke redd her. Du leter etter redselen, slik du leter etter ei tann som er trukket."],"forstand:100","Båndene rører seg. Det er bare vind.","Ei bjørk. Her ute.")
P("sommervers","stone","Steinen under bjørka","umaloya 180 0.15",["Ordene er hogd inn med Signes hånd. Sjutallene hennes hadde strek. Her er det ingen sjutall.","«Og spør noen etter hvor djupt det kan gå, så si at det går dit det går. Og la stå.»","Du nynner det for deg selv, og et eller annet sted under alt sammen er det noe som mister tellinga."],"+vers_7;+alle_vers;forstand:30;note:n_v7","«Så si at det går dit det går.»","En stein med skrift.","flag:seks_vers")
P("speilvrak","wreck","Vrak uten navn","1350 200",["Vraket er en trebåt på ni meter med grønn ripe. Navnet er skrapt bort, men du ser omrisset: T, E, R.","Om bord ligger ei blyfigur av deg, og en kaffekopp av samme slag som du har."],"give:blyfigur;give:messing;forstand:-10","Kaffekoppen er borte. Du har to nå.","Et vrak som ligner på noe.")
P("kompassvrak","wreck","Målejolla","-200 -1000",["Ei jolle full av instrumenter som alle viser null. Du tar et par av dem. De protesterer ikke."],"give:kobbertraad*2;give:messing;give:kompass_syd","Resten viser fortsatt null.","Ei jolle for anker.")
save("pois",PO)
print(len(Q),"oppdrag",len(PO),"steder")
