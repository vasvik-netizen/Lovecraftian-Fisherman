"""Nye folk i Nattværet (30.12.2026): personer og samtaler. Kjør: python3 e_folk.py <datamappe> [flere]
Rører ikke dem som finnes fra før. Flagg herfra begynner med f_."""
import json, sys, os
def n(*t, c=None, do=None, sp=None):
    o = {'text': list(t)}
    if sp is not None: o['speaker'] = sp
    if do: o['do'] = do
    if c: o['choices'] = c
    return o
def v(t, g=None, **k):
    o = {'text': t}
    if 'hvis' in k: o['if'] = k['hvis']
    if 'do' in k: o['do'] = k['do']
    o['goto'] = g; return o
F = [v('Fortsett', 'hub')]
D = {}
P = []
def person(id, name, title, sted, start, noder, **k): P.append({'id': id, 'name': name, 'title': title, **sted, 'model': 'npc_' + id, 'dialogue': id, **k}); D[id] = {'start': start, 'nodes': noder}
H = lambda h, x, z, yaw: {'harbor': h, 'building': None, 'at': [x, z, yaw]}
S = lambda i, a, d: {'island': i, 'angle': a, 'dist': d}

person('lensmann', 'Lensmann Jens Aune', 'Politi, uten arrest', H('vardhamna', 10, 3, 25), [
    {'if': {'quest': ['m12', 's1']}, 'node': 'savnet'}, {'if': {'quest': ['m12', 's2']}, 'node': 'savnet'}, {'if': {'flag': 'nils_feil'}, 'node': 'gutten'}, {'node': 'hub'}], {
    'hub': n('Aune. Lensmann. Er det en anmeldelse, så ta den muntlig. Papiret blir vått.', c=[v('Hva står i boka di?', 'boka'), v('Hvor mange er savnet her?', 'savnede'), v('Har du sett søsteren min?', 'signe'), v('Mannen med de pene skoene, hva vet du om ham?', 'agent', hvis=[{'quest_done': 'm02'}, {'quest_not': 'm17'}]), v('Det står en våt mann ved kaia om natta.', 'vaat', hvis={'flag': 'f_vaat_sett'}), v('God vakt.')]),
    'boka': n('Ingenting. Det er med vilje.', 'Den forrige lensmannen skrev alt ned. Klokkeslett, høyde, hvilken veg de gikk. Han oppklarte hver eneste sak. Folk kom hjem i ukevis.', 'Etterpå ba kona hans meg om å brenne arkivet. Jeg brant det. Jeg beholdt boka, for den er god å holde i.', c=F),
    'savnede': n('Noen.', 'Du ville ha et tall. Det ville han fra Bergen også. Han fikk «noen», han skrev «ca. 30», og neste morgen lå det ei lue til på kaia.', c=F),
    'signe': n('En gang. Høsten 1911. Hun spurte om det var ulovlig å melde seg selv savnet på forhånd.', 'Jeg sa at jeg ikke fant noe om det. Jeg har lett siden.', c=F),
    'agent': n('Han har alle papirer i orden. Det er det jeg har på ham.', 'Folk har ikke alle papirer i orden. Jeg mangler selv fødselsattest.', c=F),
    'vaat': n('Han, ja. Jeg har spurt om navn og adresse. Han svarte «her» på begge.', 'Det er ikke forbudt å stå på ei kai. Bare ikke svar ham når han spør om det er djupt. Gi ham noe varmt og se en annen veg.', do=[{'set': 'f_vaat_raad'}], c=F),
    'savnet': n('Jeg har gått hver sti på holmen med lykt. Gutten er ikke på land.', 'Alle spør om jeg har en beskrivelse. Jeg har det. Magda ga meg den. Jeg spiste den opp.', c=[v('Spiste?', 'spiste'), v('Jeg finner ham.')]),
    'spiste': n('Hvis noen skulle finne den, mener jeg. Noen andre enn meg.', 'Finn ham sånn som han er. Ikke sånn som hun husker ham.'),
    'gutten': n('Nils er kommet hjem, sier du. Fint. Saken er lukket.', 'Han hilste på meg i dag. Han sa «god dag, lensmann Aune, 104 kilo». Det stemmer. Jeg har ikke fortalt det til noen.', c=[v('Fortsett', 'hub')])})

person('birger', 'Trebein-Birger', 'Pensjonert, på en måte', H('vardhamna', 'kai', 22, 200), [
    {'if': {'flag': 'f_birger_kaffe', 'time': 'natt'}, 'node': 'natt'}, {'node': 'hub'}], {
    'hub': n('Hei der! Kom nærmere. Nei, på den andre sida. Det øyet er bare til pynt.', c=[v('Hva skjedde med beinet?', 'beinet'), v('Og hånda?', 'haanda', hvis={'flag': 'f_birger_bein'}), v('Hvor er det fisk i dag?', 'fisk'), v('Du ser kald ut. Ta en kaffe.', 'kaffe', hvis=[{'has': ['kaffe', 1]}, {'not_flag': 'f_birger_kaffe'}], do=[{'take': ['kaffe', 1]}, {'set': 'f_birger_kaffe'}, {'give': ['tinnknapp', 1]}, {'sanity': 4}]), v('Ha det, Birger.')]),
    'beinet': n('Håkjerring! Nei, vent. I går var det en vinsj. Hva sa jeg til deg sist?', 'Jeg passer på å fortelle det forskjellig. Beinet mitt ligger der ute, skjønner du. Det er noen som gjerne vil vite hvem det passer til.', do=[{'set': 'f_birger_bein'}], c=F),
    'haanda': n('Den ga jeg bort. Det er sant, det der. Ikke skriv det ned.', 'Et menneske nede i vannet strakte opp ei hånd, og jeg tok den. Den holdt fast i ei hånd. Den ville ikke ha resten.', c=F),
    'fisk': n('Der måkene krangler. Der de sitter stille på rekke og ser samme veg, der skal du ikke være.', 'Og får du to som er helt like, så kast den ene. Ikke den du tror.', c=[v('Hvilken da?', 'hvilken'), v('Fortsett', 'hub')]),
    'hvilken': n('Den som ser på deg.', c=F),
    'kaffe': n('Åh. Varm. Se her, ta denne knappen. Den satt på jakka til han som holdt i hånda mi.', 'Jeg har spart på den i tilfelle han kommer og spør. Nå kan han spørre deg.', c=F),
    'natt': n('Hysj. Hør på planken der ute. Tre skritt og et dunk.', 'Det er min gange, det. Jeg sitter jo her.', c=[v('Skal vi gå inn?', 'inn'), v('Jeg hører ingenting.')]),
    'inn': n('Nei da. Den går aldri lenger enn til enden av kaia. Den har bare det ene beinet å øve med.', c=F)})

person('cornelia', 'Cornelia Bang', 'Fotograf fra Bergen', H('vardhamna', -9.5, 10, -30), [{'if': {'flag': 'f_bilde', 'not_flag': 'f_bilde_sett'}, 'node': 'ferdig'}, {'node': 'hub'}], {
    'hub': n('Stå der. Nei, der! Lyset her er helt umulig, og jeg elsker det.', c=[v('Hva fotograferer du?', 'hva'), v('Kan du ta et bilde av meg?', 'bilde', hvis={'not_flag': 'f_bilde'}, do=[{'set': 'f_bilde'}, {'hours': 1}]), v('Er det trygt å ta bilder av folk her?', 'trygt'), v('Når reiser du hjem?', 'hjem'), v('Lykke til.')]),
    'hva': n('Øyfolk. Et praktverk, sa forleggeren. «Mennesker ved havet.» Åtti plansjer.', 'Jeg har tatt bilder i tre uker. Alle ble gode. Det er bare det at det er ei dame bakerst på samtlige, og hun kommer nærmere.', c=[v('Hvem er hun?', 'dame'), v('Fortsett', 'hub')]),
    'dame': n('Jeg vet ikke. Hun har kamera.', c=F),
    'trygt': n('Presten sa nei, legen sa helst ikke, og hun med tavla skrev «NEI» så krittet knakk.', 'Et bilde er jo bare en veldig nøyaktig beskrivelse. Hva galt kan komme av det?', c=F),
    'bilde': n('Se inn i linsa. Tenk på noe du ikke har fortalt til noen. Sånn.', 'Magnesiumet blusser. Et øyeblikk står dere stille alle sammen: du, Cornelia og kaia.', 'Kom tilbake når du har vært en tur ute, så har jeg fremkalt det.'),
    'ferdig': n('Her er du. Det er et godt bilde. Du ser ut som deg selv, men litt tidligere.', 'Men hånda på skulderen din, hvem sin er den? Du sto jo alene.', do=[{'set': 'f_bilde_sett'}, {'sanity': -4}], c=[v('Brenn plata.', 'brenn', do=[{'sanity': 8}]), v('Ta vare på den.', 'behold', do=[{'give': ['solvskilling', 1]}])]),
    'brenn': n('Synd. Ja vel. Hun holder fyrstikken mot kanten, og glasset sprekker med en lyd som ligner et sukk.', 'Å! Nå ble det faktisk litt varmere her.', c=F),
    'behold': n('Da stiller jeg den ut. Her, ta denne. Folk pleier å gi modellen noe.', 'Får du en merkelig følelse av å bli holdt fast, er det bare papiret som krymper.', c=F),
    'hjem': n('Med neste postbåt. Jeg har sagt det hver uke. Så kommer det et nytt lys.', c=F)})

person('vaat', 'Den våte mannen', 'Venter', H('vardhamna', 'kai', 1.5, 0), [{'if': {'flag': 'f_vaat_sett'}, 'node': 'igjen'}, {'node': 'forste'}], {
    'forste': n('Ytterst på kaia står det en mann. Det drypper av ham, men planken under ham er tørr.', '«Er det djupt her?»', do=[{'set': 'f_vaat_sett'}], c=[v('Si at det er nok.', 'nok', do=[{'sanity': 3}]), v('Si et tall.', 'tall', do=[{'sanity': -10}]), v('Gi ham kokekaffe.', 'kaffe', hvis={'has': ['kaffe', 1]}, do=[{'take': ['kaffe', 1]}]), v('Gå baklengs mot land.', do=[{'sanity': -2}])]),
    'igjen': n('Han har stått der siden sist. Hatten er like våt.', '«Er det djupt her?»', c=[v('Si at det er nok.', 'nok'), v('Si et tall.', 'tall', do=[{'sanity': -10}]), v('Gi ham kokekaffe.', 'kaffe', hvis={'has': ['kaffe', 1]}, do=[{'take': ['kaffe', 1]}]), v('Gå.')]),
    'nok': n('«Nok,» sier han. Han smaker på ordet. Han virker nesten lettet.', '«De andre sa det samme.»'),
    'tall': n('Han nikker og flytter munnen etter tallet, uten lyd, flere ganger.', 'Under kaia svarer noe med det samme tallet. Så med ett høyere.'),
    'kaffe': n('Han holder koppen med begge hender. Det slutter å dryppe.', '«Var den alltid så varm?» spør han. «Det hadde ingen skrevet opp.»', 'Neste gang du ser etter, står koppen igjen på kaikanten, tom og skylt.', do=[{'set': 'f_vaat_borte'}, {'sanity': 10}, {'give': ['lommeur', 1]}])}, **{'if': [{'time': 'natt'}, {'quest_done': 'm02'}, {'not_flag': 'f_vaat_borte'}]})

person('ragna', 'Ragna Slettvoll', 'Harpunér', H('skjelvika', 11, 14, 20), [{'node': 'hub'}], {
    'hub': n('Slettvoll. Jeg skjøt hval til det ikke var mer hval. Hva skjøt du?', c=[v('Hva jakter du på nå?', 'naa'), v('Hva er det med folkene på fabrikken?', 'fabrikk'), v('Kan man skade det som er der ute?', 'skade'), v('Hvordan fikk du arrene?', 'arr'), v('Jeg har fanget ei håkjerring.', 'haakjerring', hvis=[{'caught': 'haakjerring'}, {'not_flag': 'f_ragna_hai'}], do=[{'set': 'f_ragna_hai'}, {'give': ['hvalbein', 2]}]), v('Ha det.')]),
    'naa': n('Ingenting. Jeg står her med harpunen fordi folk blir rolige av det.', 'Selv blir jeg rolig av at linja sitter fast i kaia, og ikke i meg.', c=F),
    'fabrikk': n('Jeg seilte med to av dem på «Solglimt». Isak og en til. Isak skyldte meg elleve kroner.', 'Nå går han forbi meg hver morgen, og jeg spurte om pengene. Han betalte. Isak ville aldri ha betalt.', c=F),
    'skade': n('Alt kan skades. Det er ikke det det kommer an på.', 'Jeg satte jern i noe vest for Hvalgrava i 1922. Det gikk rett inn, som i smør, og så begynte det å dra. Ikke bort. Det dro meg inntil seg. Det trodde jeg ville ha tak i det.', 'Jeg kappet lina. Jeg har dårlig samvittighet for det ennå. Er ikke det merkelig?', c=F),
    'arr': n('Lina røk. To ganger. Ansiktet mitt er det eneste stedet på denne øya der noe ikke er symmetrisk, og jeg har tenkt å beholde det.', c=F),
    'haakjerring': n('Alene? I den båten?', 'Ta disse. Bein fra den siste jeg tok. Jeg har ikke fått meg til å selge dem.', c=F)})

person('skift', 'Nummer Sytten', 'Skiftet fra «Solglimt»', H('skjelvika', -8, 15, 0), [{'if': {'flag': 'f_isak'}, 'node': 'isak'}, {'node': 'hub'}], {
    'hub': n('God morgen. Skiftet begynner klokka seks. Skiftet slutter klokka seks.', c=[v('Hva heter du?', 'navn'), v('Hva har du i matboksen?', 'boks'), v('Når har du fri?', 'fri'), v('Ragna sier at Isak skyldte henne elleve kroner.', 'ragna', do=[{'set': 'f_isak'}, {'sanity': -3}]), v('God vakt.')]),
    'navn': n('Sytten.', 'Han sier det som om det er et helt vanlig navn. Så venter han, høflig, på at du skal si hva du heter i tall.', c=F),
    'boks': n('Han åpner den. Den er tom og veldig ren.', '«Middag,» sier han.', c=F),
    'fri': n('Jeg hadde fri 14. mars 1920. Vi skulle på fest.', 'Det var pent vær. Det står at det var pent vær.', c=F),
    'ragna': n('Isak betalte. Elleve kroner, 2. mai.', 'Han står stille litt for lenge.', '«Isak ville ikke betale,» sier han så. «Hvorfor vet jeg det? Det står ikke på arket.»', c=[v('Hva mer står ikke på arket?', 'mer'), v('Glem det.', 'hub')]),
    'mer': n('At det luktet appelsin om bord. Noen hadde kjøpt appelsiner til festen.', 'Fløyta går. Han lukker munnen, retter lua og begynner å gå på stedet.', do=[{'sanity': 5}]),
    'isak': n('God morgen. Skiftet begynner klokka seks.', 'Så lener han seg fram, og for første gang ser han på deg med ett øye litt mer enn det andre. «Appelsin,» hvisker han.', c=[v('Appelsin, Isak.', None, do=[{'sanity': 2}]), v('Fortsett', 'hub')])})

person('oline', 'Oline Krok', 'Likkone', H('klokkarhamna', -11, 6, -30), [{'if': {'quest_done': 'm10', 'not_flag': 'f_oline_natt'}, 'node': 'etter'}, {'node': 'hub'}], {
    'hub': n('Kom nærmere, så jeg får se hendene dine. Gode hender. De kommer til å bli lette å vaske.', c=[v('Hva gjør du her?', 'hva'), v('Vasker du dem som kommer tilbake også?', 'tilbake'), v('Kan du vaske av meg det jeg har sett?', 'vask', do=[{'sanity': 12}, {'hours': 2}]), v('Hva er i fatet?', 'fat'), v('Ikke ennå, takk.')]),
    'hva': n('Jeg vasker de døde og grer dem i håret. Noen må gjøre det. Det er et stille arbeid, og folk klager aldri.', 'Ikke før i 1912. Da var det en som sa at vannet var kaldt.', c=F),
    'tilbake': n('En gang. Jeg skulle bare tørke av ham i ansiktet.', 'Vannet ble ikke skittent. Skjønner du? Alle mennesker er litt skitne. Bak ørene i hvert fall.', c=F),
    'vask': n('Hun legger ei kald klut over øynene dine og nynner. Vannet i fatet blir mørkere og mørkere, og du blir lettere.', '«Sånn. Dette tømmer jeg på land. Aldri i sjøen, for da leser den det.»', c=F),
    'fat': n('Regnvann. Bare regnvann. Det har ikke rukket å ligge noe sted og tenke.', c=F),
    'etter': n('Du var i kirka i natt. Du lukter røkelse og tang.', 'Jeg var der ikke. Jeg sto ute og telte skoene deres. Unnskyld, jeg så på skoene deres. Det var ett par som pekte feil veg.', do=[{'set': 'f_oline_natt'}, {'give': ['talglys', 1]}], c=[v('Hvem sine?', 'sko'), v('Takk for lyset.', 'hub')]),
    'sko': n('De sto under benken din.', c=F)})

person('tormod', 'Tormod Hauge', 'Graver', H('klokkarhamna', 9, 2, 25), [{'if': {'quest_done': 's11'}, 'node': 'fylt'}, {'node': 'hub'}], {
    'hub': n('Mannen er så stor at han må bøye seg for å se under sin egen hatt.', '«Mm,» sier han. «Skal du ha ei grav?»', c=[v('Hvorfor er gravene så korte?', 'korte'), v('Hvem grov den lange?', 'lang', hvis={'visited': 'lang_grav'}), v('Er det tungt arbeid?', 'tungt'), v('Hva heter jentene i kirkegården?', 'blomst'), v('Ikke i dag.')]),
    'korte': n('Havet gir tilbake støvler. Og litt til. Jeg graver etter det som er. Det er dumt å grave for mye.', 'Mor sa alltid det. Grav ikke mer hull enn du har noe å legge i.', c=F),
    'lang': n('Jeg. I tre netter. Presten holdt lykta.', 'Da jeg kom opp og så på den, var den elleve meter. Jeg hadde bare gravd ti. Jeg er ikke flink med tall, men jeg er flink med hull.', c=F),
    'tungt': n('Nei. Jord er snill. Den vil fylle hullet igjen med en gang. Det er vannet som ikke vil.', c=F),
    'blomst': n('Lyng. Røsslyng, klokkelyng. Jeg kaller den ene Ingrid. Du må ikke si det til noen.', c=[v('Jeg lover.', 'lover', hvis={'not_flag': 'f_tormod'}, do=[{'set': 'f_tormod'}, {'give': ['lefse', 1]}, {'sanity': 3}]), v('Fortsett', 'hub')]),
    'lover': n('Han ser på deg lenge. Så tar han ei lefse ut av hatten og gir deg halvparten. Det er den største halvparten.', c=F),
    'fylt': n('Den er full nå, den lange. Den passet. Jeg burde være glad for det.', 'Om natta er det som om noen snur seg der nede. Veldig forsiktig, så de ikke skal vekke meg.', c=[v('Går det bra, Tormod?', 'bra'), v('Fortsett', 'hub')]),
    'bra': n('Ja da. Jeg synger litt for den. Da ligger den stille. Den er nok bare ikke vant til å ha sengetid.', c=F)})

person('maren', 'Maren', 'Barn, mye på flåten', H('flatehamna', -5, 12, -20), [{'if': [{'quest_done': 'm13'}, {'not_flag': 'f_maren_nils'}], 'node': 'nils'}, {'node': 'hub'}], {
    'hub': n('Se! Denne heter Odd. Han går sidelengs fordi han er sjenert.', c=[v('Hvor gammel er du?', 'gammel'), v('Hei, Odd.', 'odd', hvis={'not_flag': 'f_odd'}, do=[{'set': 'f_odd'}, {'sanity': 6}]), v('Hvem leker du med her?', 'leker'), v('Hvem har laget krona di?', 'krone'), v('Ha det, dere to.')]),
    'gammel': n('Større enn i fjor og mindre enn Knut.', 'Du spør rart. Er du fra land?', c=F),
    'odd': n('Krabba løfter ei klo. Det kan være en hilsen.', '«Han liker deg! Han liker nesten ingen. Han likte ikke den andre som så ut som deg.»', c=[v('Hvilken andre?', 'andre'), v('Fortsett', 'hub')]),
    'andre': n('Den i den grønne båten. Den vinket, men den gjorde det med feil hånd først.', c=F),
    'leker': n('Gjemsel. Med den under flåten. Den er kjempeflink til å lete, men den finner oss aldri, for vi sier ikke hvor mange vi er.', 'Den blir lei seg da. Så synger Sanna for den, og så går det over.', c=F),
    'krone': n('Jeg. Den er av tang. Når den tørker, må jeg være vanlig igjen.', c=F),
    'nils': n('Er det sant at det var to Nils på skjæret? Og du måtte velge?', 'Jeg ville ha tatt med begge. Så kunne de ha lekt sammen.', do=[{'set': 'f_maren_nils'}], c=[v('Det var ikke plass i båten.', 'plass'), v('Den ene var ikke Nils.', 'ikke')]),
    'plass': n('Det er det voksne alltid sier.', c=F), 'ikke': n('Nei. Men den ville jo så gjerne.', c=F)})

person('knut', 'Knut Floa', 'Tangskjærer og flåtebygger', H('flatehamna', 10, 7, 30), [{'node': 'hub'}], {
    'hub': n('Hei, hei. Tråkk bare på. Den flyter så lenge du ikke lurer på det.', c=[v('Hvordan bygger du uten å måle?', 'bygger'), v('Hva er kappa di laget av?', 'kappe'), v('Har du te?', 'te', hvis={'not_flag': 'f_knut_te'}, do=[{'set': 'f_knut_te'}, {'give': ['tarete', 2]}]), v('Hva er taremennene?', 'menn'), v('Så du Signe her?', 'signe'), v('Ha det, Knut.')]),
    'bygger': n('Jeg legger en stokk. Så legger jeg en til som liker den første. Når jeg har lyst på middag, er flåten ferdig.', 'Det kom en ingeniør en gang og regnet ut at den ikke kunne bære. Da sank den. Vi måtte be ham dra før vi fikk den opp igjen.', c=F),
    'kappe': n('Sukkertare. Den holder deg våt i regnet og tørr i sjøen. Man venner seg til det.', 'Og nedenfra ser man ut som bunn. Det er greit å se ut som noe det ikke er verdt å telle.', c=F),
    'te': n('Ta med. Den smaker som å bli tilgitt av en fjøs.', c=F),
    'menn': n('Pynt.', 'Han klør seg lenge i skjegget.', '«Vi setter dem ut når noen er borte. Da er det alltid noen hjemme, hvis det skulle komme en og se etter.»', c=F),
    'signe': n('Hun hjalp meg med en fortøyning. Fin knute. Den sitter ennå.', 'Hun lo så høyt at terna lettet. Det har jeg ikke hørt fra noen som måler, verken før eller siden.', c=F)})

person('tuva', 'Tuva Rask', 'Importør', H('kroghs_vrak', 8, 9, 20), [{'node': 'hub'}], {
    'hub': n('Rask heter jeg, og rask er jeg. Er du fra tollen? Nei. Tollen har bedre støvler.', c=[v('Hva har du å selge?', None, do=[{'open': 'store'}]), v('Hvor kommer varene fra?', 'varer'), v('Hvordan seiler du her om natta?', 'natta'), v('Er kista på Vardholmen din?', 'kista', hvis={'visited': 'jarnkista'}), v('Hvorfor holder du til hos Krogh?', 'krogh'), v('Vi har ikke snakket sammen.', 'ikke')]),
    'varer': n('Holland, Skottland, og et sted som ikke er noe av delene.', 'Der betaler de godt for vanlige ting. En kam. Ei brukt skje. De vil bare vite hvordan man bruker dem.', c=[v('Hvem er «de»?', 'de'), v('Fortsett', 'hub')]),
    'de': n('Pene folk. Våte ermer. Jeg spør ikke, og jeg snur meg ikke når jeg ror derfra.', c=F),
    'natta': n('Uten lys, uten lodd og med ei flaske under tofta. Den er ikke til meg.', 'Når båten stanser og det ikke er vind, heller jeg en skvett over ripa og sier «skål, gamle ven». Så slipper den. Den har aldri prøvd å drikke igjen. Det er mer enn jeg kan si om Krogh.', c=F),
    'kista': n('Kiste? Hvilken kiste? Var det noe igjen i den?', 'Magda tar halvparten, Halvard ser en annen veg, og fyret blinker akkurat når det skal. Det kaller jeg et samfunn.', c=F),
    'krogh': n('Han snakker så mye at ingen legger merke til meg. Og vraket hans står på høykant, så ingen vet hvilken dør som er ut.', c=F),
    'ikke': n('Hvem?', do=[{'sanity': 1}])})

person('aslak', 'Aslak', 'Fyrbøter på D/S «Fremad»', H('kroghs_vrak', -9, 6, -20), [{'if': {'quest_done': 'm14'}, 'node': 'sett'}, {'node': 'hub'}], {
    'hub': n('Endelig noen fra dekk! Si til maskinisten at trykket holder. Jeg har fyrt hele vakta.', 'Ovnen han står ved, er ei rusten tønne. Den er kald.', c=[v('Hvilken vakt?', 'vakt'), v('Når går dere til land?', 'land'), v('Vet Krogh at du er her?', 'krogh'), v('Skipet ditt har sunket, Aslak.', 'sunket', do=[{'sanity': -3}]), v('Jeg skal hilse.')]),
    'vakt': n('Hundevakta. Den er litt lang i natt.', 'Han tørker seg i panna. Sotet blir ikke borte. Det er malt på, helt jevnt.', c=F),
    'land': n('I Bergen fjortende desember. Mor møter meg på kaia. Hun har grønn kåpe.', 'Eller. Det står grønn. Jeg ser den liksom ikke for meg.', c=F),
    'krogh': n('Reidar? Han er lempergutt. Nitten år og full av prat.', 'Det kom en gammel mann hit i går og gråt. Han lignet litt på ham.', c=F),
    'sunket': n('Nei.', 'Han skuffer litt til, tomt skuffeblad mot tom tønne.', '«Hvis det hadde sunket, ville jeg ha skrevet det ned. Vi skriver ned alt. For sikkerhets skyld.»', c=F),
    'sett': n('Du har vært om bord. Jeg så lykta di på dørken.', 'Lå det noen i køya mi? Tredje fra skottet?', c=[v('Nei. Den var redd opp.', 'tom', do=[{'sanity': 2}]), v('Ja. Du.', 'du', do=[{'sanity': -5}]), v('Fortsett', 'hub')]),
    'tom': n('Bra. Da er det ledig til neste vakt.', 'Han smiler for første gang. Han har kull mellom tennene. Det kan ikke ha stått på noe ark.', c=F),
    'du': n('Han nikker sakte.', '«Sov jeg godt?»', c=F)})

person('nummer_fire', 'Nummer Fire', 'Målekvinne', H('nullkaia', -8, 8, 0), [{'node': 'hub'}], {
    'hub': n('God dag. De står 214 centimeter fra meg. Det er 14 for mye til en samtale.', c=[v('Du er veldig høy.', 'hoy'), v('Hva måler du?', 'maaler'), v('Hvem var du før?', 'for'), v('Vet du hva Nummer Ni synger på?', 'ni', hvis={'quest_done': 's19'}), v('Jeg går nå.', 'gaar')]),
    'hoy': n('Jeg var 168. Det ble skrevet med utydelig skrift.', 'De som leste arket, valgte det høyeste tallet. Det er alltid tryggest å ha litt ekstra.', c=F),
    'maaler': n('Vannstanden ved kaia, 96 ganger i døgnet.', 'Den er null. Den skal være null. En gang var den en halv, og da gikk kapteinen ut i strandkanten og snakket med den til den ga seg.', c=F),
    'for': n('Syerske. Det var et målebånd på bildet, og derfor fikk jeg denne stillingen.', 'Av og til våkner jeg og har sydd igjen vinduet.', c=F),
    'ni': n('Ja. Jeg har målt det. Det er 40 cent under tonen.', 'Hun strekker ut den lange hånda og retter på kragen din. Det kjennes nesten som omsorg.', '«Ikke si det til ham.»', do=[{'sanity': 4}], c=F),
    'gaar': n('Det er 41 skritt til kaia. For Dem. For meg er det 23.')})

person('severin', 'Severin Lie', 'Karttegner, strøket av lista', H('nullkaia', 12, 9, 25), [{'if': {'quest_active': 'm19'}, 'node': 'slutt'}, {'node': 'hub'}], {
    'hub': n('Vent. Ikke si noe. Ulljakke, tjære, dårlig søvn. Du må være Aarvik.', c=[v('Hvordan tegner du når du ikke ser?', 'tegner'), v('Hvorfor er du strøket av lista?', 'lista'), v('Er det du som har støpt kartet i bly?', 'bly'), v('Kan jeg kjenne på det?', 'kjenne', hvis={'not_flag': 'f_severin'}, do=[{'set': 'f_severin'}, {'give': ['dypblyet', 1]}, {'sanity': -3}]), v('Ha det, Lie.')]),
    'tegner': n('Med fingrene. Bly er mykt og husker godt. Litt for godt.', 'Jeg var ikke blind da jeg begynte. Jeg så på det ferdige kartet i en hel natt. Om morgenen var det mørkt, og kartet hadde fått to små groper som ikke var der før.', c=F),
    'lista': n('Kapteinen sier at de er to her, og så numrene. Jeg har spist middag med ham hver søndag i elleve år.', 'Han strøk meg da jeg sluttet å se. Det var kanskje det snilleste han har gjort. Den kan ikke finne meg nå. Det kan ikke han heller, og det er litt ensomt.', c=F),
    'bly': n('Ja. Hver stein. Jeg er stolt av det, og jeg skulle ønske at jeg hadde blitt baker.', c=F),
    'kjenne': n('Gi meg fingeren. Der er Vardholmen. Der er Halvards trapp, og der er du.', 'Under fingertuppen din er det en liten klump. Den er varm, og den flytter seg når du puster.', '«Ta denne biten. Den falt av i natt. Jeg vet ikke hvor den hører hjemme, og det har aldri skjedd før.»', c=F),
    'slutt': n('Blyet er blitt varmt i dag. Hele kartet. Det bøyer seg på midten, som når noen reiser seg opp under et teppe.', 'Hva du enn gjør der ute, så gjør det litt unøyaktig. For min skyld.', c=[v('Jeg skal prøve.', None, do=[{'sanity': 5}]), v('Fortsett', 'hub')])})

person('enok', 'Enok', 'Bor på Sørskjeret', S('sorskjeret', 30, .45), [{'if': {'not_flag': 'f_enok'}, 'node': 'forste'}, {'if': {'time': 'natt'}, 'node': 'natt'}, {'node': 'hub'}], {
    'forste': n('En mann reiser seg fra steinen. Du trodde at han var steinen.', '«Er du ekte?» roper han. «Si noe dumt!»', do=[{'set': 'f_enok'}], c=[v('Jeg har glemt å ta med niste.', 'dumt', do=[{'sanity': 4}]), v('Jeg er helt ekte.', 'ekte'), v('Måse.', 'dumt', do=[{'sanity': 4}])]),
    'dumt': n('Ha! Ja. Sånt finner de ikke på. De er så fornuftige, de andre som kommer hit.', c=F),
    'ekte': n('Det er akkurat det de sier.', 'Han ser på deg lenge. Så klyper han deg i armen, og du sier au. Det virker som det holder.', c=F),
    'hub': n('Sett deg. Det er vått overalt, så du kan sitte hvor du vil.', c=[v('Hvor lenge har du bodd her?', 'lenge'), v('Hvem tenner lykta når den slukner?', 'lykta'), v('Hvem er «de andre»?', 'andre'), v('Jeg har med kokekaffe.', 'kaffe', hvis=[{'has': ['kaffe', 1]}, {'not_flag': 'f_enok_kaffe'}], do=[{'take': ['kaffe', 1]}, {'set': 'f_enok_kaffe'}, {'give': ['glasskule', 1]}]), v('Pass på deg selv.')]),
    'lenge': n('Siden jeg gikk i land for å tisse. Så dro båten.', 'De trodde de hadde med alle. De telte jo. Tallet stemte. Jeg lurer av og til på hvem det var som ble med hjem til kona mi.', c=F),
    'lykta': n('Ikke jeg. Jeg har min egen. Lar du den store stå slukket, kan du høre hva de sier.', 'Halvard sender alltid noen med olje til slutt. Han er snill. Han vet ikke at jeg er her. Ikke si det, for da kommer noen og henter meg, og det er ikke sikkert at det er folk.', c=F),
    'andre': n('De som øver. De kommer opp på skjæret når det er stille, sitter på rad og prøver ut ansikter.', 'En av dem får det til nå. Den øver på deg.', do=[{'sanity': -2}], c=F),
    'kaffe': n('Kaffe! Å, du store. Den lukter som en tirsdag.', 'Ta kula. Den kom drivende i vår. Det er noe inni som banker, men det er høflig, og bare om kvelden.', c=F),
    'natt': n('Hysj. Ned med lykta. Ser du dem der ute?', 'Først ser du ingenting. Så ser du at bølgene bryter mot noe som står i vannet, på rad, og ser hit.', do=[{'sanity': -3}], c=[v('Hva vil de?', 'vil'), v('Jeg går tilbake til båten.')]),
    'vil': n('Se hvordan vi sitter. Hvordan vi holder koppen.', 'Så jeg sitter litt feil. Hver kveld. Prøv, du også. Hvis nok folk sitter feil, blir det aldri noe av dem.', c=[v('Sitt litt feil.', None, do=[{'sanity': 6}])])})

STILL = ('anton', 'nummer_ni', 'olsen', 'vaat', 'skift', 'nummer_fire')
def skriv(dirs):
    for p in P:
        if p['id'] in STILL: p['still'] = True
    for d in dirs:
        os.makedirs(d + '/dialogues', exist_ok=True); L = json.load(open(d + '/npcs.json', encoding='utf-8')); nye = {p['id'] for p in P}
        L = [p for p in L if p['id'] not in nye]
        M = {'lykt': 'npc_lyktekona', 'to_nilser': 'npc_nils'}
        for p in L:
            p['model'] = M.get(p['id'], 'npc_' + p['id']); p.pop('tint', None)
            if p['id'] in STILL: p['still'] = True
            if p['id'] == 'to_nilser': p['twin_model'] = 'npc_nils_feil'
        json.dump(L + P, open(d + '/npcs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for k, o in D.items(): json.dump(o, open(f'{d}/dialogues/{k}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    for k, o in D.items():
        ids = set(o['nodes']); seen = set(); q = [s['node'] for s in o['start']]
        while q:
            x = q.pop(); assert x in ids, (k, x)
            if x in seen: continue
            seen.add(x); q += [c['goto'] for c in o['nodes'][x].get('choices', []) if c['goto']]
        assert seen == ids, (k, ids - seen)
    print(len(P), 'folk,', sum(len(o['nodes']) for o in D.values()), 'noder,', sum(len(t.split()) for o in D.values() for x in o['nodes'].values() for t in x['text']), 'ord'); skriv(sys.argv[1:])
