# вырезы в печатные бока из git -> boka/detal_0X_provoda.stl (координаты модели, y = y_git - 373,55)
import trimesh,numpy as np
r={n:trimesh.load("boka/rez_%s.stl"%n) for n in("FARA","FPROV","ZAD","ZPROV","VH")}
NEED={0:("FARA","FPROV"),1:("ZAD","ZPROV","VH"),2:("FARA","FPROV"),3:("ZAD","ZPROV")}
if __name__=="__main__":
  for i in range(4):
    m=trimesh.load("gitar_ro/3-0/dizajn/nakladki/stl_nakladki/detal_0%d.stl"%i); m.apply_translation([0,-373.55,0])
    cs=[]
    for n in NEED[i]:
        c=r[n].copy()
        if i>1: c.apply_scale([-1,1,1]); c.invert() if c.volume<0 else None
        cs.append(c)
    o=trimesh.boolean.difference([m]+cs,engine="manifold"); parts=o.split(only_watertight=False)
    print(i,o.is_watertight,round(o.volume/1000,1),"тел",len(parts),[round(p.volume,2) for p in parts][:6])
    if len(parts)>1: o=max(parts,key=lambda p:p.volume)
    o.export("boka/detal_0%d_provoda.stl"%i)
    # толщина: от поверхности резцов до наружной поверхности исходного бока
    for n,c in zip(NEED[i],cs):
        pts,_=trimesh.sample.sample_surface(c,6000,seed=1); ins=m.contains(pts); p=pts[ins]
        q,d,_=trimesh.proximity.closest_point(m,p); k=np.argsort(d); print("  ",n,"точек внутри",len(p),"мин. стенка",np.round(np.percentile(d,[0,1,3,10]),2),p[k[0]].round(1))
