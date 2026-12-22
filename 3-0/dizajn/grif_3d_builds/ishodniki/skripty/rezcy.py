# 22.12: резцы для настоящих печатных боков из git: гнездо фары, каналы проводов, гнездо красной полосы, вход USB-C
import re,io,contextlib,trimesh,numpy as np
src=open("fary.py",encoding="utf-8").read()
i=src.index("# --- чашки") if "# --- чашки" in src else src.index("# чашки смотрят")
head=src[:i]; tail=src[src.index("# --- зад"):src.index("ch=trub(zad[:4]")]
S0=__import__("os").path.dirname(__import__("os").path.abspath(__file__))
__file__=S0+"/fary.py"
_ex=None
code=head.replace('out("bok_grif_f",g)','')
exec(code); 
FARA=[fl(prism(.12,-16.2,12)),fl(B(-16.2,24.2,-6.6,9.4,-18.6,-16))]+[fl(cz(1.55,x,y,-20,-16)) for x,y in((-24,4),(28,8))]
FPROV=[fl(cz(1.7,-11.2,1.53,-22.5,-16)),trub(CP[:3]+[(-38,236.5,9.42)],3.4,4)]
exec(tail)
ZAD=[H,HP]; ZPROV=[trub(zad[:4],3.4,4)]
def plan(l,h,x0,x1,r): return Pos((x0+x1)/2,0,0)*(Rot(0,90,0)*extrude(RectangleRounded(h,l,r),x1-x0,both=False).moved(Location((0,0,-(x1-x0)/2))))
ZP=-1.6; XF_=-2.6; XB=XF_-25.7
VH=[loc(plan(40.4,20.4,-2.6,16,4.2)),loc(kub(XB-.3,0,-7.5,7.5,-6.2,8.7)),loc(cx(4.5,0,0,-120,-20))]+[loc(cx(1.25,PS*s,0,-14,0)) for s in(1,-1)]
def T(s,n):
    c=Compound([q for a in s for q in a.solids()]); vs=[]
    ms=[]
    for a in s:
        for q in a.solids():
            v,t=q.tessellate(.03,.15); m=trimesh.Trimesh([tuple(p) for p in v],t); m.merge_vertices(); m.fix_normals(); print(n,m.is_watertight,round(m.volume,1),m.bounds.round(1).tolist()); ms.append(m)
    u=trimesh.boolean.union(ms,engine="manifold"); u.export(S0+"/boka/rez_"+n+".stl"); return u
for n in("FARA","FPROV","ZAD","ZPROV","VH"): T(globals()[n],n)
