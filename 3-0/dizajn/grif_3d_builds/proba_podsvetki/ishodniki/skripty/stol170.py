import sys,os,re,json,shutil,zipfile,subprocess,numpy as np,trimesh,manifold3d as m3
S,OUT=sys.argv[1:3]; src=open(os.path.join(S,"gitar_ro","3-0","dizajn","nakladki","blok2_9_stoly.py"),encoding="utf-8").read()
prof=src[src.index("def resolve("):src.index("# ---------- положение")]; call=src[src.index("def bambu("):src.index("if __name__")]
BS=r"C:\Program Files\Bambu Studio";EXE=BS+r"\bambu-studio.exe";PROF=BS+r"\resources\profiles\BBL";BED="Textured PEI Plate"
TMP=os.path.join(os.environ.get("PUBLIC",r"C:\Users\Public"),"stol170"); shutil.rmtree(TMP,ignore_errors=True); os.makedirs(TMP)
exec(prof);exec(call)
def load(n,rot=0):
    t=trimesh.load(f"{S}/ca_stl/{n}.stl");t.merge_vertices();m=m3.Manifold(m3.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)));assert m.status()==m3.Error.NoError and m.volume()>0,(n,m.status())
    m=m.rotate([0,0,rot]);b=m.bounding_box();print(n,[round(b[k+3]-b[k],1) for k in range(3)],"кусков",len(m.decompose()));return m.translate([-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]])
def dlin(n):  # длинной стороной по X
    m=load(n);b=m.bounding_box();return m if b[3]-b[0]>b[4]-b[1] else m.rotate([0,0,90])
stoly={"170_struny_PROZRACHNYJ_PETG":[("struna_0_gladkaya",dlin("struna").translate([128,108,0])),("struna_1_redkaya",dlin("struna_r").translate([128,128,0])),("struna_2_chastaya",dlin("struna_ch").translate([128,148,0]))],
"170_podstavka_CHERNYJ_PETG":[("podstavka",dlin("osnova").translate([128,80,0]))]+[(f"kryshka_{i+1}",load("kryshka_1").translate([95+66*i,140,0])) for i in range(2)]+[(f"derzhatel_{i+1}",load("skoba").translate([98+30*i,185,0])) for i in range(3)]}
mj,_=profili()
P=lambda n,w,inf,fil,**k:(write_json(tweak(resolve("process","0.20mm Standard @BBL P2S"),dict(COMMON,brim_type="no_brim",wall_loops=w,sparse_infill_density=inf,initial_layer_print_height=0.2,wall_generator="arachne",**k)),n+"p.json"),write_json(resolve("filament",fil),n+"f.json"))
pr={"170_struny_PROZRACHNYJ_PETG":P("a",8,"100%","Bambu PETG Translucent @BBL P2S 0.4 nozzle",sparse_infill_pattern="zig-zag"),"170_podstavka_CHERNYJ_PETG":P("b",3,"25%","Bambu PETG HF @BBL P2S 0.4 nozzle")}
for name,det in stoly.items():
    for i,(a,ma) in enumerate(det):
        b=ma.bounding_box();assert min(b[0],b[1])>10 and max(b[3],b[4])<246
        for c,mc in det[i+1:]:assert ma.min_gap(mc,8)>5,(a,c)
    stls=[]
    for n,m in det:
        me=m.to_mesh();p=os.path.join(TMP,n+".stl");trimesh.Trimesh(np.asarray(me.vert_properties)[:,:3],np.asarray(me.tri_verts),process=False).export(p);stls.append(p)
    base=["--load-settings",f"{mj};{pr[name][0]}","--load-filaments",pr[name][1],"--curr-bed-type",BED,"--arrange","0"]
    out=os.path.join(TMP,name+".3mf");r=bambu(base+["--export-3mf",out]+stls);assert os.path.exists(out),(r.stdout+r.stderr)[-900:]
    nz=os.path.join(TMP,name+"_n.3mf");r=bambu(base+["--slice","0","--export-3mf",nz]+stls);assert os.path.exists(nz),(r.stdout+r.stderr)[-900:]
    with zipfile.ZipFile(nz) as z:
        info=z.read("Metadata/slice_info.config").decode();g=[n for n in z.namelist() if n.endswith(".gcode")];open(os.path.join(TMP,name+".gcode"),"wb").write(z.read(g[0]))
        for n in z.namelist():
            if re.search(r"plate_1\.png",n):open(os.path.join(TMP,name+".png"),"wb").write(z.read(n))
    gc=open(os.path.join(TMP,name+".gcode"),encoding="utf-8",errors="ignore").read()
    print(name,"мин",int(re.search(r'prediction" value="(\d+)',info).group(1))//60,"г",re.search(r'weight" value="([\d.]+)',info).group(1),"предупр.",re.findall(r'<warning[^>]*>',info),preduprezhdeniya(),"поддержки",len(re.findall("; FEATURE: Support",gc)))
    with zipfile.ZipFile(out) as z:
        bad=[n for n in z.namelist() if re.search(rb"Users|korvova|\xd0\x92\xd0\xbb\xd0\xb0\xd0\xb4",z.read(n))];print("  личное в файле:",[(n,re.findall(rb".{0,40}(?:Users|korvova).{0,40}",z.read(n))[:2]) for n in bad])
    shutil.copyfile(out,os.path.join(OUT,name+".3mf"))
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt;plt.rcParams["font.family"]="Segoe UI"
from matplotlib.path import Path;from matplotlib.patches import PathPatch
fig,ax=plt.subplots(1,2,figsize=(18,10))
T={"170_struny_PROZRACHNYJ_PETG":("1. Прозрачный PETG",[(128,96,"гладкая"),(128,116,"редкая насечка"),(128,136,"частая насечка")],"#bfe3f7"),"170_podstavka_CHERNYJ_PETG":("2. Чёрный PETG",[(128,53,"подставка с модулем и желобом"),(95,108,"крышка, верхом вниз"),(161,108,"крышка, верхом вниз"),(128,172,"три держателя магнита")],"#55595f")}
for a,(name,det) in zip(ax,stoly.items()):
    t,cap,col=T[name]
    for n,m in det:
        vs,cs=[],[]
        for p in m.project().to_polygons():p=np.asarray(p);vs+=list(p)+[p[0]];cs+=[1]+[2]*(len(p)-1)+[79]
        a.add_patch(PathPatch(Path(vs,cs),fc=col,ec="#222",lw=.8))
        if n.startswith("struna") and n[7]!="0":
            top=m.slice(9.8).to_polygons();vs,cs=[],[]
            for p in top:p=np.asarray(p);vs+=list(p)+[p[0]];cs+=[1]+[2]*(len(p)-1)+[79]
            a.add_patch(PathPatch(Path(vs,cs),fc="#1477b8",ec="none"))
    for x,y,s in cap:a.text(x,y,s,ha="center",va="center",fontsize=14)
    a.set_xlim(20,236);a.set_ylim(40,205);a.set_aspect("equal");a.axis("off");a.set_title(t,fontsize=18)
fig.suptitle("Стол 170: проба подсветки струны, два файла",fontsize=20);fig.tight_layout();fig.savefig(os.path.join(OUT,"170_podpisi.png"),dpi=80)
