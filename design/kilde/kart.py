import json,math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
B="/mnt/project-files/design/data/";L=lambda n:json.load(open(B+n+".json",encoding="utf8"))
import glob
def font(sz,it=False):
    c=sorted(glob.glob("/usr/share/fonts/**/*",recursive=True))
    for k in (["LiberationSerif-Italic","DejaVuSerif-Italic"] if it else ["LiberationSerif-Regular","DejaVuSerif.ttf"]):
        for p in c:
            if k in p and p.endswith(("ttf","otf")): return ImageFont.truetype(p,sz)
    return ImageFont.truetype("DejaVuSerif.ttf",sz)
N=3000;r=random.Random(1911);S=(N-300)/3000
X=lambda x,z:(150+(x+1500)*S,150+(z+1500)*S)
im=Image.new("RGB",(N,N),"#e3d8bd");d=ImageDraw.Draw(im,"RGBA")
for _ in range(500):
    x,y,s=r.random()*N,r.random()*N,r.randint(30,260);d.ellipse([x-s,y-s*.7,x+s,y+s*.7],fill=(120,90,45,3))
im=im.filter(ImageFilter.GaussianBlur(20));d=ImageDraw.Draw(im,"RGBA")
ink=(43,42,51,255)
for i in range(0,3001,500):
    a=150+i*S;d.line([a,150,a,N-150],fill=(43,42,51,40),width=2);d.line([150,a,N-150,a],fill=(43,42,51,40),width=2)
isl=L("islands");poi=L("pois")
def blob(i,k):
    R=random.Random(i["seed"]);ph=[(R.random()*6.28,R.uniform(.03,.11)*(0.5+i["rough"])/(j**.5)) for j in range(1,9)]
    P=[]
    for a in range(0,360,3):
        t=math.radians(a);q=1+sum(A*math.sin((j+2)*t+p) for j,(p,A) in enumerate(ph))
        P.append(X(i["x"]+math.cos(t)*i["radius"]*q*k,i["z"]+math.sin(t)*i["radius"]*q*k))
    return P
def hidden(x,z): return z<-1130 and abs(x-100)<700
for i in isl:
    g=i["id"]=="umaloya"
    for k,a in((1.5,45),(1.3,70),(1.14,110)):
        if not g: d.line(blob(i,k)+blob(i,k)[:1],fill=(60,85,100,a),width=2)
    p=blob(i,1)
    if g:
        for j in range(0,len(p)-1,2): d.line([p[j],p[j+1]],fill=(140,47,36,170),width=4)
    else:
        d.polygon(p,fill=(196,180,138,255));d.line(p+p[:1],fill=ink,width=6,joint="curve")
        for _ in range(int(i["height"]*1.5)):
            t=r.random()*6.28;q=r.random()**.7*.72*i["radius"];x,y=X(i["x"]+math.cos(t)*q,i["z"]+math.sin(t)*q);l=r.randint(12,30)
            d.line([x,y,x+math.cos(t)*l,y+math.sin(t)*l],fill=(43,42,51,110),width=3)
f=font(30,True)
im2=im
fs=font(38,True);fb=font(66);ft=font(140)
used=[]
def lab(x,y,t,fo,fill):
    w=d.textlength(t,font=fo);h=fo.size
    for dx,dy in((22,-h/2),(-w-22,-h/2),(-w/2,22),(-w/2,-h-22),(22,h*.4),(-w-22,h*.4),(22,-h*1.4)):
        b=(x+dx,y+dy,x+dx+w,y+dy+h)
        if b[0]<160 or b[2]>N-160 or b[3]>N-160: continue
        if not any(b[0]<u[2]+6 and u[0]-6<b[2] and b[1]<u[3]+4 and u[1]-4<b[3] for u in used):
            used.append(b);d.rectangle([b[0]-4,b[1],b[2]+4,b[3]+6],fill=(227,216,189,185));d.text((b[0],b[1]),t,font=fo,fill=fill);return
used.append((1780,2510,2800,2830))
for i in isl:
    x,y=X(i["x"],i["z"]);w=d.textlength(i["name"],font=fb);y=y+(i["radius"]*S*1.25+45 if i["radius"]<100 else 0);b=(x-w/2,y-36,x+w/2,y+36);used.append(b)
    d.rounded_rectangle([b[0]-14,b[1]-4,b[2]+14,b[3]+8],12,fill=(227,216,189,215));d.text((x,y),i["name"],font=fb,fill=(140,47,36,255) if i["id"]=="umaloya" else ink,anchor="mm")
for h in L("harbors"):
    i=next(k for k in isl if k["id"]==h["island"]);t=math.radians(h["angle"]);x,y=X(i["x"]+math.sin(t)*i["radius"]*1.05,i["z"]-math.cos(t)*i["radius"]*1.05)
    d.ellipse([x-13,y-13,x+13,y+13],fill=(140,47,36,255),outline=ink,width=4);used.append((x-13,y-13,x+13,y+13))
for p in poi:
    if "x" in p:
        x,y=X(p["x"],p["z"])
        if p["id"]=="blanke_felt":
            d.ellipse([x-90,y-55,x+90,y+55],outline=(140,47,36,255),width=6);d.text((x,y),"?",font=fb,fill=(140,47,36,255),anchor="mm");used.append((x-90,y-55,x+90,y+55));lab(x+90,y,"Det blanke feltet",fs,(140,47,36,255));continue
        d.line([x-11,y-11,x+11,y+11],fill=ink,width=5);d.line([x-11,y+11,x+11,y-11],fill=ink,width=5);used.append((x-11,y-11,x+11,y+11));lab(x,y,p["name"].replace("Målepunkt: ",""),fs,ink)
d.line([X(-500,-1130)+(0,)][0][:2]+X(760,-1130),fill=(140,47,36,200),width=5) if 0 else None
for _ in range(1500):
    x,z=r.uniform(-1450,1450),r.uniform(-1450,1450)
    g=min(math.dist((x,z),(i["x"],i["z"]))-i["radius"]*1.55 for i in isl)
    if g<0 or z<-1090 and r.random()<.93 or hidden(x,z): continue
    n=int(6+g*.09+max(0,-z)*.03+r.random()*6);a,b=X(x,z)
    if any(u[0]-24<a<u[2]+24 and u[1]-20<b<u[3]+20 for u in used): continue
    used.append((a-28,b-22,a+28,b+22))
    d.text((a,b),str(n),font=f,fill=(43,42,51,105),anchor="mm")
d.rectangle([150,150,N-150,N-150],outline=ink,width=8);d.rectangle([128,128,N-128,N-128],outline=ink,width=3)
d.rectangle([1790,2520,2790,2815],fill=(227,216,189,235))
d.text((2290,2610),"NATTVÆRET",font=ft,fill=ink,anchor="mm")
d.text((2290,2735),"Tegnet av S. Aarvik, 1911. Rettet i går.",font=font(48,True),fill=(140,47,36,255),anchor="mm")
im=im.resize((1500,1500),Image.LANCZOS);im.save("/mnt/project-files/design/kart.png")
