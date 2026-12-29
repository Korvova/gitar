from lib import *
def dym(m,n=30): return tube([(0,0,.01*i) for i in range(n)],.01,m,n=8)
def dym_mat(a=.2):
    m=bpy.data.materials.new('dym'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new
    o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); t=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); e.inputs[0].default_value=(.8,.86,.95,1); e.inputs[1].default_value=.8
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; s=N('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; k=N('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=a
    L=nt.links.new; L(lw.outputs['Facing'],s.inputs[1]); L(s.outputs[0],k.inputs[0]); L(k.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; return m
def dym_go(o,p,T,h,seed,n=30,w=1.):
    """струйка дыма высотой h от точки p"""
    if h<=.01: o.location=(0,0,-9); return
    o.location=p; v=o.data.vertices
    for i in range(n):
        u=i/(n-1); z=h*u; x=w*(.09*u*math.sin(z*9-T*2.6+seed)+.05*u*math.sin(z*17-T*3.7+seed*2)); y=.04*u*math.sin(z*11-T*2+seed*3); r=(.003+.02*u)*(1-u**3*.85)*(1 if u<1 else .1)
        for j in range(8): a=j*math.pi/4; v[i*8+j].co=(x+r*math.cos(a),y+r*math.sin(a),z)
    o.data.update()
def build(c):
    A=coll('prazdnik'); room(5.4,4.6,2.7,mat('44587a',.9),mat('7a573b',.6))
    r=random.Random(4); cols=('e8552e','e8b23a','4aa3a0','d9608a','7a6ad0')
    for i in range(17):
        x=-2.4+.3*i; z=2.35-.22*math.sin(math.pi*((i%6)/5)); f=mesh([(-.11,0,0),(.11,0,0),(0,0,-.22)],[(0,1,2)]); obj(f,mat(cols[i%5],.8),(x,-.06,z),False)
    for x,y,z,cc in((-2.0,-.5,1.95,0),(-1.72,-.35,2.2,1),(2.0,-.5,2.0,2),(1.72,-.35,2.25,3)): ball(.17,mat(cols[cc],.25),(x,y,z),(1,1,1.2)); tube([(x,y,z-.2),(x+.03,y,z-.7),(x,y,z-1.2)],.003,mat('dddddd',.6),n=5)
    cyl(.75,.04,mat('efe6d8',.7),(0,-1.75,.72),n=48); cyl(.76,.2,mat('efe6d8',.8),(0,-1.75,.53),n=48); cyl(.05,.6,mat('6a4a30',.6),(0,-1.75,0))
    # торт
    cy=-1.95; cyl(.27,.01,mat('ffffff',.3),(0,cy,.76)); cyl(.23,.13,mat('f3c6cf',.6),(0,cy,.77)); cyl(.235,.03,mat('8a4a34',.4),(0,cy,.885)); [ball(.024,mat('d8302f',.3),(.19*math.cos(a*.7),cy+.19*math.sin(a*.7),.93),n=10) for a in range(9)]
    CN=[(x,cy+y) for x,y in((-.12,0),(-.06,.05),(0,-.03),(.06,.05),(.12,0))]; sm_=dym_mat(); fl=[];sk=[]
    for i,(x,y) in enumerate(CN): cyl(.009,.1,mat(cols[i],.5),(x,y,.915),n=10); fl.append(obj(rev([(.001,0),(.013,.018),(.009,.04),(.001,.065)],10),mat('ffb84a',.5,9))); sk.append(dym(sm_))
    ck=light('POINT',(0,cy-.05,1.12),(0,0,0),20,1.5,(1,.6,.25)); key=light('AREA',(-1.7,-4.3,2.5),(0,-1.2,1.1),70,1.6,(1,.92,.82)); fil=light('AREA',(2.2,-3.9,2.1),(0,-1.2,1.1),40,1.5,(.7,.82,1)); rim=light('AREA',(0,-.3,2.6),(0,-1.3,1),45,1.2,(1,.75,.5))
    girl=Man(skin='e8b797',top='e8b23a',skirt='d9608a',bottom='d9608a',shoes='ffffff',hair='6b3f22',style='braid',fem=True,h=.76); hat=cyl(.055,.15,mat('e8552e',.6),(0,.02*.76,.27*.76),.004,parent=girl.head)
    dad=Man(skin='dba482',top='4a6a8a',bottom='30343f',hair='3a2418',style='messy',h=1.02); mum=Man(skin='e2ae88',top='4aa3a0',skirt='2f5a6a',hair='b5532a',style='long',fem=True,h=.96); g1=Man(skin='c98f66',top='7a6ad0',bottom='2c3040',hair='1b1512',style='curls',h=.74); gm=Man(skin='e0b394',top='8a5a86',skirt='4b4f6b',hair='dcdcdc',style='bun',fem=True,old=True,h=.9)
    cyl(.05,.14,mat('4aa3a0',.6),(0,.01,.2),.004,parent=g1.head)
    fork=[cyl(.005,.16,mat('d0d4da',.2,metal=1),n=8),box((.07,.05,.05),mat('f3c6cf',.6))]
    G=Guitar(); match=[cyl(.004,.09,mat('d8b98a',.7),n=8),ball(.012,mat('ffb84a',.5,10),n=10)]
    def base(T,lit,smoke,mode):
        world((.12,.15,.24),.5+.25*(mode>0)); f=1+.15*math.sin(T*19)
        for i,(o,(x,y)) in enumerate(zip(fl,CN)): on=lit[i]; o.location=(x,y,1.017) if on>0 else (0,0,-9); o.scale=(1,1,(1+.2*math.sin(T*17+i*2))*max(.01,on))
        ck.data.energy=5*sum(lit)*f; rim.data.energy=45; key.data.energy=70 if mode==0 else 130; fil.data.energy=40 if mode==0 else 65
        for i,(o,(x,y)) in enumerate(zip(sk,CN)): dym_go(o,V((x,y,1.02)),T,smoke*(.8+.1*i),i*1.7)
        for o in match: o.location=(0,0,-9)
        fork[0].location=fork[1].location=(0,0,-9); G.at(Matrix.Translation((0,0,-9)))
    def gosti(t,T,mode):
        z=0 if mode else abs(math.sin(T*3)); e=1.5 if mode else 1; mo=(1,1.7) if mode else (1.2,.5); lk=(0,-.3) if not mode else (0,-.1)
        mum.pose(at=(-.82,-.95,0),yaw=.25,hL=(.1,-.24,1.18+.03*z),hR=(-.08,-.24,1.18),eL=(1,.1,-.6),eR=(-1,.1,-.6),hpitch=.12); mum.face(e,lk,.4+mode,mo,smile=not mode)
        g1.pose(at=(-1.35,-1.35,0),yaw=.6,hL=(.16,-.3,1.0),hR=(-.18,-.28,1.05),hpitch=.05); g1.face(e,lk,.4+mode,mo,smile=not mode)
        gm.pose(at=(1.38,-1.25,0),yaw=-.55,hL=(.2,-.3,.95),hR=(-.18,-.34,1.12),hpitch=.05); gm.face(e,lk,.4+mode,mo,smile=not mode)
        h=gm.P['haR'].matrix_world.translation; fork[0].location=h+V((0,-.02,.02)); fork[0].rotation_quaternion=Quaternion((1,0,0),1.2)
        d=0 if not mode else ramp(t,1.2,1.7)**2; fork[1].location=h+V((0,-.17,.09-.95*d)); fork[1].rotation_quaternion=Quaternion((1,0,0),2.5*d)
    def papa(mode,**k):
        kw=dict(at=(.82,-.95,0),yaw=-.25,hL=(.26,-.2,1.0),hR=(-.2,-.28,1.05),hpitch=.12); kw.update(k); dad.pose(**kw)
    def zagad(t,T):
        """загадала и дунула"""
        b=ramp(t,2.6,2.9); lit=[1-ramp(t,2.75+.07*i,2.85+.07*i) for i in range(5)]; base(T,lit,.75*ramp(t,2.95,4.3)*1.0,0); gosti(t,T,0); papa(0); dad.face(1,(0,-.3),.4,smile=True)
        girl.pose(at=(0,-1.38,0),hL=(.045,-.21,1.12),hR=(-.045,-.21,1.12),eL=(1,.1,-.6),eR=(-1,.1,-.6),lean=.05+.17*b,hpitch=.02+.12*b); girl.face(.07,(0,0),.7,(.7,.25) if t<2.4 else (.5,.8),smile=t<.5)
        cam(c,(.25-.05*t,-4.35+.2*t,1.52),(0,-1.4,1.12),40)
    def fary(t,T):
        """в дыму зажигаются фары"""
        base(T+0,[0]*5,.75+.12*t,0); key.data.energy=48; fil.data.energy=42; rim.data.energy=110; world((.05,.06,.1),.5)
        for m in(girl,dad,mum,g1,gm): m.pose(at=(0,9,0))
        fork[0].location=(0,0,-9); fork[1].location=(0,0,-9); e=ramp(t,.55,.62)*(1 if t>.8 else (t<.7)); G.at(Matrix.Translation((.0,-1.35,1.32+.03*t))@Matrix.Rotation(.12*math.sin(t),4,'Z')@Matrix.Rotation(-.16,4,'Y')@HOLD.to_4x4()@Matrix.Translation((0,-.5,0)))
        G.set(head=.1+24*e,red=.1+16*e,plat=.06+.12*ramp(t,.9,1.7),strg=[ramp(t,1+.08*i,1.1+.08*i)*.7 for i in range(6)],lit=[ramp(t,1.2,1.3)]*4); cam(c,(-.25+.12*t,-3.15+.05*t,1.3),(0,-1.4,1.24),38)
    def igraet(t,T):
        base(T,[0]*5,1.0+.05*t,1); gosti(t,T,1); papa(1,hL=(.24,-.2,.85),hR=(-.24,-.2,.85)); dad.face(1.55,(-.5,-.2),1.5,(1,1.8)); b=T*136/60
        play(girl,G,t,at=(0,-1.25,0),strum=math.sin(b*2*math.pi),plat=.06+.12*(.5+.5*math.sin(t*2.2)),nod=abs(math.sin(math.pi*b)),scale=.84,side=.07*math.sin(math.pi*b),twist=.1*math.sin(math.pi*b/2),off=(-.05,-.2,.23)); G.set(plat=G.plat,head=16,red=16,strg=[.4+.6*max(0,math.sin(T*15+k)) for k in range(6)],lit=[max(0,math.sin(T*13+k)) for k in range(4)]); girl.face(1.05 if t<1.6 else .08,(.1,0),.8,smile=True)
        cam(c,(-.5+.14*t,-4.5+.12*t,1.6),(0,-1.3,1.1),38)
    def papa_toje(t,T):
        """папа зажигает свечу и дует сам"""
        on=ramp(t,.75,.9)*(1-ramp(t,1.95,2.05)); base(T,[0,0,on,0,0],0,1); gosti(3+t,T,1); fork[1].location=(0,0,-9)
        play(girl,G,T,at=(-.42,-1.05,0),yaw=.15,strum=math.sin(T*136/30*math.pi),plat=.1+.05*math.sin(T*2),scale=.84,off=(-.05,-.2,.23)); G.set(plat=G.plat,head=12,red=14,strg=[.7]*6); girl.face(1.1,(.8,-.1),.7,smile=True); mum.pose(at=(-1.05,-.72,0),yaw=.3,hL=(.1,-.24,1.18),hR=(-.08,-.24,1.18),eL=(1,.1,-.6),eR=(-1,.1,-.6)); mum.face(1.2,(.8,-.1),.8,smile=True)
        a=ramp(t,.05,.65)*(1-ramp(t,1.0,1.3)); hw=V((.32,-1.55,1.0)).lerp(V((CN[2][0]+.05,cy+.1,1.13)),a); dn=ramp(t,1.6,1.9)*(1-ramp(t,2.3,2.7)); up=ramp(t,2.5,2.9)
        dad.pose(at=(.36,-1.22,0),yaw=.12,hR=('w',hw),hL=(.1,-.3,1.15) if t<2.4 else (.3,-.35,1.1+.25*up),lean=.22+.16*dn-.2*up,hpitch=.1+.12*dn-.15*up); dad.face(1.1 if t<1.3 or t>2.4 else .07,(-.3,-.6) if t<2.4 else (0,.2),.6+.8*up,(.5,.8) if 1.6<t<2.3 else (1,.3),smile=t>2.3 or t<.9)
        if t<1.25: h=dad.P['haR'].matrix_world.translation; match[0].location=h+V((-.03,-.02,0)); match[0].rotation_quaternion=Quaternion((0,1,0),-.9); match[1].location=h+V((-.10,-.02,.06))
        if t>2.05: dym_go(sk[2],V((*CN[2],1.02)),T,.7*ramp(t,2.05,3.3),5)
        cam(c,(.12+.02*t,-4.75+.12*t,1.62),(-.02,-1.3,1.23),40)
    return [(0,4.0,(A,),zagad),(4.0,6.0,(A,),fary),(6.0,7.75,'ins',('e8b797','e8b23a','left',42.437)),(7.75,10.75,(A,),igraet),(10.75,14.25,(A,),papa_toje)]
SUB=[(.4,3.0,'Она загадала: хочу научиться играть.')]
SLOGAN='От «хочу научиться» до «умею играть» — |пара мгновений.'
