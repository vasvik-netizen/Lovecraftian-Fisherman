import re, json, os
OUT=os.environ.get("UT","/mnt/project-files/design/data/")
def cond(s):
    out=[]
    for p in [x.strip() for x in (s or "").split("&") if x.strip()]:
        neg=p[0]=="!"; p=p.lstrip("!"); t,_,r=p.partition(":")
        if "|" in p: d={"any":[cond(x) for x in p.strip("()").split("|")]}
        elif t=="flag": d={"not_flag" if neg else "flag":r}; neg=False
        elif t=="minst": n,_,l=r.partition(":"); d={"flags":[int(n),l.split(",")]}
        elif t=="has": i,_,n=r.partition("*"); d={"has":[i,int(n or 1)]}
        elif t=="q": d={"quest":r.split(".")}
        elif t=="qa": d={"quest_active":r}
        elif t=="qd": d={"quest_done":r}
        elif t=="qn": d={"quest_not":r}
        elif p in("natt","dag"): d={"time":p}
        elif t=="day": d={"day":int(r)}
        elif t=="money": d={"money":int(r)}
        elif t=="caught": d={"caught":r}
        elif t=="seen": d={"visited":r}
        elif t=="gal": d={"sanity_below":int(r)}
        else: raise ValueError("vilkår "+p)
        assert not neg,"kan ikke negere "+p
        out.append(d)
    m={}
    for d in out:
        if set(d)&set(m): return out
        m.update(d)
    return m
def eff(s):
    out=[]
    for p in [x.strip() for x in (s or "").split(";") if x.strip()]:
        t,_,r=p.partition(":")
        if p[0]=="+": d={"set":p[1:]}
        elif p[0]=="-": d={"clear":p[1:]}
        elif t in("give","take"): i,_,n=r.partition("*"); d={t:[i,int(n or 1)]}
        elif t=="q": d={"quest":r.split(".")}
        elif t in("kr","forstand","skrog","timer"): d={{"kr":"money","forstand":"sanity","skrog":"hull","timer":"hours"}[t]:int(r)}
        elif t in("note","open","ending","event","sound"): d={t:r}
        elif t=="msg": d={"message":r.strip()}
        else: raise ValueError("virkning "+p)
        out.append(d)
    return out
def dialogues(src):
    res={}
    for blk in re.split(r"^== ",src,flags=re.M)[1:]:
        head,_,body=blk.partition("\n"); name=head.strip(); start=[]; nodes={}; cur=None
        for ln in body.split("\n"):
            ln=ln.strip()
            if not ln: continue
            if ln.startswith("? "):
                c,_,n=ln[2:].rpartition("->"); c=c.strip(); d={}
                if c: d["if"]=cond(c)
                d["node"]=n.strip(); start.append(d); continue
            if ln.startswith("# "):
                k=ln[2:].strip(); assert k not in nodes,(name,k); cur=nodes[k]={"text":[]}; continue
            if ln.startswith("- "):
                m=re.fullmatch(r"- (.*?)(?:\s*\[(.*?)\])?(?:\s*\{(.*?)\})?\s*->\s*(\w+)",ln); assert m,(name,ln)
                x,c,e,g=m.groups(); d={"text":x}
                if c: d["if"]=cond(c)
                if e: d["do"]=eff(e)
                d["goto"]=None if g=="slutt" else g
                cur.setdefault("choices",[]).append(d)
            elif ln.startswith("{"): cur["do"]=eff(ln.strip("{}"))
            elif ln.startswith("-> "): cur["choices"]=[{"text":"Fortsett","goto":ln[3:].strip()}]
            elif ln.startswith("@"):
                if cur["text"]:
                    k2=k+"_x"
                    while k2 in nodes: k2+="x"
                    cur["choices"]=[{"text":"Fortsett","goto":k2}]; cur=nodes[k2]={"text":[]}
                if ln[1:].strip()!=name: cur["speaker"]=ln[1:].strip()
            else: cur["text"].append(ln)
        assert name not in res; res[name]={"start":start,"nodes":nodes}
    return res
def save(name,data):
    p=OUT+name+".json"; os.makedirs(os.path.dirname(p),exist_ok=True)
    s=json.dumps(data,ensure_ascii=False,indent=1)
    if not os.path.exists(p) or open(p,encoding="utf8").read()!=s: open(p,"w",encoding="utf8").write(s)
