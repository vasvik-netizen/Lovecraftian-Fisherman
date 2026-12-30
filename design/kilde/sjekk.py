# Kontroll: referanser, avstander og tilfeldig gjennomspilling
import json,glob,os,random,math,sys
B=os.environ.get("UT","/mnt/project-files/design/data/")
L=lambda n:json.load(open(B+n+".json",encoding="utf8"))
isl={i["id"]:i for i in L("islands")};har={h["id"]:h for h in L("harbors")};npc={n["id"]:n for n in L("npcs")}
poi={p["id"]:p for p in L("pois")};fish={f["id"]:f for f in L("fish")};item={i["id"]:i for i in L("items")}
Q={q["id"]:q for q in L("quests")};note={n["id"]:n for n in L("notes")};end={e["id"] for e in L("endings")};game=L("game")
D={os.path.basename(p)[:-5]:json.load(open(p,encoding="utf8")) for p in glob.glob(B+"dialogues/*.json")}
err=[];sett=set();test=set();given=set();notes=set();started={game["start_quest"][0]}
things=set(fish)|set(item)
def C(c,w):
    if isinstance(c,list): [C(x,w) for x in c];return
    for k,v in c.items():
        if k in("flag","not_flag"): test.add((v,w))
        elif k=="flags": test.update((x,w) for x in v[1])
        elif k=="has" and v[0] not in things: err.append((w,"has",v))
        elif k=="quest" and v[1] not in [s["id"] for s in Q[v[0]]["stages"]]: err.append((w,v))
        elif k.startswith("quest_") and v not in Q: err.append((w,v))
        elif k=="visited" and v not in poi and v not in har: err.append((w,"visited",v))
        elif k=="any": C(v,w)
def E(es,w):
    for e in es or []:
        for k,v in e.items():
            if k=="set": sett.add(v)
            elif k in("give","take"):
                if v[0] not in things: err.append((w,k,v))
                if k=="give": given.add(v[0])
            elif k=="quest": started.add(v[0]); C({"quest":v},w)
            elif k=="note":
                notes.add(v)
                if v not in note: err.append((w,"note",v))
            elif k=="ending" and v not in end: err.append((w,v))
            elif k=="talk" and v not in D: err.append((w,v))
for d in list(npc.values())+list(poi.values()):
    C(d.get("if",{}),d["id"]);E(d.get("do"),d["id"])
    if "dialogue" in d and d["dialogue"] not in D: err.append(("mangler dialog",d["id"]))
    if d.get("harbor") and d["harbor"] not in har: err.append(d["id"])
    if d.get("harbor") and d.get("building") is not None and d["building"]>=len(har[d["harbor"]]["buildings"]): err.append(("bygning",d["id"]))
for n,d in D.items():
    seen=set();st=[s["node"] for s in d["start"]]
    for s in d["start"]: C(s.get("if",{}),n)
    if d["start"][-1].get("if"): err.append((n,"ingen fallback"))
    while st:
        k=st.pop()
        if k in seen: continue
        seen.add(k)
        if k not in d["nodes"]: err.append((n,"mangler node",k)); continue
        o=d["nodes"][k];E(o.get("do"),n)
        if not o["text"]: err.append((n,k,"tom"))
        for t in o["text"]:
            if t[0] in "-{#[": err.append((n,k,t))
        for c in o.get("choices",[]):
            C(c.get("if",{}),n+"."+k);E(c.get("do"),n)
            if c["goto"]: st.append(c["goto"])
    if set(d["nodes"])-seen: err.append((n,"unådd",set(d["nodes"])-seen))
for q in Q.values():
    E(q["reward"],q["id"])
    for s in q["stages"]:
        C(s["done_if"],q["id"]);E(s.get("do"),q["id"])
        for f in s.get("fish",{}):
            if f not in fish: err.append((q["id"],"fish",f))
        for k,v in s.get("marker",{}).items():
            if v not in {"npc":npc,"poi":poi,"harbor":har,"island":isl}[k]: err.append((q["id"],s["id"],k,v))
for f,w in test:
    if f not in sett: err.append(("flagg settes aldri",f,w))
print("Oppdrag som aldri starter:",set(Q)-started)
print("Notater som aldri gis:",set(note)-notes,"| flagg satt, ikke lest:",sett-{f for f,_ in test})
print("Oppdragsting som aldri gis:",[i for i in item if item[i]["kind"]=="quest" and i not in given])
for a in isl.values():
    if max(abs(a["x"]),abs(a["z"]))+a["radius"]>1500: err.append(("utenfor",a["id"]))
    for b in isl.values():
        if a["id"]<b["id"]:
            g=math.dist((a["x"],a["z"]),(b["x"],b["z"]))-a["radius"]-b["radius"]
            if g<120: err.append(("trangt",a["id"],b["id"],g))
sea=[p for p in poi.values() if "x" in p]
for p in sea:
    g=min((math.dist((a["x"],a["z"]),(p["x"],p["z"]))-a["radius"],a["id"]) for a in isl.values())
    if g[0]<30: err.append(("sjøsted for nær land",p["id"],round(g[0]),g[1]))
    for r in sea:
        if p["id"]<r["id"] and math.dist((p["x"],p["z"]),(r["x"],r["z"]))<60: err.append(("nære",p["id"],r["id"]))
print("FEIL:",len(err));[print("  ",e) for e in err]
# --- tilfeldig spiller: fisk og materialer kan alltid skaffes
class S: pass
def play(seed):
    r=random.Random(seed);s=S();s.f=set();s.i={};s.q={};s.done=set();s.v=set();s.m=game["start_money"];s.night=False;s.end=None
    def ok(c):
        if isinstance(c,list): return all(map(ok,c))
        for k,v in c.items():
            a={"flag":lambda:v in s.f,"flags":lambda:sum(x in s.f for x in v[1])>=v[0],"not_flag":lambda:v not in s.f,"has":lambda:s.i.get(v[0],0)>=v[1] or v[0] in fish or item.get(v[0],{}).get("kind")=="material",
             "money":lambda:True,"quest":lambda:s.q.get(v[0])==v[1],"quest_active":lambda:v in s.q,"quest_done":lambda:v in s.done,"quest_not":lambda:v not in s.q and v not in s.done,
             "time":lambda:(v=="natt")==s.night,"visited":lambda:v in s.v,"sanity_below":lambda:r.random()<.1,"any":lambda:any(map(ok,v)),"day":lambda:True,"caught":lambda:True}[k]()
            if not a: return False
        return True
    def do(es):
        for e in es or []:
            for k,v in e.items():
                if k=="set": s.f.add(v)
                elif k=="give": s.i[v[0]]=s.i.get(v[0],0)+v[1]
                elif k=="take": s.i[v[0]]=s.i.get(v[0],0)-v[1]
                elif k=="quest": 
                    if v[0] not in s.done: s.q[v[0]]=v[1]
                elif k=="ending": s.end=v
                elif k=="talk": talk(v)
    def talk(n):
        d=D[n];k=next(x["node"] for x in d["start"] if ok(x.get("if",{})))
        for _ in range(60):
            o=d["nodes"][k];do(o.get("do"))
            ch=[c for c in o.get("choices",[]) if ok(c.get("if",{}))]
            if o.get("choices") and not ch: raise Exception(("fast",n,k))
            if not ch or s.end: return
            c=r.choice(ch)
            if any("ending" in e and e["ending"]=="hjem" for e in c.get("do",[])) and r.random()<.98: return
            do(c.get("do"));k=c["goto"]
            if not k: return
    do([{"quest":game["start_quest"]}])
    for step in range(6000):
        ch=True
        while ch:
            ch=False
            for q,st in list(s.q.items()):
                g=next(x for x in Q[q]["stages"] if x["id"]==st)
                if ok(g["done_if"]):
                    ch=True;do(g.get("do"))
                    if g["next"]: s.q[q]=g["next"]
                    else: del s.q[q];s.done.add(q);do(Q[q]["reward"])
        if s.end: break
        s.night=r.random()<.4
        P=[("n",n) for n in npc.values() if ok(n.get("if",{}))]+[("p",p) for p in poi.values() if p["id"] not in s.v and ok(p.get("if",{})) and not(p.get("island")=="umaloya" and "umaloya_synlig" not in s.f)]
        t,o=r.choice(P)
        if o["id"]=="signe" and "umaloya_synlig" not in s.f: continue
        if t=="n": talk(o["dialogue"])
        else: s.v.add(o["id"]);do(o.get("do"))
    return s
from collections import Counter
R=[play(i) for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 60)]
print("Slutter:",Counter(x.end for x in R))
fin=Counter(q for x in R for q in x.done);print("Aldri fullført:",[q for q in Q if not fin[q]])
print("Stoppet i hovedoppdrag:",Counter(tuple(q+"."+v for q,v in x.q.items() if q[0]=="m") for x in R if not x.end))
print("Sluttspill med alle sideoppdrag:",max(len(x.done) for x in R),"av",len(Q))
W=sum(len(t.split()) for p in glob.glob(B+"**/*.json",recursive=True) for t in [open(p,encoding="utf8").read()])
print("ord ca.",W,"| dialognoder",sum(len(d["nodes"]) for d in D.values()))
sys.exit(bool(err))
