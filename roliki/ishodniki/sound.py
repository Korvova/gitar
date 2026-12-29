"""python src/sound.py ФИЛЬМ [ширина] — звук, финал, подписи и сборка mp4"""
import sys,json,subprocess,glob,os; import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,lfilter; from pathlib import Path; from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent; F=sys.argv[1]; SR=44100; rng=np.random.default_rng(3)
n=int((R/f'kadry/{F}/n.txt').read_text()); D=n/24; TOT=D+4.2; N=int(TOT*SR); mx=np.zeros((N,2)); vo=np.zeros((N,2)); mus=np.zeros((N,2))
def bp(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
def add(b,x,t,g=1,pan=0):
    i=int(t*SR); x=np.asarray(x); x=x[:max(0,N-i)]
    if x.ndim==1: x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
    b[i:i+len(x)]+=x*g
tt=lambda d: np.arange(int(d*SR))/SR
nz=lambda d: rng.standard_normal(int(d*SR))
def env(x,a,r):
    k=np.arange(len(x)); e=np.minimum(1,k/(a*SR+1))*np.minimum(1,(len(x)-k)/(r*SR+1)); return x*(e if x.ndim==1 else e[:,None])
def f0(m): return 440*2**((m-69)/12)
def ks(m,d=1.2,br=.5,dec=.996):
    P=SR/f0(m); L=int(P); e=rng.uniform(-1,1,L); e=bp(e,None,1500+7000*br); x=np.zeros(int(d*SR)); x[:L]=e; a=np.zeros(L+2); a[0]=1; a[L]=-dec*.5; a[L+1]=-dec*.5
    y=lfilter([1],a,x); return env(y/np.abs(y).max(),.001,.08)
def dist(m,d=.4,ch=(0,7,12),g=7):
    x=sum(ks(m+c,d,.8,.998) for c in ch); return env(bp(np.tanh(g*x),90,4800),.002,.05)*.5
def kick(): t=tt(.3); return np.sin(2*np.pi*(48*t+ (1-np.exp(-t*30))*4.5))*np.exp(-t*11)
def snare(): t=tt(.25); return bp(nz(.25),900,9000)*np.exp(-t*18)*.35+np.sin(2*np.pi*185*t)*np.exp(-t*25)*.6
def hat(): t=tt(.06); return bp(nz(.06),7000)*np.exp(-t*70)*.3
def whoosh(d=.7): x=nz(d); u=np.linspace(0,1,len(x)); return bp(x,250,2600)*np.sin(np.pi*u)**2*.5
def thump(): t=tt(.4); return np.sin(2*np.pi*70*t*np.exp(-t*2))*np.exp(-t*12)+bp(nz(.4),None,700)*np.exp(-t*25)*.8
def click(): t=tt(.03); return bp(nz(.03),1500,7000)*np.exp(-t*200)
def bell(m,d=1.5): t=tt(d); return sum(a*np.sin(2*np.pi*f0(m)*k*t) for k,a in((1,1),(2.76,.4),(5.4,.15)))*np.exp(-t*3.5)*.4
def rev(d=1.8):
    t=tt(d); f=38+95*np.interp(t,[0,.25,.6,.8,1.25,d],[0,.35,.12,.9,.35,.08]); ph=np.cumsum(f)/SR; x=sum(np.sin(2*np.pi*ph*k+k)*1/k**.7 for k in range(1,14)); return env(bp(np.tanh(2.2*x+nz(d)*.25),40,2600),.05,.35)*.4
def crowd(d): x=bp(nz(d),350,2600)*.5+bp(nz(d),900,1500)*.5; m=1+.25*np.sin(2*np.pi*.7*tt(d))+.15*np.sin(2*np.pi*2.27*tt(d)); return env(np.stack([x*m,np.roll(x,900)*m],1),.35,.6)*.5
def door(): t=tt(.9); f=260+140*np.sin(2*np.pi*1.3*t)+60*np.sin(2*np.pi*4*t); x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(rng.random(len(t))<.6); return env(bp(x,300,2200),.05,.2)*.25
song,sr=sf.read(R.parent/'gitar_voice_song/Song/Song.wav'); assert sr==SR; song=song/np.abs(song).max()*.95
BAR=240/136; A=42.437
def play(t0,pos,t1=None,g=.8,lo=None,hi=None,fi=.02,fo=.05):
    d=(t1 or TOT)-t0; x=song[int(pos*SR):int((pos+d)*SR)].copy(); add(mus,env(bp(x,lo,hi),fi,fo),t0,g)
def muz(t0,t1,g=.22,inst=bell):
    s=60/104; seq=[72,76,79,84,83,79,76,74,72,76,81,79,77,74,71,67]; k=0; t=t0
    while t<t1-.1: add(mus,bp(inst(seq[k%16]),200,3500),t,g); (k%2==0) and add(mus,bp(inst(seq[k%16]-24),None,900),t,g*.9); t+=s/2*(1.33 if k%2==0 else .67); k+=1
G={}
def V(i,t,g=1,sp=1): G[i]=t; VO.append((i,t,g,sp))
VO=[]; end=D
if F=='babushka':
    muz(0,4.0); add(mx,whoosh(.8),4.75,1.1); add(mx,click(),5.6,.9); add(mx,rev(1.5),5.55,.8); play(7.0,A); add(mx,crowd(5.6),8.75,.35); add(mx,thump(),15.3,.35); V(1,.3); V(2,2.7); V(3,end+1.0)
if F=='klub':
    add(mx,bp(nz(9.2),60,300)*.05,0,1)
    for t,m in((.5,52),(1.2,59),(4.45,50),(6.4,47)): add(mus,ks(m,2,.2,.99),t,.16)
    V(4,1.85,1,1.12); V(5,4.7,1,.92); add(mx,door(),6.75,1); 
    for k in range(5): add(mx,thump(),7.35+.28*k,.18)
    play(9.2,A,11.9,.85,150,6500); play(11.9,A+2.7,None,.33,200,2500,.1); V(6,9.7,1.25,1.12)
    for t in(12.45,12.85,13.5): add(mx,click(),t,.8); add(mx,bell(88,.5),t,.16)
    add(mx,rev(1.0),13.5,.35); V(7,end+.6)
if F=='kot':
    muz(0,2.8,.13); V(12,.25)
    sc=[45,48,52,57,60,64,67,69]
    for k in range(10): add(mus,dist(sc[k*3%8]+0,.32,(0,7)),2.95+.224*k,.55); add(mx,click(),2.95+.224*k,.4)
    play(5.4,A); add(mx,thump(),9.35,.5); V(13,end+.9)
if F=='avtoshkola':
    e=np.sin(2*np.pi*tt(4.6)*42)+.5*np.sin(2*np.pi*84.5*tt(4.6)); add(mx,env(bp(e+nz(4.6)*.5,None,400),.1,.2),0,.14)
    V(8,.45);V(9,1.75);V(10,3.05)
    for t,m in((1.0,40),(1.7,43),(3.0,45)): add(mus,dist(m,.6),t,.6)
    for t in(1.38,2.78): add(mx,click(),t,.8); add(mx,rev(.7),t,.35)
    play(4.5,A); add(mx,thump(),10.4,1.1); V(11,end+.9)
if F=='dush':
    add(mx,env(bp(nz(5.7),1200,9000),.05,.1),0,.10); t=.0; 
    for k,m in enumerate([57,60,64,60,67,64,60,60,64,64,60,67]):   # напевает «па-па»
        d=.34; q=tt(d); fr=f0(m)*(1+.012*np.sin(2*np.pi*5.5*q)); s=np.sign(np.sin(2*np.pi*np.cumsum(fr)/SR)); s=sum(sosfilt(butter(2,(a*.85,a*1.15),'bp',fs=SR,output='sos'),s)*gg for a,gg in((700,1),(1150,.7),(2700,.25))); add(mus,env(s,.03,.08),.15+k*.353,.55)
    add(mus,dist(45,1.2),5.33,.9); add(mx,whoosh(.6),5.8,1); add(mx,thump(),6.45,1.6); add(mx,thump(),6.5,1); play(6.45,A-(8.4-6.45),None,.8); add(mx,crowd(TOT-6.7),6.5,.42); V(14,1.5); V(15,end+.9)
if F=='bethoven':
    add(mx,bp(nz(3.6),150,600)*.06,0)
    for k in range(9): add(mus,ks(55+[0,7,12][k%3],.5,.7),.3+.33*k,.07,(-1)**k*.5)
    V(16,.35); add(mx,rev(.9),2.6,.35)
    for t,m in zip((3.6,3.81,4.02,4.23),(43,43,43,39)): add(mus,dist(m,.2 if t<4.2 else 1.75,(0,12) if t<4.2 else (0,7,12,16),9),t,1.25); add(mx,thump(),t,.6 if t<4.2 else 1.6)
    add(mx,whoosh(1.2),4.25,.9); E=BAR/8; t=6.0; k=0; P=[38,43,43,43,39,41,41,41]
    while t<TOT-1.6:
        i=k%8; hold=.9 if i in(0,4) else .85; add(mus,dist(P[i],E*(1.0 if i in(0,4) else .9),(0,12) if i%4 else (0,7,12),8),t,1.0)
        if t>=6: add(mus,ks(P[i]+12,.5,.9),t,.35)
        if t>=7.7:
            if i in(0,3,4): add(mus,kick(),t,.9)
            if i in(2,6): add(mus,snare(),t,.75)
            add(mus,hat(),t,.5)
            if i in(0,4):
                for m in(P[i]+24,P[i]+31,P[i]+36): q=tt(E*3.6); s=((q*f0(m)*(1+.003*np.sin(2*np.pi*5*q)))%1)*2-1; add(mus,env(bp(s,300,3500),.05,.12),t,.09,(m%3-1)*.5)
        t+=E; k+=1
    add(mus,dist(31,1.6,(0,7,12)),t,1.2); add(mus,kick(),t,1); add(mus,snare(),t,.8); V(17,end+.9)
if F=='lift':
    muz(0,4.25,.2); V(18,.4); play(4.35,A-(8.8-4.35),6.9,.7,None,None,.01,.3); add(mx,bell(84),6.2,.5); add(mx,whoosh(.8),6.45,.5); play(6.75,A-(8.8-6.75),None,.85,fi=.25); add(mx,crowd(TOT-6.6),6.6,.4); V(19,end+.9)
if F=='koncert':      # народная мелодия, своя аранжировка: 6/8, такт 1,5 с, ля минор
    E=.25; CHD=dict(Am=[45,52,57,60,64],C=[48,52,55,60,64],D=[50,57,62,66,69],F=[41,53,57,60,65],E=[40,52,56,59,64])
    P=['Am','C','Am','C','D','F','Am','C','E','E','Am']
    for b,cn in enumerate(P):
        t=b*1.5; N5=CHD[cn]
        if b<10:
            for i,q in enumerate((0,2,3,4,3,2)): add(mus,ks(N5[q],1.3,.45,.998),t+i*E,(.42 if b<3 else .26)*(1.15 if i==0 else .85),(-1)**i*.25)
        if b>=3 and b<10:
            add(mus,dist(N5[0],1.45,(0,7,12),6),t,.42); add(mus,dist(N5[0],.7,(0,7),6),t+.75,.22)
            add(mus,kick(),t,1); add(mus,kick(),t+.5,.5); add(mus,snare(),t+.75,.85); [add(mus,hat(),t+i*E,.5) for i in range(6)]
            if b in(5,9): [add(mus,snare(),t+1+.125*k,.4+.12*k) for k in range(4)]
            q=tt(1.5); [add(mus,env(bp(sum(np.sin(2*np.pi*f0(m)*q*h)/h for h in(1,2,3)),200,2500),.08,.1),t,.05,(m%3-1)*.5) for m in N5[2:]]
    def lead(m,t,d,rock):   # соло: струна с вибрато, потом с перегрузом
        q=tt(d); f=f0(m)*(1+.007*np.sin(2*np.pi*5.6*q)*np.clip((q-.18)/.25,0,1)); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*h)/h for h in range(1,9))*(np.exp(-q*.9)+.15)
        if rock: x=np.tanh(3.2*x); x=bp(x,250,4200)*.55
        else: x=bp(x,150,3200)*.5
        x=env(x,.004,.05); add(mus,x,t,.95 if rock else .8); add(mus,x,t+.33,.2,.5); add(mus,x,t+.5,.12,-.5)
    ML=[(10,69,2),(12,69,4),(16,71,2),(18,72,4),(22,76,2),(24,74,3),(27,69,3),(30,69,4),(34,81,2),(36,81,4),(40,81,2),(42,79,3),(45,76,3),(48,76,6),(54,76,2),(56,80,2),(58,83,2),(60,81,9)]
    for i,m,l in ML: lead(m,i*E,l*E*.97+.03,i>=18)
    add(mus,dist(45,2.4,(0,7,12,15),7),15.0,.3)
    add(mx,crowd(3.2),0,.09); add(mx,thump(),3.12,1.0); add(mx,crowd(TOT-4.4),4.3,.22); add(mx,rev(.8),3.35,.35); V(22,.5); V(23,end+.75)
if F=='tasamaya':
    play(0,A-7.06,5.5,.5,700,4200,.15,.25); play(5.3,A-7.06+5.3,None,.88,fi=.35); add(mx,env(bp(nz(2.2),80,500),.05,.1),0,.10); add(mx,env(bp(nz(2.2),1500,9000),.05,.1),2.206,.045); add(mx,click(),5.27,.5); V(20,.5); V(21,end+.55)
if F=='tabor':      # «Цыганочка», народная, своя аранжировка: ля минор, темп разгоняется вместе с картинкой (temp.py)
    from temp import when,beat
    CH=[('Dm',(38,50,57,62,65)),('Am',(45,52,57,60,64)),('E',(40,52,56,59,64)),('Am',(45,52,57,60,64))]
    ML=[77,77,76,74,76,76,74,72,74,74,72,71,72,71,69,69]; BE=beat(end)
    clap=lambda: bp(nz(.09),900,5200)*np.exp(-tt(.09)*55)*.9
    def tab(t): return 1-sm_(t,8.2,9.9)          # табор тает, когда выныриваем из мечты
    def sm_(t,a,b): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
    def skr(m,t,d,g):  # скрипка
        q=tt(d); v=f0(m)*(1+.009*np.sin(2*np.pi*6*q)*np.clip(q/.15,0,1)); ph=2*np.pi*np.cumsum(v)/SR; add(mus,env(bp(sum(np.sin(ph*h)/h for h in range(1,10)),350,5200),.03,.05),t,g,-.35)
    b=0
    while b<BE-.01:
        t=when(b); d=when(b+1)-t; N5=CH[int(b//4)%4][1]; T=tab(t)
        add(mus,ks(N5[0] if b%2==0 else N5[1],.7,.4,.997),t,.62); th=t+d/2
        for j,m in enumerate(N5[2:]): add(mus,ks(m,.35,.6,.99),th+.008*j,.42,.2*(j-1))
        for e in(0,1):
            m=ML[int(b*2+e)%16]; te=when(b+e/2); add(mus,ks(m,.8,.55,.9975),te,.85,.1)
            if T>.02 and te>2.4: skr(m+(12 if b>=16 else 0)-(12 if b>=16 else 0),te,d*.48,.16*T)
        if T>.02:
            add(mus,kick(),t,.75*T); add(mus,clap(),th,.75*T,-.4); add(mus,clap(),th+.012,.6*T,.45)
            for e in range(4): add(mus,hat(),when(b+e/4),.35*T,.3)
        b+=1
    # финал: табор возвращается
    add(mus,kick(),end,1.0)
    for j,m in enumerate((45,52,57,60,64,69,76)): add(mus,ks(m,2.8,.6,.999),end+.018*j,.75,(j-3)*.12)
    add(mx,crowd(3.0),end-.15,.3); fk=bp(nz(min(9.9,TOT)),200,1800)*.10; r_=np.random.default_rng(8)
    fd=np.clip((9.9-tt(9.9))/1.8,0,1)[:len(fk)]; add(mx,fk[:len(fd)]*fd,0,.7)
    for _ in range(70):
        q=r_.uniform(0,9.0); add(mx,click(),q,r_.uniform(.15,.6)*tab(q),r_.uniform(-.5,.5))
    add(mx,crowd(6.2),2.6,.13); add(mx,whoosh(1.2),6.6,.5)
    V(24,.35); V(25,8.9); V(26,end-.55)
# голос
import librosa
for i,t,g,sp in VO:
    p=R/f'golos/{i:02d}.wav'
    if not p.exists(): print('нет голоса',i); continue
    x,s=sf.read(p); x=x.mean(1) if x.ndim>1 else x; x=librosa.resample(x,orig_sr=s,target_sr=SR); x,_=librosa.effects.trim(x,top_db=38)
    if sp!=1: x=librosa.effects.pitch_shift(x,sr=SR,n_steps=12*np.log2(sp))
    x=bp(x,70); x=x/(np.sqrt(np.mean(x**2))+1e-6)*.115; x=np.tanh(x*1.5)/1.5; add(vo,env(x,.005,.03),t,g)
    print(f'фраза {i}: {t:.2f}–{t+len(x)/SR:.2f}')
vo0=vo.copy()
def svod(vo):
    e=np.abs(vo).max(1); k=int(.06*SR); e=np.convolve(e,np.ones(k)/k,'same'); du=1-(.82 if F in('koncert','tabor') else .62)*np.clip(e/.05,0,1); w=int(.12*SR); du=np.convolve(np.pad(du,w,'edge'),np.ones(w)/w,'same')[w:-w]
    fade=np.minimum(1,(N-np.arange(N))/(1.0*SR)); o=(mus*.62*du[:,None]+mx*.55*du[:,None])*fade[:,None]+vo*1.55; o=np.tanh(o*1.1); o=o/np.abs(o).max()*.93
    return o
o=svod(vo0); tih=svod(vo0*0)
out=R/'sborka'; out.mkdir(exist_ok=True); sf.write(out/f'{F}.wav',o,SR); sf.write(out/f'{F}_bez_golosa.wav',tih,SR)
if len(sys.argv)>2 and sys.argv[2]=='audio': sys.exit()
# картинка: финал с названием, подписи
K=out/F; K.mkdir(exist_ok=True); [q.unlink() for q in K.glob('*.jpg')]
SUB,SL=json.loads((R/f'kadry/{F}/sub.json').read_text(encoding='utf-8')); f=lambda s,b=True: ImageFont.truetype('C:/Windows/Fonts/'+('ariblk.ttf' if b else 'arialbd.ttf'),s)
fr=sorted(glob.glob(str(R/f'kadry/{F}/[0-9]*.jpg'))); fin=sorted(glob.glob(str(R/'kadry/final/[0-9]*.jpg'))); assert len(fr)==n,(len(fr),n)
W,H=Image.open(fr[0]).size; u=H/720; S=lambda x:int(x*u)
def shade(d,xy,s,ft,fill,an='mm'): d.text(xy,s,font=ft,fill=fill,anchor=an,stroke_width=S(3),stroke_fill=(0,0,0))
for i in range(int(round(TOT*24))):
    t=i/24; im=Image.open(fr[i] if i<n else fin[min(i-n,len(fin)-1)]).convert('RGB'); d=ImageDraw.Draw(im)
    if i<n:
        d.text((S(22),S(18)),'Прототип. Компьютерная графика',font=f(S(14),0),fill=(225,225,225),stroke_width=1,stroke_fill=(0,0,0))
        for a,b,s in SUB:
            if a<=t<b: shade(d,(W/2,H-S(52)),s,f(S(30),0),(255,255,255))
    else:
        z=t-D; al=lambda a: min(1,max(0,(z-a)/.35))
        if al(.2): c=int(255*al(.2)); d.text((W/2,S(455)),'GuitarCar',font=f(S(82)),fill=(c,c,c),anchor='mm')
        if al(.9):
            a,b=(SL.split('|')+[''])[:2]; ft=f(S(38)); wa=d.textlength(a,font=ft); wb=d.textlength(b,font=ft); x=(W-wa-wb)/2; q=al(.9)
            d.text((x,S(545)),a,font=ft,fill=tuple(int(v*q) for v in(235,235,235)),anchor='lm'); d.text((x+wa,S(545)),b,font=ft,fill=tuple(int(v*q) for v in(255,122,46)),anchor='lm')
        d.text((W/2,S(672)),'Прототип. Гитара-тренажёр в разработке',font=f(S(15),0),fill=(130,130,130),anchor='mm')
        if z<.25: im=Image.blend(Image.new('RGB',im.size),im,z/.25)
        if z>3.9: im=Image.blend(im,Image.new('RGB',im.size),min(1,(z-3.9)/.3))
    im.save(K/f'{i:04d}.jpg',quality=94)
go=R/'gotovo'; go.mkdir(exist_ok=True); names=dict(babushka='01_Babushka',klub='02_Klub_zabytyh_gitar',avtoshkola='03_Avtoshkola',kot='04_Kot',dush='05_Dush',bethoven='06_Bethoven',lift='07_Lift',tasamaya='08_Ta_samaya',koncert='06_Koncert',tabor='09_Tabor')
dst=go/f'GuitarCar_{names[F]}.mp4'; subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',str(K/'%04d.jpg'),'-i',str(out/f'{F}.wav'),'-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(dst)],check=True)
print(dst.name,round(dst.stat().st_size/1e6,1),'МБ',round(TOT,2),'с')

bg=go/'bez_golosa'; bg.mkdir(exist_ok=True); subprocess.run(['ffmpeg','-v','error','-y','-i',str(dst),'-i',str(out/f'{F}_bez_golosa.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(bg/dst.name)],check=True)
