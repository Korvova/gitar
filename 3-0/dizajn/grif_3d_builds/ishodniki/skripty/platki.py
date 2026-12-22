# 22.12: три простые платки: диод фары (панель 5 шт.), переходник жгут-шлейф, сбор датчиков струн. Запуск: python из KiCad 10
import pcbnew,os,sys,math
S=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")+"/platki/"
mm=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y)); F,B_=pcbnew.F_Cu,pcbnew.B_Cu
class P:
    def __init__(s,n): s.b=pcbnew.BOARD(); s.n=n; s.nets={}; d=s.b.GetDesignSettings(); d.SetBoardThickness(mm(1.0)); d.m_CopperEdgeClearance=mm(.2); d.m_TrackMinWidth=mm(.2)
    def net(s,n):
        if n not in s.nets: q=pcbnew.NETINFO_ITEM(s.b,n); s.b.Add(q); s.nets[n]=q
        return s.nets[n]
    def tr(s,n,l,w,*pts):
        for a,c in zip(pts,pts[1:]):
            t=pcbnew.PCB_TRACK(s.b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(l); t.SetNet(s.net(n)); s.b.Add(t)
    def via(s,n,x,y):
        t=pcbnew.PCB_VIA(s.b); t.SetPosition(V(x,y)); t.SetWidth(mm(.6)); t.SetDrill(mm(.3)); t.SetNet(s.net(n)); s.b.Add(t)
    def fp(s,ref,x,y,pads,val=""):
        f=pcbnew.FOOTPRINT(s.b); f.SetReference(ref); f.SetValue(val); f.Reference().SetVisible(False); f.Value().SetVisible(False); f.SetPosition(V(x,y)); s.b.Add(f)
        for num,n,px,py,w,h,l,dr in pads:
            p=pcbnew.PAD(f); p.SetNumber(str(num)); p.SetSize(V(w,h))
            if dr:
                p.SetAttribute(pcbnew.PAD_ATTRIB_PTH if n is not None else pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetDrillSize(V(dr,dr)); p.SetLayerSet(p.PTHMask() if n is not None else p.UnplatedHoleMask())
            else:
                p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_RECT); L=pcbnew.LSET(); [L.AddLayer(q) for q in((F,pcbnew.F_Mask) if l==F else (B_,pcbnew.B_Mask))]; p.SetLayerSet(L)
            p.SetPosition(V(x+px,y+py)); 
            if n: p.SetNet(s.net(n))
            f.Add(p)
    def edge(s,rings):
        for r in rings:
            for a,c in zip(r,r[1:]):
                g=pcbnew.PCB_SHAPE(s.b); g.SetShape(pcbnew.SHAPE_T_SEGMENT); g.SetStart(V(*a)); g.SetEnd(V(*c)); g.SetLayer(pcbnew.Edge_Cuts); g.SetWidth(mm(.05)); s.b.Add(g)
    def txt(s,t,x,y,l=None,h=.8):
        q=pcbnew.PCB_TEXT(s.b); q.SetText(t); q.SetPosition(V(x,y)); l=pcbnew.F_SilkS if l is None else l; q.SetLayer(l); q.SetTextSize(V(h,h)); q.SetTextThickness(mm(.12)); q.SetMirrored(l==pcbnew.B_SilkS); s.b.Add(q)
    def save(s): pcbnew.SaveBoard(S+s.n+".kicad_pcb",s.b)
rect=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
# 1. диод фары: спереди SK6812MINI 3535, сзади 0,1 мкФ 0603 и четыре площадки. Панель 5 штук
p=P("fara_diod_panel5"); PX=[10.5*i for i in range(5)]; R=4.0; YR=6.2; W=.8  # перемычка W*2
fr=rect(-6.5,-YR-4,PX[-1]+6.5,YR+4); holes=[]
for i,x in enumerate(PX):
    N=lambda n: "%s_%d"%(n,i+1); a=math.asin(W/R); arc=lambda a0,a1:[(x+R*math.cos(a0+(a1-a0)*k/40),R*math.sin(a0+(a1-a0)*k/40)) for k in range(41)]
    # контур прорези вокруг платки: слева и справа от перемычек; прорези соседей сливаются
    p.fp("LED%d"%(i+1),x,0,[(1,N("DOUT"),-1.75,-.875,1.6,.85,F,0),(2,N("GND"),-1.75,.875,1.6,.85,F,0),(3,N("DIN"),1.75,.875,1.6,.85,F,0),(4,N("5V"),1.75,-.875,1.6,.85,F,0)],"SK6812MINI 3535")
    p.fp("C%d"%(i+1),x,0,[(1,N("5V"),.8,0,.8,.95,B_,0),(2,N("GND"),-.8,0,.8,.95,B_,0)],"0,1 мкФ 0603")
    p.fp("J%d"%(i+1),x,0,[(1,N("5V"),2,-1.95,1.4,1.15,B_,0),(2,N("GND"),-2,1.95,1.4,1.15,B_,0),(3,N("DIN"),2,1.95,1.4,1.15,B_,0),(4,N("DOUT"),-2,-1.95,1.4,1.15,B_,0)],"провода")
    for n,sx,sy in(("DOUT",-1,-1),("GND",-1,1),("DIN",1,1),("5V",1,-1)): p.tr(N(n),F,.3,(x+1.75*sx,.875*sy),(x+1.75*sx,1.85*sy)); p.via(N(n),x+1.75*sx,1.85*sy)
    p.tr(N("5V"),B_,.35,(x+.8,0),(x+1.75,-1.85)); p.tr(N("GND"),B_,.35,(x-.8,0),(x-1.75,1.85))
    for q in(-1,1):
        for k in(-1,0,1): holes.append((x+k*.75,q*(R+.05)))
p.b.SetFileName(S+p.n+".kicad_pcb")
import json
# прорези: слева от первой, между, справа от последней (дуги + прямые у рельсов)
def side(x,sg):   # правая (1) или левая (-1) дуга сверху вниз
    a=math.asin(W/R); r=[(x+sg*W,-YR)]+[(x+sg*R*math.sin(t),-R*math.cos(t)) for t in [a+(math.pi-2*a)*k/40 for k in range(41)]]+[(x+sg*W,YR)]; return r
rings=[fr]
l=side(PX[0],-1); rings.append(l+[(-5,YR),(-5,-YR),l[0]])
for a_,b_ in zip(PX,PX[1:]): u=side(a_,1); v=side(b_,-1)[::-1]; rings.append(u+v+[u[0]])
r=side(PX[-1],1); rings.append(r+[(PX[-1]+5,YR),(PX[-1]+5,-YR),r[0]])
p.edge(rings)
for j,(x,y) in enumerate(holes): p.fp("H%d"%j,x,y,[("",None,0,0,.45,.45,F,.45)])
p.txt("SK6812MINI 3535: 1 DOUT 2 GND 3 DIN 4 5V",21,-8.3); p.txt("5V",25.8,8.2,pcbnew.B_SilkS); p.save()
# 2. переходник: 20 прямых дорожек сверху и 20 снизу, шаг 1,27
p=P("perehod_40"); 
A=["M1A","M1B","M1C","-","M2A","M2B","M2C","-","M3A","M3B","M3C","-","M4A","M4B","M4C","-","-","-","-","-"]
Bn=["D1+","D1-","D1S","D2+","D2-","D2S","D3+","D3-","D3S","D4+","D4-","D4S","K1","K2","K3","K4","K-","-","-","-"]
for l,ns,t in((F,A,"A"),(B_,Bn,"B")):
    for y,k in((-5.6,"Z"),(5.6,"S")):
        p.fp("%s%s"%(t,k),0,y,[(i+1,"%s%d"%(t,i+1),1.27*(i-9.5),0,.85,3.0,l,0) for i in range(20)],"жгут" if k=="Z" else "шлейф")
    for i in range(20): p.tr("%s%d"%(t,i+1),l,.8,(1.27*(i-9.5),-5.6),(1.27*(i-9.5),5.6))
p.edge([rect(-13,-7.5,13,7.5)]); p.txt("A1",-11.5,0); p.txt("B1",-11.5,0,pcbnew.B_SilkS); p.save()
# 3. сбор шести датчиков 49E: три провода от каждого, восемь на плату
p=P("datchiki_strun"); XS=(-30,-18,-6,6,18,30); outs={0:-7,1:-5,2:-3,3:3,4:5,5:7}; lane={0:.9,1:.3,2:-.3,3:-.3,4:.3,5:.9}
for i,x in enumerate(XS):
    sg=1 if i>2 else -1; g=[x+d for d in(-2,0,2)]; 
    if i==0: g=[v+3 for v in g]
    if i==5: g=[v-3 for v in g]
    p.fp("D%d"%(i+1),0,-1.5,[(1,"5V",g[0],0,1.4,1.4,F,.8),(2,"GND",g[1],0,1.4,1.4,F,.8),(3,"S%d"%(i+1),g[2],0,1.4,1.4,F,.8)],"SS49E")
    o=outs[i]; n="S%d"%(i+1); p.tr(n,F,.25,(g[2],-1.5),(g[2],lane[i]),(o,lane[i]),(o,2.3))
    p.tr("5V",B_,.35,(g[0],-1.5),(g[0],-2.75)); p.tr("GND",B_,.35,(g[1],-1.5),(g[1],.3))
p.fp("J1",0,2.3,[(k+1,n,x,0,1.4,1.4,F,.8) for k,(n,x) in enumerate((("S1",-7),("S2",-5),("S3",-3),("5V",-1),("GND",1),("S4",3),("S5",5),("S6",7)))],"на плату")
p.tr("5V",B_,.4,(-29,-2.75),(25,-2.75)); p.via("5V",-1,-2.65); p.tr("5V",F,.4,(-1,-2.65),(-1,2.3)); p.tr("GND",B_,.4,(-27,.3),(27,.3)); p.tr("GND",B_,.4,(1,.3),(1,2.3))
for s in(-1,1): p.fp("H%d"%(s+2),32.3*s,1.5,[("",None,0,0,2.2,2.2,F,2.2)])
p.edge([rect(-33.7,-3.2,33.7,3.2)]); p.txt("+ - S",-24,1.6,h=.8); p.save()
