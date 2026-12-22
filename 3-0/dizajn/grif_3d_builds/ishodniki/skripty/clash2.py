# точное пересечение новых деталей (провода, лоток, крышки) с соседями
from seclib import *
import itertools
def P(n,dy=0): return I(n,dy)
G={}
for n in ("w_motory","w_motory2","w_knopki","w_stvol","w_perehod","w_shlejf","w_petlya","w_verh","w_motor_grifa","w_struny","lotok_f","plata","plata_detali","plata_kolodki3","vinty_lotka","w_pitanie","w_fara","w_zad_l","w_zad_p","vhod_planka","vhod_razem","vhod_modul","vhod_dip","vhod_dip_r","vhod_klemma","vhod_vinty","bok_grif_f","bok_hvost_vh_f","bok_hvost_f","fara_plata","fara_led","fara_chashki","fara_shtifty","fara_linza_b","fara_linza_d","fara_kob","w_fara_v","zad_led","kr_kan1","kr_kan2","osn6","tol2n","kozh09b","kozh10c","deka04n","deka05n","deka07","deka09f","deka10v","deka08"): G[n]=P(n)
mm=lambda q: mirror(q,Plane.YZ)
G["w_fara_p"]=mm(G["w_fara"]); G["bok_grif_p"]=mm(G["bok_grif_f"]); G["bok_hvost_f"]=mm(G["bok_hvost_f"])
for n in ("shema2_00","shema2_01","shema2_02","shema2_04","shema2_11"): G[n]=P(n,SH)
k=P("kron5"); G["krA1"]=k.moved(Location((20.2,0,0)));G["krB1"]=k.moved(Location((-20.2,0,0)));G["krA2"]=R2(G["krA1"]);G["krB2"]=R2(G["krB1"])
m=P("pokupnoe_motor_A"); G["mA1"]=m;G["mB1"]=m.moved(Location((-40.4,0,0)));G["mA2"]=R2(m);G["mB2"]=R2(G["mB1"])
for n,s in (("dA","disk_a4"),("dB","platforma_B"),("pe","perehodnik_A")): G[n+"1"]=P(s);G[n+"2"]=R2(P(s))
G["peB1"]=G["pe1"].moved(Location((-40.4,0,0)));G["peB2"]=R2(G["peB1"])
st=P("stolbik_zad1");kn=P("pokupnoe_knopka1");le=P("lenta_kolco");d=P("doska")
for k_ in range(4):
    up=Location((0,14*k_,0)); f=(lambda q:q.moved(up)) if k_ in(0,2) else (lambda q:q.moved(up).rotate(Axis((0,14*k_,0),(0,0,1)),180))
    G["st%d"%k_]=f(st);G["len%d"%k_]=f(le);G["dos%d"%k_]=f(d);G["kn%d"%k_]=kn.moved(up)
ride={n for n in G if n[:2] in("kr","mA","mB","dA","dB","pe","st","le","do","kn") } | {"w_motory","w_motory2","w_knopki","w_stvol","w_perehod","w_shlejf","kr_kan1","kr_kan2","osn6","tol2n","kozh09b","kozh10c","shema2_04","shema2_11"}
ride.discard("x")
new=[n for n in G if n.startswith(("w_pit","w_fara","w_zad","vhod","fara","zad","bok","lotok","plata_kol","deka09","deka10")) or 0 and n.startswith(("w_","lotok","plata","vinty","kr_","osn6","tol2n","deka0","deka1"))]
def bb(b): q=b.bounding_box(); return [q.min.X,q.min.Y,q.min.Z,q.max.X,q.max.Y,q.max.Z]
B={n:bb(b) for n,b in G.items()}
for s in map(float,sys.argv[1:]):
    print("== ход",s,flush=True)
    off=lambda n: -s if n in ride else (-s/2 if n=="w_petlya" else 0)
    done=set()
    for a in new:
        for c in G:
            if a==c or (c,a) in done: continue
            done.add((a,c))
            if s and off(a)==off(c): continue
            A,C=B[a],B[c]; oa,oc=off(a),off(c)
            if any(A[i]+(oa if i==1 else 0)>=C[i+3]+(oc if i==1 else 0)-.02 or C[i]+(oc if i==1 else 0)>=A[i+3]+(oa if i==1 else 0)-.02 for i in range(3)): continue
            w=G[a].moved(Location((0,oa,0)))&G[c].moved(Location((0,oc,0)))
            v=[t for t in (w.solids() if w else []) if t.volume>.05]
            if v: t=max(v,key=lambda t:t.volume); print(a,"x",c,round(sum(t.volume for t in v),2),[round(q,1) for q in bb(t)],flush=True)
