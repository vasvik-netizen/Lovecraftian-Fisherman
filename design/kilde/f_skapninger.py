"""De som ikke er mennesker (30.12.2026): personer, samtaler og tre sideoppdrag.
Kjør etter e_folk.py: python3 f_skapninger.py <datamappe> [flere]. Flagg herfra begynner med v_."""
import json, sys, os
import e_folk as E
from e_folk import n, v, F, H, S
E.D = {}; E.P = []
person = E.person
STILL = ('marmael', 'steinkall')

person('marmael', 'Marmælen', 'Vet hvor fisken er', H('vardhamna', 'kai', 13, 170), [
    {'if': {'not_flag': 'v_marm'}, 'node': 'forste'}, {'if': {'time': 'natt'}, 'node': 'natt'}, {'node': 'hub'}], {
    'forste': n('På ei tønne ytterst på kaia sitter en liten kar med hale. Han har tørkle, og han ser fornærmet ut.', '«Ja, jeg er en marmæle. Nei, du skal ikke klappe meg.»', do=[{'set': 'v_marm'}], c=[v('Unnskyld. God dag.', 'hub'), v('Hvem har gitt deg tørkle?', 'torkle')]),
    'hub': n('«Spør, da. De som fisker opp en marmæle, får spørre. Du fisket meg ikke opp, men du ser ut som du trenger det.»', c=[v('Hvor er fisken?', 'fisk'), v('Hvorfor sitter du på land?', 'land'), v('Hva er det som er der nede?', 'nede'), v('Kjente du søsteren min?', 'signe'), v('Vil du ha ei lefse?', 'lefse', hvis=[{'has': ['lefse', 1]}, {'not_flag': 'v_marm_lefse'}], do=[{'take': ['lefse', 1]}, {'set': 'v_marm_lefse'}, {'give': ['solvskilling', 1]}, {'sanity': 4}]), v('Ha det bra.')]),
    'torkle': n('«Magda. Hun sa at jeg så ut som jeg frøs. Jeg er en fisk, sa jeg. Halvveis, sa hun.»', 'Han retter på knuten. Den er knyttet omhyggelig.', c=F),
    'fisk': n('«Om dagen går torsken og seien der bunnen brått slipper. Om natta kommer krabben opp for å se hvem som er hjemme.»', '«Og har fisken tall på skinnet, så er det ikke fisken som har skrevet dem.»', c=[v('Hvem har skrevet dem?', 'tall'), v('Fortsett', 'hub')]),
    'tall': n('«En som øver seg. Den er flink, men den har aldri sett en fisk leve. Bare ligge stille.»', c=F),
    'land': n('«Det er blitt så ryddig der nede. Alt står på rad. Muslingene. Steinene. Tanta mi.»', 'Han ser utover havna.', '«Her oppe ligger ting der noen har mistet dem. Det er mye koseligere.»', c=F),
    'nede': n('«Vi kaller det Naboen. Vi har alltid hatt en nabo. Han var stille av seg, og ingen visste hvor tomta hans sluttet.»', '«Så kom noen og målte tomta. Og nå vil han hilse på alle.»', do=[{'sanity': -2}], c=F),
    'signe': n('«Hun med snora! Den datt i hodet på meg. Et ordentlig lodd, rett i skallen.»', '«Hun rodde tilbake for å si unnskyld. Ut fra båten, med hele overkroppen under vann. Det er det høfligste noen har gjort mot meg.»', do=[{'sanity': 3}], c=F),
    'lefse': n('Han spiser den i to jafs og blir stille.', '«Den er tørr,» sier han med store øyne. «Tenk at noe kan være så tørt.»', 'Så hoster han opp en sølvskilling og gir den til deg.', c=F),
    'natt': n('Han har trukket halen opp på tønna og holder rundt den.', '«Hysj. Naboen er ute og går.»', c=[v('Hvor går han?', 'gaar'), v('Kan jeg spørre om noe annet?', 'hub'), v('Jeg skal være stille.', do=[{'sanity': 2}])]),
    'gaar': n('«Rundt og rundt. Han leter etter kanten sin.»', '«Ikke pek. Da tror han at det er der.»', c=F)})

person('nisse', 'Tønnes', 'Skipsnisse', H('vardhamna', 'kai', 17.5, 150), [
    {'if': {'quest_done': 's43'}, 'node': 'ferdig'}, {'if': {'quest': ['s43', 's1']}, 'node': 'venter'}, {'if': {'not_flag': 'v_nisse'}, 'node': 'forste'}, {'node': 'hub'}], {
    'forste': n('Noe banker på en stolpe. Det er en skjeggete kar som rekker deg til kneet. Han har fugleføtter og hammer.', '«Endelig! Jeg har banket i båten din siden du kom. Hører du ikke etter?»', do=[{'set': 'v_nisse'}], c=[v('Er det du som banker?', 'banker'), v('Hvem er du?', 'hvem')]),
    'hub': n('«Tønnes. Skipsnisse. Jeg er den som holder skuta flytende mens du sover og tror at du er flink.»', c=[v('Hvorfor banker du?', 'banker'), v('Har du bodd på Terna lenge?', 'terna'), v('Hva er galt med båten?', 'galt'), v('Godnatt, Tønnes.')]),
    'hvem': n('«Tønnes. Skipsnisse. Noen sier klabautermann, men de er fra Hamburg.»', c=F),
    'banker': n('«For å høre om planken svarer. God planke sier tunk. Dårlig planke sier tynk.»', '«Og er det noen på utsida, så banker de tilbake. Da slutter jeg, og så bytter vi kai.»', c=F),
    'terna': n('«Fra før hun hadde navn. Jeg bodde i treet.»', '«Søsteren din satte ut grøt. Hun målte ikke opp porsjonen. Bare grøt, i ei skål. Så lenge hun rodde henne, var det ikke en dråpe i kjølen.»', do=[{'sanity': 3}], c=F),
    'galt': n('«Det er en planke som ikke er fra her. Den sitter der den skal, den passer, og den har ikke kvist. Ingen planke er uten kvist.»', '«Skaff meg en ordentlig en, og noe å bite i. Så bytter jeg den før den lærer bort noe til de andre.»', c=[v('Det skal jeg gjøre.', 'takk', hvis={'quest_not': 's43'}, do=[{'quest': ['s43', 's1']}]), v('En annen gang.', 'hub')]),
    'takk': n('«Bra. Og ikke spør planken om noe imens.»'),
    'venter': n('«Har du planken? Og noe å bite i? Jeg jobber ikke på tom mage. Det går ut over spikrene.»', c=[v('Her er en planke og ei lefse.', 'bytter', hvis=[{'has': ['planke', 1]}, {'has': ['lefse', 1]}], do=[{'take': ['planke', 1]}, {'take': ['lefse', 1]}, {'hull': 25}, {'set': 's43_ferdig'}]), v('Hva var galt igjen?', 'galt'), v('Ikke ennå.')]),
    'bytter': n('Han forsvinner under kaia. Det banker, det brekker, og noen sier et ord du ikke kan.', 'Han kommer opp med en planke under armen. Den er helt glatt. Midt på står det TERNA med håndskriften din.', '«Den skulle til å bli hele båten,» sier Tønnes. Han kaster den på bålet til Jørn.', do=[{'sanity': 5}]),
    'ferdig': n('«Tunk,» sier Tønnes fornøyd og banker på stolpen. «Tunk, tunk, tunk. Hører du? Det er en båt som er seg selv.»', c=[v('Banker det fremdeles på utsida?', 'utsida'), v('Godnatt, Tønnes.')]),
    'utsida': n('«Av og til. Jeg banker tilbake nå, men feil. Da blir den lenge borte og grubler.»')})

person('selkone', 'Runa', 'Selkone', S('skjelvoya', 248, .86), [
    {'if': {'not_flag': 'v_runa'}, 'node': 'forste'}, {'if': {'time': 'natt'}, 'node': 'natt'}, {'node': 'hub'}], {
    'forste': n('En kvinne i rødt sjal står og ser mot sjøen. Hun snur seg. Hun har værhår og store svarte øyne, og over armen bærer hun et skinn.', '«Du kan godt se. Alle ser. Jeg heter Runa.»', do=[{'set': 'v_runa'}], c=[v('Er du en sel?', 'sel'), v('God dag, Runa.', 'hub')]),
    'hub': n('«Sett deg i lyngen. Det er tørrere enn det ser ut til. Det er alt her.»', c=[v('Er det ditt skinn?', 'skinn'), v('Hvorfor drar du ikke hjem?', 'hjem'), v('Hva synes de andre om deg?', 'andre'), v('Hva gjør de på hermetikkfabrikken?', 'fabrikk'), v('Farvel, Runa.')]),
    'sel': n('«På hverdagene er jeg kona til Peder. I helgene er jeg sel.»', c=F),
    'skinn': n('«Peder gjemte det i naustet den sommeren vi møttes. Det er slik det går i historiene, ikke sant? Mannen gjemmer skinnet, og kona må bli.»', '«Jeg fant det samme kveld. Han er elendig til å gjemme ting. Han skammet seg så fælt at jeg lot være å si det før vi hadde to barn.»', do=[{'sanity': 4}], c=F),
    'hjem': n('«Jeg gjør det. Jeg svømmer ut, og så kommer jeg inn igjen. Det er det som er forskjellen på et hjem og ei øy.»', 'Hun stryker over skinnet.', '«Men jeg svømmer ikke så langt som før. Søstrene mine har begynt å dukke samtidig.»', c=[v('Samtidig?', 'samtidig'), v('Fortsett', 'hub')]),
    'samtidig': n('«Alle hodene opp, alle hodene ned. De puster i takt. De kjenner meg ikke, men de vet hvor lang jeg er.»', do=[{'sanity': -3}], c=F),
    'andre': n('«Berit låner bort strikkeoppskrifter. Doktoren spurte om hun fikk lytte på hjertet mitt, og hun ba om lov først. Rustad ville vite hva jeg veide.»', '«Man blir fort kjent med folk her ute.»', c=F),
    'fabrikk': n('«Der legger de fisk i esker som er like store. Så ble fisken like stor. Så ble de som la den i eskene, like store.»', '«Jeg sa det til Peder allerede da de satte opp skiltet: Ikke stå i kø foran noe som har esker.»', c=F),
    'natt': n('Hun har skinnet over skuldrene nå. Månen skinner i det.', '«Jeg skal bare en tur ut. Peder har lampa tent. Han later som han leser.»', c=[v('Er det trygt der ute?', 'trygt'), v('Kan jeg spørre om noe?', 'hub'), v('God tur, Runa.', do=[{'sanity': 2}])]),
    'trygt': n('«Nei. Men jeg er ikke så lett å skrive ned. Hver gang noen prøver, er jeg noe annet.»', '«Du burde også ha et skinn å bytte med. Bare et lite.»', do=[{'sanity': 3}], c=F)})

person('torsk', 'Konsul Gadus', 'Torskens utsending på land', H('skjelvika', 15, 8, 200), [
    {'if': {'quest_done': 's41'}, 'node': 'ferdig'}, {'if': {'quest': ['s41', 's1']}, 'node': 'venter'}, {'node': 'hub'}], {
    'hub': n('En velkledd herre med flosshatt letter på hatten. Under den er det et torskehode.', '«Gadus. Konsul. Jeg representerer torsken. Ja, all torsken. Det er mye reising.»', c=[v('Spiser du fisk?', 'spiser'), v('Er du ikke sint på oss fiskere?', 'sint'), v('Hva gjør en konsul her?', 'gjor'), v('Kan jeg hjelpe deg med noe?', 'sak', hvis={'quest_not': 's41'}), v('God dag, herr konsul.')]),
    'spiser': n('«Selvsagt. Har du møtt fisk? Vi er ikke sentimentale.»', c=F),
    'sint': n('«Overhodet ikke. Dere kommer med en krok, og vi kan ta den eller la være. Det kaller jeg diplomati.»', '«Det er de andre jeg har klaget på. De som ikke bruker krok. De som bare *vet* hvor vi er.»'.replace('*', ''), c=F),
    'gjor': n('«Jeg leverer noter. Hver mandag leverer jeg en note til disponent Rustad. Han svarer at den er mottatt, og så setter han den i en perm.»', '«I forrige uke fant jeg permen. Den var full av noter jeg ennå ikke har skrevet.»', do=[{'sanity': -2}], c=F),
    'sak': n('Han tar av monokkelen og pusser den lenge.', '«En av mine er blitt borte. Nei, verre: Han er blitt funnet. Noen har satt tall på skinnet hans, og nå svarer han bare med tallene.»', '«Skaff meg ham. Jeg vil gi ham navnet tilbake. Det er alt en konsul kan gjøre for noen.»', c=[v('Jeg skal finne ham.', 'takk', do=[{'quest': ['s41', 's1']}]), v('Ikke nå.', 'hub')]),
    'takk': n('«Han går blant de andre og prøver å oppføre seg som dem. Se på sida hans. Du kjenner ham igjen.»', '«Og vær snill. Ikke les tallene høyt.»'),
    'venter': n('«Har du ham med?»', c=[v('Her er han.', 'navn', hvis={'has': ['talltorsk', 1]}, do=[{'take': ['talltorsk', 1]}, {'set': 's41_ferdig'}]), v('Jeg leter ennå.', 'leter')]),
    'leter': n('«Naturligvis. Ingen hast. Eller jo. Men man sier jo ikke det.»'),
    'navn': n('Konsulen legger fisken på kanten av kaia. Han tar av hatten og hvisker et ord med mye vann i.', 'Tallene på skinnet renner av som blekk i regn. Fisken slår en gang med halen og er borte.', '«Han het Bjarne,» sier konsulen. Så må han pusse monokkelen igjen.', do=[{'sanity': 6}]),
    'ferdig': n('«Kjære venn av torsken.» Han letter på hatten, lenger enn sist.', '«Bjarne hilser. Han har vært innom og kranglet om en reke. Han er helt seg selv.»', c=[v('Hva gjør du nå?', 'naa'), v('Hils ham.', do=[{'sanity': 1}])]),
    'naa': n('«Jeg lærer navn. Alle sammen. Det er mange, men jeg har begynt i den ene enden, og jeg nekter å si hvor mange som er igjen.»')})

person('skarv', 'Skarv-Even', 'Sønn på Utrøst', S('villskjera', 60, .62), [
    {'if': {'not_flag': 'v_skarv'}, 'node': 'forste'}, {'node': 'hub'}], {
    'forste': n('En skarv sitter på en stein og tørker vingene. Så reiser den seg, knepper jakka og tenner ei pipe.', '«God dag, landsmann. Du har ikke korn i lua? Nei. Da er du ikke på veg til oss.»', do=[{'set': 'v_skarv'}], c=[v('Hvem er «oss»?', 'utrost'), v('Er du en fugl?', 'fugl')]),
    'hub': n('«Vinden er grei. Det er alt jeg vil si om den. Den hører etter.»', c=[v('Hvor ligger Utrøst?', 'hvor'), v('Hvem er «oss»?', 'utrost'), v('Er du en fugl?', 'fugl'), v('Kan du lære meg noe om været?', 'vaer'), v('Har du sett søsteren min?', 'signe'), v('Jeg har brennevin.', 'dram', hvis=[{'has': ['brennevin', 1]}, {'not_flag': 'v_skarv_dram'}], do=[{'take': ['brennevin', 1]}, {'set': 'v_skarv_dram'}, {'give': ['tarete', 2]}, {'sanity': 5}]), v('Ha det, Even.')]),
    'fugl': n('«I dag. Brødrene mine også. Far er for gammel, han er bare en mann i blå klær som røyker for mye.»', c=F),
    'utrost': n('«Utrøst. Der er åkeren gul og kveita stor, og ingen kommer dit uten å være helt ferdig med å lete.»', c=F),
    'hvor': n('«Under. Eller bakenfor. Det kommer an på hvor fortvilet du er.»', '«Søsteren til en skipper spurte om posisjonen en gang. Far lo så pipa slukket. Øya vår flyttet seg en mils veg bare av å høre ordet.»', c=[v('Er den det tomme punktet på kartet?', 'tomt', hvis={'quest_done': 'm05'}), v('Fortsett', 'hub')]),
    'tomt': n('Han slutter å røyke.', '«Nei. Vi er et sted som ikke vil bli funnet. Det der er noe som ikke vet at det er et sted. Bland dem ikke.»', do=[{'sanity': -2}], c=F),
    'vaer': n('«Letter måkene mot vinden, er det vær. Sitter de stille, er det noe annet enn vær.»', '«Og ser du tre skarver på rekke som ser samme veg som deg, så er det familien min. Da er du trygg den kvelden.»', do=[{'sanity': 3}], c=F),
    'signe': n('«Hun i den grønne båten? Bror min fløy over henne den siste kvelden. Hun så opp og vinket.»', '«Han ville vise henne vegen hjem til oss. Men hun så ikke etter en veg hjem. Hun så etter en veg ned.»', c=F),
    'dram': n('Han tar av korken med nebbet og heller den første skvetten i sjøen.', '«Til dem under. Nå vet de at du er i selskap.» Han gir deg en pose tørket tare. «Fra åkeren vår. Kok den når du ikke kjenner deg igjen i speilet.»', c=F)})

person('nokk', 'Nøkken', 'Spelemann i Prestebrønnen', S('klokkaroya', 163, .52), [
    {'if': {'quest_done': 's42'}, 'node': 'ferdig'}, {'if': {'quest': ['s42', 's1']}, 'node': 'venter'}, {'if': {'not_flag': 'v_nokk'}, 'node': 'forste'}, {'node': 'hub'}], {
    'forste': n('Noen spiller ved brønnen. Han er høyere enn døra i kirka. Hodet er en hests, og vannet renner av ham uten å ta slutt.', 'Fela er av bein. Han slutter ikke å spille når han ser deg. Det er det som er høflig.', do=[{'set': 'v_nokk'}, {'sanity': -4}], c=[v('Bli stående og hør.', 'hor'), v('Si navnet hans: Nøkk.', 'navn'), v('Gå baklengs.')]),
    'hor': n('Låta handler om et vann du badet i som barn. Du hadde glemt hvor kaldt det var.', 'Du har tatt to skritt nærmere. Han løfter buen og stanser deg med den, nesten vennlig.', '«Nok,» sier nøkken. «Ellers blir du med ned.»', c=F),
    'navn': n('Han rykker til. Så ler han, og det bobler.', '«Den virker ikke lenger. Alle vet hva jeg heter. Det er å vite hvor lang jeg er, som er farlig.»', c=F),
    'hub': n('«Sett deg. Ikke for nær. Jeg er blitt snill, men jeg er ikke blitt en annen.»', c=[v('Drukner du folk?', 'drukner'), v('Hvorfor er du i en brønn?', 'bronn'), v('Vet presten om deg?', 'presten'), v('Fela di er vakker.', 'fela'), v('Jeg går. Baklengs.')]),
    'drukner': n('«Jeg gjorde det. Én her og én der. Det er slikt vann gjør.»', '«Men så begynte de å komme opp igjen. Pene i håret og helt uten sang. Jeg ville ikke bidra mer.»', do=[{'sanity': -2}], c=F),
    'bronn': n('«Jeg bodde i tjernet på toppen. Så kom det en mann og rodde fram og tilbake og skrev. Da han var ferdig, var tjernet så langt og så bredt og ingenting mer.»', '«Det er ikke plass til en nøkk i noe som er ferdig. Brønnen har de glemt å føre opp.»', c=F),
    'presten': n('«Elias kommer ut om natta og later som han henter vann. Han står akkurat like langt unna som du gjør nå.»', '«Han ba meg en gang om å spille til gudstjenesten. Jeg sa nei. Det var noen på benkene som sang for reint.»', c=F),
    'fela': n('«Den er av en hval som ville det selv. Men buen er slitt, og jeg får ikke fram bunntonen.»', 'Han stryker over strengen. Det du ikke hører, kjennes i magen.', '«Finn meg et hvalbein. Så spiller jeg den låta som holder ham der nede i søvn ei stund.»', c=[v('Det skal du få.', 'takk', hvis={'quest_not': 's42'}, do=[{'quest': ['s42', 's1']}]), v('En annen gang.', 'hub')]),
    'takk': n('«Kom om natta. Om dagen er jeg bare en brønn.»'),
    'venter': n('«Har du beinet?»', c=[v('Her er det.', 'spiller', hvis={'has': ['hvalbein', 1]}, do=[{'take': ['hvalbein', 1]}, {'set': 's42_ferdig'}]), v('Hvor finner jeg et?', 'hvor'), v('Ikke ennå.')]),
    'hvor': n('«Der hvalene gikk opp for å dø. Eller der folk selger det de ikke har drept selv.»', c=[v('Jeg skal se etter.')]),
    'spiller': n('Han legger beinet mot kinnet og lytter. Så skjærer han en bue av det med tennene.', 'Tonen er så djup at gresset legger seg. Langt ute på sjøen er det noe stort som slutter å gå.', 'Det er helt stille lenge etterpå. Du merker at du puster som deg selv.', do=[{'sanity': 20}]),
    'ferdig': n('«Hør,» sier nøkken og spiller. Det er samme låta, men den slutter et annet sted enn sist.', c=[v('Hvorfor slutter den ikke likt?', 'likt'), v('Bli sittende litt.', 'sitte'), v('Godnatt.')]),
    'likt': n('«Fordi noen hører etter. En låt som alltid er like lang, kan hvem som helst spille.»'),
    'sitte': n('Du sitter. Han spiller. Presten kommer ut med ei bøtte, setter seg på den og sier ingenting.', do=[{'sanity': 8}])}, **{'if': {'time': 'natt'}})

person('krabbe', 'Mor Taske', 'Kjøper, selger og kniper', H('flatehamna', 3, 14, 10), [{'if': {'not_flag': 'v_taske'}, 'node': 'forste'}, {'node': 'hub'}], {
    'forste': n('Det du tok for et oppslått telt, er et skall. Under det sitter det en kone med klør og ser på deg med to øyne på stilk.', '«Inn i skyggen med deg, kjære. Du er helt bløt. Har du nettopp skiftet skall?»', do=[{'set': 'v_taske'}], c=[v('Jeg har ikke skall.', 'skall'), v('Hva selger du?', 'hub')]),
    'skall': n('«Stakkar.» Hun mener det.', c=F),
    'hub': n('«Mor Taske har litt av alt. To hender til å ta imot og to til å gi.»', c=[v('La meg se varene.', None, do=[{'open': 'store'}]), v('Jeg har skrapjern å bytte.', 'bytte', hvis=[{'has': ['skrapjern', 1]}, {'not_flag': 'v_taske_bytte'}], do=[{'take': ['skrapjern', 1]}, {'give': ['bek', 1]}, {'set': 'v_taske_bytte'}]), v('Er du i slekt med krabbene?', 'slekt'), v('Hva gjør dere når noe kommer og teller?', 'teller'), v('Hvordan er det å bytte skall?', 'bytter'), v('Ha det, Mor Taske.')]),
    'bytte': n('Hun knekker jernet i to med den store kloa for å høre lyden.', '«Fint knekk! Her, ta bek. Smør det der det lekker. På båten, altså, ikke på deg.»', c=F),
    'slekt': n('«Med alle. Vi er en stor familie, og vi snakker ikke sammen.»', '«Du kan godt ta dem i teina. De vet hva ei teine er. De går inn for å krangle.»', c=F),
    'teller': n('«Vi går sidelengs. Den som måler, ser rett fram. Når den har kommet dit vi var, er vi ved siden av.»', '«Lær deg det. Når noe følger etter deg på sjøen, så sving. Ikke ro fortere. Sving.»', do=[{'sanity': 3}], c=F),
    'bytter': n('«Først blir det trangt. Så sprekker du i ryggen og går ut av deg selv, og så er du bløt og redd ei uke.»', '«I fjor sto det gamle skallet mitt igjen på stranda. Neste morgen hadde det flyttet seg. Noen hadde krøpet inn og prøvd å gå som meg.»', c=[v('Hva gjorde du?', 'gjorde'), v('Fortsett', 'hub')]),
    'gjorde': n('«Kokte det.»', do=[{'sanity': 2}], c=F)})

person('steinkall', 'Bergkallen', 'Var et fjell', S('nullholmen', 300, .60), [
    {'if': {'time': 'dag'}, 'node': 'dag'}, {'if': {'not_flag': 'v_berg'}, 'node': 'forste'}, {'node': 'hub'}], {
    'dag': n('En stor stein med mose på. Den ligner en gammel mann, slik steiner gjør.', 'Det vokser ei lita furu på skulderen. I barken har noen skåret et kryss og et tall. Tallet er skrapt bort igjen.', c=[v('God dag, stein.', 'steinhils'), v('Gå videre.')]),
    'steinhils': n('Ingenting. Men en maur på nesa hans stanser, og så løftes den ganske forsiktig og settes ned igjen.', do=[{'sanity': 1}]),
    'forste': n('Steinen puster inn. Det tar lang tid.', '«Ikke... bli redd,» sier steinen. «Jeg... er... treg.»', do=[{'set': 'v_berg'}], c=[v('Jeg er ikke redd.', 'hub'), v('Jeg er litt redd.', 'redd')]),
    'redd': n('«Det... er greit. Det var jeg også. I begynnelsen. Av alt.»', do=[{'sanity': 4}], c=F),
    'hub': n('«Spør. Jeg har... hele natta. Så kommer sola, og da må jeg være stein. Det er en avtale.»', c=[v('Hvem er du?', 'hvem'), v('Hva gjorde de med deg her?', 'gjorde'), v('Hva vet du om det som ligger der nede?', 'nede'), v('Jeg vil ikke forstyrre.')]),
    'hvem': n('«Jeg var fjellet her. Hele. Jeg hadde en topp som ingen hadde vært på. Der pleide jeg å ha en tanke.»', c=F),
    'gjorde': n('«De kom med pinner og kikkert. De satte et jernmerke i hodet på meg. Så sa de hvor høyt jeg var.»', '«Og da... var jeg bare det. Resten av meg falt av. Kapteinen bygde hus av den.»', do=[{'sanity': -3}], c=[v('Kan det gjøres om?', 'om'), v('Fortsett', 'hub')]),
    'om': n('«Furua vokser. Hvert år er jeg litt høyere enn de sa. De har ikke... kommet tilbake for å se etter.»', 'Det rumler. Du skjønner etter hvert at han ler.', do=[{'sanity': 6}], c=F),
    'nede': n('«Han var der før meg. Han er ikke ond. Han er slik jeg var. Uten kant.»', '«Men jeg hadde himmelen. Den tar slutt på ingen steder, og det er trygt å se på. Han har bare mørkt. Så han spør.»', c=[v('Hva spør han om?', 'spor'), v('Fortsett', 'hub')]),
    'spor': n('«Det samme som alle. Er det noen der.»', do=[{'sanity': 2}], c=F)})

def q(id, title, giver, summary, text, reward, **k):
    return {'id': id, 'title': title, 'type': 'side', 'giver': giver, 'summary': summary, 'stages': [{'id': 's1', 'text': text, 'done_if': {'flag': id + '_ferdig'}, 'next': None, 'marker': {'npc': giver}, **k}], 'reward': reward}
Q = [q('s41', 'Konsulens borger', 'torsk', 'Konsul Gadus vil gi navnet tilbake til en torsk som har fått tall på skinnet.', 'Skaff konsul Gadus en talltorsk. Den går blant annen torsk på kysten og sokkelen.', [{'money': 180}, {'give': ['lommeur', 1]}], fish={'talltorsk': 1}),
     q('s42', 'Bunntonen', 'nokk', 'Nøkken i Prestebrønnen trenger en ny bue for å spille den djupeste låta.', 'Skaff nøkken et hvalbein, og møt ham ved Prestebrønnen på Klokkarøya om natta.', [{'give': ['talglys', 2]}, {'give': ['ambra', 1]}]),
     q('s43', 'En planke uten kvist', 'nisse', 'Skipsnissen Tønnes har funnet en planke i Terna som ikke hører til der.', 'Skaff Tønnes en planke og ei lefse, og møt ham på kaia i Vardhamna om natta.', [{'give': ['reparasjonssett', 2]}, {'sanity': 10}])]
for p in E.P:
    if p['id'] == 'nisse': p['if'] = {'time': 'natt'}
    if p['id'] in STILL: p['still'] = True
    if 'island' in p: p['sist'] = True     # stien hit lages etter de andre, så ingen gamle stier flytter seg

def skriv(dirs):
    for d in dirs:
        for fil, nye in (('npcs', E.P), ('quests', Q)):
            f = f'{d}/{fil}.json'; raa = open(f, encoding='utf-8').read(); ind = len(raa.split('\n')[1]) - len(raa.split('\n')[1].lstrip()) if '\n' in raa.strip() else None
            L = [p for p in json.loads(raa) if p['id'] not in {x['id'] for x in nye}] + nye
            json.dump(L, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=ind)
        for k, o in E.D.items(): json.dump(o, open(f'{d}/dialogues/{k}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    print(len(E.P), 'skapninger,', sum(len(t.split()) for o in E.D.values() for x in o['nodes'].values() for t in x['text']), 'ord'); skriv(sys.argv[1:])
