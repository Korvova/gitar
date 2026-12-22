# сечения сборки: python seclib.py out.png "x=-31" "z=3:-40,40,-60,100" ...
import os,sys,pickle
H0=os.path.dirname(os.path.abspath(__file__)); os.chdir(H0+"/conv")
from build123d import *
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SH=-373.55
def I(p,dy=0):
    return import_step(p+".step").moved(Location((0,dy,0)))
def R2(b): return b.rotate(Axis((0,21,0),(0,0,1)),180)
def me(sh):
    v,f=sh.tessellate(0.08,0.3); m=trimesh.Trimesh([[p.X,p.Y,p.Z] for p in v],f,process=True); return m
def build():
    o={}
    def a(n,b): o[n]=me(b)
    for n,s in (("plita","shema2_00"),("nizp","shema2_11"),("tol2","shema2_05"),("tol1","shema2_04"),("sal","shema2_01"),("motg","shema2_02"),("sh8","")):
        if s: a(n,I(s,SH))
    a("osn",I("osn7"));a("kozhp",I("kozh09d"));a("kozhd",I("kozh10d"))
    for n,s in (("motor","pokupnoe_motor_A"),("per","perehodnik_A"),("bokl","bok5l"),("bokp","bok5p"),("val","val_B"),("vt","vtulka_B"),("diskB","platforma_B")):
        b=I(s); 
        if n in("bokl","bokp"): a(n,b); continue
        a(n+"1",b); a(n+"2",R2(b))
        if n in("motor","per"): c=b.moved(Location((-40.4,0,0))); a(n+"B1",c); a(n+"B2",R2(c))
    st=I("stolbik_zad1"); kn=I("pokupnoe_knopka1"); le=I("lenta_kolco"); d=I("doska"); ro=I("rolik1")
    for k in range(4):
        up=Location((0,14*k,0)); f=(lambda q:q.moved(up)) if k in(0,2) else (lambda q:q.moved(up).rotate(Axis((0,14*k,0),(0,0,1)),180))
        a("st%d"%k,f(st));a("len%d"%k,f(le));a("rol%d"%k,f(ro));a("dos%d"%k,f(d)); a("kn%d"%k,kn.moved(up))
    for i in range(11): a("deka%02d"%i,I("deka%02d"%i))
    kr=I("shema2_08") if os.path.exists("shema2_08.step") else None
    pickle.dump(o,open("../asm.pkl","wb")); return o
if __name__=="__main__":
    if not os.path.exists("../asm.pkl"): O=build()
    else: O=pickle.load(open("../asm.pkl","rb"))
    ex="../extra.pkl"
    if os.path.exists(ex): O.update(pickle.load(open(ex,"rb")))
    A=sys.argv[2:]; fig,ax=plt.subplots(len(A),1,figsize=(16,8*len(A))); ax=np.atleast_1d(ax)
    cm=plt.get_cmap("tab20")
    for q,s in zip(ax,A):
        p,_,lim=s.partition(":"); c,v=p.split("="); i="xyz".index(c); n=[0,0,0]; n[i]=1; org=[0,0,0]; org[i]=float(v)
        u,w={"x":(1,2),"y":(0,2),"z":(1,0)}[c]
        L=[float(t) for t in lim.split(",")] if lim else None
        for j,(k,m) in enumerate(O.items()):
            if m.bounds[0][i]>org[i] or m.bounds[1][i]<org[i]: continue
            if L and (m.bounds[0][u]>L[1] or m.bounds[1][u]<L[0] or m.bounds[0][w]>L[3] or m.bounds[1][w]<L[2]): continue
            r=trimesh.intersections.mesh_plane(m,n,org)
            if not len(r): continue
            for seg in r: q.plot(seg[:,u],seg[:,w],color=cm(j%20),lw=1.2)
            q.text(*(np.clip(r[:,:,u].mean(),*(L[:2] if L else (-1e9,1e9))),np.clip(r[:,:,w].mean(),*(L[2:] if L else (-1e9,1e9)))),k,color=cm(j%20),fontsize=9)
        q.set_aspect("equal"); q.set_title(s); q.grid(alpha=.3); q.minorticks_on()
        if L: q.set_xlim(L[0],L[1]); q.set_ylim(L[2],L[3])
    plt.tight_layout(); plt.savefig(H0+"/"+sys.argv[1],dpi=70)
