# Проверка: оба кожуха поднимаются вверх от 0 до 29 мм мимо моторов, кронштейнов, проводов, досок; {} = не задевает
from kozh_lib import *
SH=Location((0,-373.55,0))
import os
k9=one("kozh09d.step"); k10=H(one("kozh10d.step"))
P=lambda n: import_step(n+".step")
G={}
kr=P("kron5");m=P("pokupnoe_motor_A");pe=P("perehodnik_A")
half={"krA":kr.moved(Location((20.2,0,0))),"krB":kr.moved(Location((-20.2,0,0))),"mA":m,"mB":m.moved(Location((-40.4,0,0))),"dA":P("disk_a4"),"dB":P("platforma_B"),"peA":pe,"peB":pe.moved(Location((-40.4,0,0)))}
for n,f in (("val","val_B"),("vt","vtulka_B"),("vm","vinty_m1")):
    if os.path.exists(f+".step"): half[n]=P(f)
for n,q in half.items(): G[n+"1"]=q; G[n+"2"]=H(q)
G["osn"]=P("osn7");G["bokl"]=P("bok5l");G["bokp"]=P("bok5p")
for n in("w_motory","w_motory2","w_knopki","w_stvol","w_shlejf","w_perehod"):
    if os.path.exists(n+".step"): G[n]=P(n)
G["plita"]=P("shema2_00").moved(SH)
st=P("stolbik_zad1");kn=P("pokupnoe_knopka1");le=P("lenta_kolco");d=P("doska");ro=P("rolik1")
for k in range(4):
    up=Location((0,14*k,0)); f=(lambda q:q.moved(up)) if k in(0,2) else (lambda q:q.moved(up).rotate(Axis((0,14*k,0),(0,0,1)),180))
    G["st%d"%k]=f(st);G["len%d"%k]=f(le);G["rol%d"%k]=f(ro);G["kn%d"%k]=kn.moved(up);G["dos%d"%k]=d.moved(up)
B={n:bb(q) for n,q in G.items()}
def scan(name,K,mir):
    for dy,dz in [(0,z) for z in (0,.5,1,2,3,4,6,8,10,12,14,16,18,20,22,24,26,29)]:
        q=K.moved(Location((0,dy,dz))); a=bb(q); r={}
        for n,t in G.items():
            t0=t
            if mir: t=H(t); c=bb(t)
            else: c=B[n]
            if any(a[i]>=c[i+3] or c[i]>=a[i+3] for i in range(3)): continue
            w=q&t; v=[x for x in (w.solids() if w else []) if x.volume>.02]
            if v: r[n]=(round(sum(x.volume for x in v),2),bb(max(v,key=lambda x:x.volume)))
        print(name,dy,dz,r,flush=True)
scan("porozhek",k9,False); scan("deka",k10,True)

o=G["osn"]
for n,t in G.items():
    if n=="osn" or any(bb(o)[i]>=B[n][i+3] or B[n][i]>=bb(o)[i+3] for i in range(3)): continue
    w=o&t; v=[x for x in (w.solids() if w else []) if x.volume>.02]
    if v: print("osn x",n,round(sum(x.volume for x in v),2),bb(max(v,key=lambda x:x.volume)))
v=Compound([P("vint_kozh_"+c) for c in "lpt"]); w=v&o; print("vint v osnovanii",round(w.volume,1)); w=v&k9; print("vint x kozh",sum(x.volume for x in w.solids()) if w else 0)
for n in ("mA1","peA1","dA1","krA1"): print(n,"zazor do osn",round(G[n].distance_to(o),2),"kozh",round(G[n].distance_to(k9),2))
