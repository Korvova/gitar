from lib import *
def build(c):
    A=coll('mashina'); s_=mat('d6d2c4',.5); dk=mat('2a2c30',.7); 
    # салон: вид через лобовое, камера спереди
    box((1.75,.08,.5),mat('e9b83a',.35),(0,-.95,.62),.03); box((1.6,.42,.22),dk,(0,-.72,.82),.05); box((1.8,.05,.09),mat('e9b83a',.35),(0,-.35,1.86),.02)
    for x in(-1,1):
        p=tube([(x*.86,-.92,.88),(x*.8,-.62,1.4),(x*.74,-.35,1.86)],.035,mat('e9b83a',.35)); box((.06,1.9,.8),mat('e9b83a',.35),(x*.88,.1,.5),.02); box((.05,.06,1.1),mat('e9b83a',.35),(x*.82,.75,1.35))
    box((1.7,1.6,.05),mat('cfcabb',.8),(0,.45,1.9)); 
    for x in(-.4,.4): box((.56,.5,.16),mat('51423a',.8),(x,.05,.42),.05); box((.56,.16,.75),mat('51423a',.8),(x,.36,.85),.06); box((.3,.12,.2),mat('51423a',.8),(x,.36,1.36),.05)
    cyl(.05,.02,dk,(0,-.3,1.72)); box((.26,.03,.08),dk,(0,-.33,1.72),.01)
    sg=box((.62,.3,.2),mat('f4f1e6',.5,.35),(0,-.05,2.06),.03); text('У',.17,mat('c4261d',.5,.5),(0,-.215,2.06))
    # улица едет назад
    box((60,60,.02),mat('6d9a55',.95),(0,20,-.02)); box((7,60,.024),mat('4a4c50',.9),(0,20,-.01))
    mv=[]; r=random.Random(4)
    for i in range(12): mv.append((box((.16,1.8,.03),mat('eceadf',.8),(-1.6,3+3.6*i,0)),3+3.6*i,43.2))
    for i in range(16):
        x=r.choice((-1,1))*r.uniform(4.6,9); y=2+2.6*i; e=bpy.data.objects.new('tr',None); A.objects.link(e); cyl(.11,1.2,mat('6b4a30',.9),parent=e); ball(.95,mat(r.choice(('4f8a45','5f9a4a','3f7a44')),.95),(0,0,1.9),(1,1,1.15),parent=e,n=14); e.location=(x,y,0); mv.append((e,y,41.6))
    light('SUN',(0,0,0),(.5,1.2,-1.3),3.6,col=(1,.95,.85)); light('AREA',(0,-2.6,2.0),(0,0,1.1),45,1.6,(1,.95,.9))
    st=Man(skin='e2ae88',top='4f8ab0',bottom='3a4256',hair='5b3a1f',style='messy',h=.98); ins=Man(skin='c98f66',top='7a6a4a',bottom='3b3a38',hair='a9a9a9',beard='a9a9a9',old=True)
    for o in [ball(.15,mat('6a5636',.9),(0,.01,.225),(.95,1.02,.42),parent=ins.head),cyl(.115,.012,mat('6a5636',.9),(0,-.1,.205),parent=ins.head)]: pass
    G=Guitar(); cb=box((.2,.015,.25),mat('8a5a34',.7)); pp=box((.165,.005,.21),mat('f7f5ee',.8)); 
    cup=cyl(.035,.09,mat('f1efe8',.4),r2=.042,n=20)
    stamp=text('СДАЛ!',.2,mat('c01510',.7,.12),(0,-1.45,1.0),(math.pi/2,-.18,0)); 
    def road(T,v):
        for o,y0,L in mv: o.location.y=(y0+v*T)%L+1.5
    def drive(mode):
        def f(t,T):
            world((.35,.6,.95),.75); road(T,3.2); sh=(.012*math.sin(T*47)+.01*math.sin(T*61)) if mode=='s' else 0
            b=T*136/60; 
            if mode=='s': pl=.05+.11*ramp(t,1.35,1.6)+.1*ramp(t,2.75,3.0); lit=[1.*(t%1.4<.7 and k<2 or t%1.4>=.7 and k>=2) for k in range(4)]; stt=-.6+1.2*ramp(t,.9,1.1)-1.2*ramp(t,1.6,1.8)+1.2*ramp(t,2.95,3.1)
            else: pl=-.02; lit=(0,)*4; stt=math.sin(b*2*math.pi)
            G.set(plat=pl,lit=lit,head=8,red=8,strg=[.3+.6*max(0,math.sin(T*15+k)) if mode!='s' else .25 for k in range(6)])
            play(st,G,T,at=(.38+sh,.02,0),strum=stt,plat=pl,pelvis=(0,.02,.6),off=(-.1,-.24,.27),tilt=.42,scale=.84,nod=(abs(math.sin(math.pi*b)) if mode!='s' else 0),fL=(.12,-.5,.2),fR=(-.12,-.5,.2),hpitch=.12 if mode=='s' else 0.1,hyaw=.2 if mode=='s' else -.05)
            if mode!='s':     # левая рука сама зажимает на грифе, тележки уехали к головке
                l=G.p(-.045,.22+.06*math.sin(t*4),.0); R=G.root.matrix_world.to_3x3().normalized(); st.pose(at=(.38,.02,0),pelvis=(0,.02,.6),lean=-.04,hL=('w',l),hR=('w',G.p(.045+stt*.045,.69,.062)),handL=frame(R@V((.25,-.1,1)),R@V((-1,0,0)),V()).to_3x3(),handR=frame(R@V((-.35,-1,-.15)),R@V((0,0,1)),V()).to_3x3(),eL=(.5,.1,-1),eR=(-1,.35,-.2),fL=(.12,-.5,.2),fR=(-.12,-.5,.2),hpitch=.05+.13*abs(math.sin(math.pi*b)),hyaw=-.05,hroll=.06*math.sin(math.pi*b))
            if mode=='s': st.face(1.35,(.2,-.4),1.2,(.9,.35+.1*math.sin(T*30)),.45)
            else: st.face(1.1,(-.1,.1),.8,smile=True)
            talk=(mode=='s') and any(a<t<b_ for a,b_ in((.4,1.1),(1.7,2.5),(3.1,4.2)))
            h=V((-.12,-.36,1.03)) if mode=='s' else V((-.1,-.34,1.05+.06*0))
            sip=0 if mode=='s' else ramp(t,.5,.9)*(1-ramp(t,1.7,2.0)); hr=V((-.16,-.33,.95)).lerp(V((-.03,-.23,1.23)),sip)
            ins.pose(at=(-.4,.04,0),pelvis=(0,.02,.58),hL=(.1,-.36,.92),hR=tuple(hr),fL=(.12,-.5,.2),fR=(-.12,-.5,.2),hyaw=.5 if mode=='s' and t>.3 else .35*(1-sip),hpitch=-.1*sip,eR=(-.6,.3,-.8)); ins.face(.75 if mode=='s' else .55,(.4,0),.1,(1,.25+.7*abs(math.sin(T*12))*talk),smile=mode!='s' and sip<.5)
            cup.matrix_world=Matrix.Translation(ins.P['haR'].matrix_world.translation+V((-.01,-.05,-.03)))@Matrix.Rotation(-.8*sip,4,'X'); q=ins.P['haL'].matrix_world.translation+V((0,-.045,.03)); cb.matrix_world=Matrix.Translation(q)@Matrix.Rotation(-.35,4,'X'); pp.matrix_world=Matrix.Translation(q+V((0,.012,.005)))@Matrix.Rotation(-.35,4,'X')
            stamp.hide_render=not(mode=='e' and t>1.15); 
            if mode=='s': cam(c,(.05-.03*t+.004*math.sin(T*9),-3.15+.09*t,1.5+.004*math.sin(T*13)),(.06,0,1.2),37)
            elif mode=='g': cam(c,(.72,-1.75+.05*t,1.42),(.5,-.1,1.1),38)
            else: q=ramp(t,1.15,1.28); stamp.scale=(1.9-.9*q,)*3; cam(c,(.0+.02*math.exp(-max(0,t-1.28)*8)*(t>1.28)*math.sin(t*90),-3.1,1.5),(.06,0,1.2),37)
        return f
    return [(0,4.5,(A,),drive('s')),(4.5,6.265,'ins',('e2ae88','4f8ab0','left',42.437)),(6.265,9.2,(A,),drive('g')),(9.2,11.9,(A,),drive('e'))]
SUB=[(.4,1.3,'— Первая…'),(1.7,2.6,'— Вторая…'),(3.1,4.4,'— А теперь отпускай.')]
SLOGAN='Сдал |с первого раза.'
