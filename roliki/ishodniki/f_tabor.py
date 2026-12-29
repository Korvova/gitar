from lib import *
import numpy as np
from temp import beat as BT
import f_kostyor
def build(c):
    A=coll('dom'); wall=mat('7f8f86',.9); room(6.2,4.6,2.9,wall,mat('8a6647',.6)); box((3.4,1.9,.02),mat('b7a98c',.95),(0,-1.6,.01))
    box((2.3,.95,.42),mat('5a6f86',.9),(0,-.62,.24),.09); box((2.3,.26,.95),mat('5a6f86',.9),(0,-.2,.55),.1)
    for x in(-1,1): box((.24,.95,.66),mat('506379',.9),(x*1.2,-.62,.34),.09)
    box((.5,.16,.42),mat('e0a83a',.9),(.82,-.4,.64),.07)
    cyl(.02,1.5,mat('2c2c30',.4),(2.1,-.4,0)); cyl(.26,.3,mat('ffdfae',.6,3),(2.1,-.4,1.45),.16); light('POINT',(2.0,-.7,1.55),(0,0,0),70,2,(1,.78,.5))
    box((.9,.5,.05),mat('6a4a30',.5),(-1.05,-1.75,.42),.02); [cyl(.02,.4,mat('6a4a30',.5),(-1.05+x,-1.75+y,0),n=10) for x in(-.38,.38) for y in(-.18,.18)]; cyl(.045,.1,mat('d8553a',.4),(-.85,-1.75,.445),.05); box((.24,.17,.03),mat('3a4a7a',.6),(-1.2,-1.72,.46))
    box((.75,.4,1.3),mat('6a4a30',.6),(-2.5,-.25,.65),.02); [box((.05,.24,r_),mat(cc,.7),(-2.72+.07*i,-.36,.8+r_/2)) for i,(cc,r_) in enumerate((('a8452f',.3),('3d6b80',.26),('c9a23c',.33),('4a6a4a',.28),('7a4a7a',.31)))]
    light('AREA',(-1.6,-4.2,2.5),(0,-.8,1.1),200,1.8,(1,.93,.84)); light('AREA',(2.4,-3.6,2.2),(0,-.8,1.1),80,1.5,(.75,.86,1)); cl=light('AREA',(0,-1.3,2.3),(0,-.6,.8),18,1.2,(1,.6,.3))
    man=Man(skin='dba482',top='9aa7b5',bottom='4a5160',hair='3a2418',style='messy',shoes='c9574a'); G=Guitar()
    # облако мысли: контур с картинкой костра
    CW,CH=1.92,1.08; n=96; pts=[]
    for i in range(n):
        a=2*math.pi*i/n; q=1+.055*abs(math.sin(a*4.5)); x=CW*.5*q*math.copysign(abs(math.cos(a))**.62,math.cos(a)); z=CH*.5*q*math.copysign(abs(math.sin(a))**.62,math.sin(a)); pts.append((x,z))
    me=mesh([(0,0,0)]+[(x,0,z) for x,z in pts],[(0,1+i,1+(i+1)%n) for i in range(n)]); uv=me.uv_layers.new(name='u')
    for l in me.loops: v=me.vertices[l.vertex_index].co; uv.data[l.index].uv=(.5+v.x/(CW*1.13),.5+v.z/(CH*1.13))
    im=bpy.data.materials.new('kino'); im.use_nodes=True; nt=im.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); tx=nt.nodes.new('ShaderNodeTexImage'); nt.links.new(tx.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o_.inputs[0]); tx.extension='EXTEND'; e.inputs[1].default_value=1.0
    P0=V((.1,-1.0,2.02)); scr=obj(me,im,P0,False); wh=mat('f6f8fb',.8,.35); puf=[]
    r=random.Random(2)
    for i in range(0,n,4): x,z=pts[i]; puf.append((ball(r.uniform(.085,.13),wh,P0+V((x*1.03,.05,z*1.03)),(1,.45,1),n=14),P0+V((x*1.03,.05,z*1.03)),r.random()))
    for q,p in((.055,(-.42,-.98,1.42)),(.035,(-.32,-.96,1.36))): puf.append((ball(q,wh,p,n=14),V(p),.3))
    # платок из мечты падает в комнату
    N=12; sv=[((i/N-.5)*.42,(j/N-.5)*.42,0) for i in range(N+1) for j in range(N+1)]; shw=obj(mesh(sv,[(i*(N+1)+j,(i+1)*(N+1)+j,(i+1)*(N+1)+j+1,i*(N+1)+j+1) for i in range(N) for j in range(N)]),mat('d8432f',.8)); shw.modifiers.new('s','SOLIDIFY').thickness=.006
    def kadr(T):
        p=str(ROOT/'kadry/kostyor'/('%04d.jpg'%round(T*24)))
        import os,sys
        if 'all' not in sys.argv and not os.path.exists(p): p=str(ROOT/'kadry/kostyor/0156.jpg')   # только для проб
        
        # общий вид сцены добавляет контраст поверх готового кадра: заранее снимаем его кривой
        import tempfile; q=os.path.join(tempfile.gettempdir(),'kino_%d.png'%round(T*24)); im0=bpy.data.images.load(p); w_,h_=im0.size; px=np.empty(w_*h_*4,'f'); im0.pixels.foreach_get(px); im0.colorspace_settings.name='Non-Color'; im0.pixels.foreach_get(px)
        px=px.reshape(-1,4); px[:,:3]=np.interp(px[:,:3]*255,[0,6,57,122,225,255],[0,16,69,120,197,225])/255; im0.colorspace_settings.name='Non-Color'
        o2=bpy.data.images.new('k',w_,h_); o2.colorspace_settings.name='Non-Color'; o2.pixels.foreach_set(px.ravel()); o2.filepath_raw=q; o2.file_format='PNG'; o2.save(); bpy.data.images.remove(o2); bpy.data.images.remove(im0); p=q
        if tx.image: old=tx.image; tx.image=bpy.data.images.load(p); bpy.data.images.remove(old)
        else: tx.image=bpy.data.images.load(p)
        tx.image.colorspace_settings.name='AgX Base sRGB'
    def base(T):
        world((.5,.55,.6),.4); kadr(T); b=BT(T); st=math.sin(b*2*math.pi); nod=abs(math.sin(math.pi*b)); cl.data.energy=18+5*math.sin(T*17)
        for o,p,f in puf: o.location=p+V((0,0,.012*math.sin(T*2+f*7)))
        play(man,G,T,at=(0,-1.0,0),pelvis=(0,.22,.52),off=(-.1,-.24,.25),tilt=.36,strum=st,plat=.05+.13*(.5+.5*math.sin(b*.8)),nod=nod*.8,fL=(.16,-.4,.075+.05*max(0,math.sin(math.pi*b))),fR=(-.16,-.4,.075),hroll=.08*math.sin(b*math.pi/2),hyaw=.1)
        G.set(plat=G.plat,head=14,red=14,strg=[.4+.6*max(0,math.sin(b*7+k)) for k in range(6)],lit=[max(0,math.sin(b*6+k)) for k in range(4)])
    def ot(t,T):
        """отъезд: кадр выплывает из облака"""
        base(T); shw.location=(0,0,-5); man.face(.09,(0,0),.8,smile=True); u=ramp(t,.15,2.9); f=36; d0=CW*1.13*.93*f/36*.0+ (CW*.79)*f/36; q=V(P0)+V((0,-d0,0)); e_=V((.15,-5.0,1.62)); L=V(P0); E=V((.05,-.6,1.42)); cam(c,q.lerp(e_,u),L.lerp(E,u),f)
    def dom(t,T):
        base(T); u=sat((t-.35)/1.25); x,y=.8,-1.2; p=V((x+.16*math.sin(t*4.5)*(1-u),y+.74*u,1.75)); p.z=1.62-.73*u; k=1-u
        shw.location=p if t>.35 else (0,0,-5); shw.rotation_quaternion=Quaternion((1,.4,0),.5*math.sin(t*5)*k+.0); 
        for v,(a,b_,_) in zip(shw.data.vertices,sv): v.co=(a,b_,.05*math.sin(a*14+t*7)*k+.03*math.sin(b_*16+t*5)-.0)
        shw.data.update(); man.face(.09 if t<1.55 else 1.35,(.75 if t>1.55 else 0,-.5 if t>1.55 else 0),.8 if t<1.55 else 1.4,smile=True); cam(c,(.35-.05*t,-4.1+.08*t,1.6),(.1,-.7,1.4),36)
    return [(6.5,10.0,(A,),ot),(10.0,11.765,'ins7',('dba482','9aa7b5')),(11.765,14.6,(A,),dom)]
SUB=[(.3,2.6,'Ночь. Костёр. Гитара.'),(9.0,11.4,'А вообще-то он дома, на диване.')]
SLOGAN='Окунись: каково это — |сыграть такую!'
