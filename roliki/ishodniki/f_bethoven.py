from lib import *
def build(c):
    A=coll('zal'); wl=mat('d9c79a',.85); gd=mat('c79a3e',.3,metal=1); room(9,8,4.6,wl,mat('7a4a2a',.35))
    for x in(-3.4,-1.15,1.15,3.4):
        cyl(.17,3.7,mat('efe8d6',.5),(x,-.12,.25)); box((.5,.4,.25),gd,(x,-.12,.12),.03); box((.5,.4,.2),gd,(x,-.12,4.0),.04)
    for x in(-2.27,0,2.27): box((1.3,.05,2.5),mat('8e2f2f',.9),(x,-.03,2.0)); box((1.45,.03,2.65),gd,(x,-.015,2.0))
    fl=[]
    for x in(-2.2,2.2):
        cyl(.03,2.0,gd,(x*1.55,-1.0,0)); 
        for k in(-1,0,1): cyl(.018,.16,mat('f3ecd8',.6),(x*1.55+k*.16,-1.0,2.0+.06*(k==0)),n=10); fl.append(ball(.024,mat('ffc25a',.5,16),(x*1.55+k*.16,-1.0,2.2+.06*(k==0)),(1,1,1.8),n=8))
        tube([(x*1.55-.16,-1,2.0),(x*1.55-.1,-1,1.9),(x*1.55+.1,-1,1.9),(x*1.55+.16,-1,2.0)],.012,gd)
    cyl(.75,.22,mat('5a3622',.5),(0,-2.2,0)); key=light('AREA',(-2.2,-6.2,3.8),(0,-2,1.2),260,1.8,(1,.85,.62)); light('AREA',(3,-5,3),(0,-1.6,1.2),110,1.8,(.8,.86,1)); light('POINT',(-3,-1.4,2.4),(0,0,0),90,2,(1,.7,.35)); light('POINT',(3,-1.4,2.4),(0,0,0),90,2,(1,.7,.35)); fx=light('AREA',(0,-.5,4.2),(0,-2,1.2),0,2,(.4,.65,1))
    wig='efece2'; B=Man(skin='e0b08c',top='5a2030',bottom='e6dfcf',hair='5a5048',style='messy',shoes='191415')
    for y,r in((.47,.075),(.43,.08),(.385,.06)): ball(r*.8,mat('f6f3ea',.9),(0,-.1,y),(1,.45,.6),parent=B.P['torso'])
    tails=[box((.15,.03,.55),mat('5a2030',.75),(x*.085,.1,-.3),.01,parent=B.P['torso']) for x in(-1,1)]
    W=bpy.data.objects.new('wig',None); A.objects.link(W); r=random.Random(8)
    for i in range(58):
        a=r.uniform(0,6.283); z=r.uniform(-.13,.27)
        if math.sin(a)<-.35 and z<.17: continue
        q=.135*math.sqrt(max(.06,1-((max(z,.1)-.1)/.21)**2)); ball(r.uniform(.035,.05),mat(wig,.9),(math.cos(a)*(q+.012),math.sin(a)*(q+.01)+.015,z+.02),n=9,parent=W)
    G=Guitar(); 
    # оркестр: четыре скрипача
    O=[]; col=('2e4a5a','3f5a3a','5a4a2a','4a2e4a')
    for i,x in enumerate((-2.75,-1.65,1.65,2.75)):
        m=Man(skin=('e2b08e','c98f66','e0ac84','d9a07c')[i],top=col[i],bottom='e6dfcf',hair=wig,style='curls',shoes='191415',h=.93); 
        for y in(.46,.42): ball(.05,mat('f6f3ea',.9),(0,-.1,y),(1,.45,.6),parent=m.P['torso'])
        v=bpy.data.objects.new('v',None); A.objects.link(v); vm=mat('8a3f1c',.3)
        ball(.085,vm,(0,0,0),(1,.95,.3),parent=v); ball(.07,vm,(0,-.13,0),(1,.95,.36),parent=v); box((.03,.24,.02),mat('1a1310',.4),(0,-.3,.02),parent=v); ball(.02,vm,(0,-.43,.02),parent=v); bw=tube([(0,-.32,0),(0,.32,0)],.005,mat('c79a5a',.4)); O.append((m,v,bw,x))
    def orch(T,go):
        b=T*136/60
        for i,(m,v,bw,x) in enumerate(O):
            s=math.sin(b*math.pi+(i%2)*.6)*(1 if go else .15); nd=abs(math.sin(math.pi*b))*(1 if go==2 else 0); y=-1.25-.35*(abs(x)<2)
            m.pose(at=(x,y,0),yaw=-.35*(x>0)+.35*(x<0),lean=-.02+.16*nd,hpitch=.45*nd,hroll=.12,hL=(.22,-.36,1.27),hR=(-.22+.1*s,-.3,1.2-.08*s),eL=(.6,-.2,-.9),eR=(-1,.1,-.2)); X=m.T
            v.matrix_world=X@Matrix.Translation((.13,-.2,.44))@Matrix.Rotation(.35,4,'Z')@Matrix.Rotation(.25,4,'X'); hh=m.P['haR'].matrix_world.translation; sp=v.matrix_world@V((0,-.09,.05)); d=(sp-hh); bw.matrix_world=frame(d.cross(V((0,0,1))),V((0,0,1)),hh+d*.5+0*d)if False else Matrix.Translation(hh+d.normalized()*.3)@frame(V((0,0,1)),V((0,0,1)).cross(d) if d.length>.01 else V((1,0,0)),V())
            m.face(1.1 if go==2 else .7,(-.5 if x>0 else .5,0),.6,(1,.4 if go!=2 else 1.0),smile=False)
    def wigat(M_): W.matrix_world=M_
    BT=60/136
    def nach(t,T):
        world((.35,.28,.2),.3); orch(T,0); fx.data.energy=0; up=ramp(t,2.0,2.7); G.set(plat=.05,head=.6,red=.6)
        play(B,G,t,at=(0,-2.2,.22),strum=1,plat=.05); G.set(plat=.05,head=.6+20*ramp(t,2.6,2.7),red=12*ramp(t,2.6,2.7)); G2=G.root.matrix_world.copy(); 
        rr=V((-.27,-.02,1.0)).lerp(V((-.3,-.12,1.78)),up); l=G.p(-.052,.072,0); R=G2.to_3x3().normalized(); B.pose(at=(0,-2.2,.22),lean=-.04-.06*up,hyaw=.1,hpitch=.05-.2*up,hL=('w',l),handL=frame(R@V((.25,-.1,1)),R@V((-1,0,0)),V()).to_3x3(),hR=tuple(rr),eL=(.5,.1,-1),eR=(-1,.2,-.2)); B.face(.7,(0,.2),-.7,(.9,.15),-.35); wigat(B.head.matrix_world)
        for h in B.hair: h.hide_render=True
        cam(c,(.5-.1*t,-6.1+.22*t,1.75),(.05,-2,1.5),34)
    HIT=[0,.21,.42,.63]
    def udar(t,T):
        """та-та-та-ТА: парик сдувает на четвёртом ударе"""
        world((.35,.28,.2),.3); k=sum(t>=h for h in HIT); st=(1 if k%2 else -1)*(1); last=t-HIT[3]; hit=math.exp(-(t-HIT[max(0,k-1)])*9); u=sat(last/1.6) if last>0 else 0
        orch(T,1 if last<0 else 0); fx.data.energy=500*math.exp(-max(0,last)*3)*(last>0)
        play(B,G,t,at=(0,-2.2,.22),strum=st,plat=.05,nod=hit,hyaw=.05); G.set(plat=.05,head=8+30*hit,red=8+20*hit,strg=[hit]*6,lit=[hit]*4); B.face(1.25,(0,0),-.6,(1.1,1.0),-.4); 
        for h in B.hair: h.hide_render=last<=.02
        M0=B.head.matrix_world.copy()
        wigat(M0 if last<=0 else Matrix.Translation(M0.translation+V((.5*u+.0,.75*u,.0+1.5*u*(1-.45*u)*1.6)))@Matrix.Rotation(u*7,4,'X')@Matrix.Rotation(u*3,4,'Y')); q=hit*.02
        cam(c,(.25+q*math.sin(t*90),-4.6-.25*ramp(last,0,.6),1.75+q*math.cos(t*70)),(.05,-2,1.62),36)
    def vse(t,T):
        world((.3,.26,.24),.35); b=T*136/60; orch(T,2); fx.data.energy=140*abs(math.sin(math.pi*b/2)); st=math.sin(b*2*math.pi)
        play(B,G,t,at=(0,-2.2,.22),strum=st,plat=.05+.14*(.5+.5*math.sin(t*2.4)),nod=1.5*abs(math.sin(math.pi*b)),side=.07*math.sin(math.pi*b),twist=.12*math.sin(math.pi*b/2),fL=(.22,-.12,.075),fR=(-.22,.08,.075)); G.set(plat=G.plat,head=18,red=18,strg=[.4+.6*max(0,math.sin(T*15+k)) for k in range(6)],lit=[max(0,math.sin(T*14+k)) for k in range(4)]); B.face(.9,(0,0),-.4,(1.2,.9),-.3)
        for h in B.hair: h.hide_render=False
        W.matrix_world=Matrix.Translation((2.75-1.1,-1.25-.0,2.02+.0))@Matrix.Rotation(.4,4,'Y') if False else Matrix.Translation((3.1*1.0,-1.0,2.3))@Matrix.Rotation(.3,4,'Y'); z=t; cam(c,(-1.0+.4*z,-6.6+.2*z,1.9),(0,-1.8,1.45),32)
    return [(0,3.6,(A,),nach),(3.6,6.0,(A,),udar),(6.0,7.765,'ins5',('e0b08c','5a2030')),(7.765,13.0,(A,),vse)]
SUB=[(.4,3.2,'Вена. 1808 год.')]
SLOGAN='Почувствуй, |как это было.'
