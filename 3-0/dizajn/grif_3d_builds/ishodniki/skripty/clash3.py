# пересечения новых деталей с соседями в пяти положениях платформы (сетки, manifold)
import sys,numpy as np,trimesh,manifold3d as M
from build123d import import_step,mirror,Plane,Compound,Pos
import os; H=os.path.dirname(os.path.abspath(__file__)); SH=-373.55
def T(m): return M.Manifold(M.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
def st(n,dy=0,loc=None):
    b=import_step(H+"/conv/"+n+".step"); r=None
    for q in b.solids():
        v,f=q.tessellate(.03,.2); m=trimesh.Trimesh([tuple(p) for p in v],f); m.merge_vertices(); a=T(m)
        if a.volume()<0: m.invert(); a=T(m)
        r=a if r is None else r+a
    return r.translate((0,dy,0))
def stl(n):
    m=trimesh.load(H+"/"+n); m.merge_vertices(); return T(m)
mir=lambda a: a.mirror((1,0,0))
XS=(-30,-18,-6,6,18,30)
def six(n):
    a=st(n); r=None
    for x in XS: q=a.translate((x,285,23.85)); r=q if r is None else r+q
    return r
F={}
for n in("lotok_g","vinty_platy","plata","plata_detali2","plata_kolodki4","deka05p","str_sbor","vinty_sbor","w_datchiki","w_struny2","vinty_modulej","deka04m","deka06m","kr_strun_1","kr_strun_2","w_str_a1","w_str_a2","zhelob_1","zhelob_2","w_verh","w_motor_grifa","w_pitanie","w_zad_l","w_zad_p","w_fara","deka07","deka08","deka09f","deka10v","vinty_lotka","vhod_planka","vhod_modul","vhod_klemma","vhod_vinty","fara_plata","fara_led","fara_chashki","fara_linza_b","fara_linza_d","fara_kob","w_fara_v","fara_shtifty","zad_led"): F[n]=st(n)
for n in("fara_chashki","fara_plata","w_fara","w_fara_v","fara_shtifty","zad_led","fara_kob"): F[n+"_p"]=mir(F[n])
for n in("modul","datchik","palka","skoba","kob"): F[n]=six("str_"+n)
for i,n in enumerate(("bok_grif_l","bok_hvost_l","bok_grif_p","bok_hvost_p")): F[n]=stl("boka/detal_0%d_provoda.stl"%i)
F["fara_steklo"]=stl("opt/none.stl") if 0 else None
import glob
for n in("fara_steklo","fara_verh","fara_niz","zad_poloska"):
    import base64
    f=H+"/"+n+"_f.stl"; F[n]=stl(n+"_f.stl") if os.path.exists(f) else None
F={k:v for k,v in F.items() if v is not None}
for n in("fara_steklo","zad_poloska"):
    if n in F: F[n+"_p"]=mir(F[n])
R={n:st(n) for n in("w_perehod2","w_shlejf2","w_stvol2","w_motory","w_motory2","w_knopki","kr_kan1","kr_kan2","osn8","tol2n","kozh09d","kozh10d")}
for n in("bok6l","bok6p"): R[n]=st(n)
R["tol1"]=st("shema2_04",SH); R["niz"]=st("shema2_11",SH); R["vkozh"]=st("vint_kozh_t")
F["plita"]=st("shema2_00",SH); F["salazki"]=st("shema2_01",SH); F["motg"]=st("shema2_02",SH)
P_={"w_petlya":st("w_petlya")}
def bb(a): b=a.bounding_box(); return np.array(b[:3]),np.array(b[3:])
def chk(A,B,s,same=False):
    ks=list(A); BB={k:bb(v) for k,v in B.items()}
    for i,a in enumerate(ks):
        la,ha=bb(A[a])
        for b in (ks[i+1:] if same else B):
            lb,hb=(bb(A[b]) if same else BB[b])
            if (la>=hb-.02).any() or (lb>=ha-.02).any(): continue
            w=A[a]^(A[b] if same else B[b]); v=w.volume()
            if v>.05: print("ход",s,a,"x",b,round(v,2),[round(float(t),1) for q in bb(w) for t in q],flush=True)
if __name__=="__main__":
    chk(F,F,"-",True); chk(R,R,"вместе",True)
    for s in(0,40,87,130,174):
        r={k:v.translate((0,-s,0)) for k,v in R.items()}; p={k:v.translate((0,-s/2,0)) for k,v in P_.items()}
        chk(r,F,s); chk(p,F,s); chk(p,r,s)
