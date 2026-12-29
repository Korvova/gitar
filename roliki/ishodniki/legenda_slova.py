"""концовка «Легенды»: порядок фраз и их время (по длине записанного голоса); запуск сам по себе собирает кадры нарезки и золотых слов"""
import json; from pathlib import Path; R=Path(__file__).resolve().parent.parent
T0=27.6; S=[(39,'ЗАВОРАЖИВАЕТ'),(53,'ОКУНИСЬ'),(40,'ВЕДЁТ ЗА РУКУ'),(47,'НИКОГДА НЕ ПОЗДНО'),(48,'СЫГРАЕТ КАЖДЫЙ'),(41,'СВОДИТ С УМА|СОСЕДЕЙ'),(44,'ВЕРНЁТ ОТНОШЕНИЯ|С ТВОЕЙ ГИТАРОЙ'),(45,'ПОЛУЧАЕТСЯ|С ПЕРВОГО РАЗА'),(46,'ВЕРНИСЬ ТУДА|ЗА ТРИ МИНУТЫ'),(50,'ОТ «ХОЧУ» ДО «УМЕЮ»|ПАРА МГНОВЕНИЙ'),(49,'СЫГРАЙ ТО,|ЧТО ЛЮБИШЬ'),(52,'СЫГРАЙ ЕЁ САМ'),(51,'НАУЧИСЬ ИГРАТЬ')]
BIT=.375                                           # всё по сетке ударов: 160 в минуту
def dl(i):
    p=R/f'golos/{i:02d}.wav'
    if not p.exists(): return .055*len(dict(S)[i])+.35
    import soundfile as sf,numpy as np; x,s=sf.read(p); x=x.mean(1) if x.ndim>1 else x; k=np.where(np.abs(x)>.02*np.abs(x).max())[0]; return (k[-1]-k[0])/s
def times():
    t=T0; o=[]
    for i,s in S:
        n=max(3,int(-(-(dl(i)+.22)//BIT))); o.append((t,t+n*BIT,i,s)); t+=n*BIT
    return o,t+2*BIT                               # после последней — пустая темнота
# нарезка из готовых роликов: (фильм, первый кадр), меняется всё чаще
CUT=[('babushka',228,20),('koncert',118,18),('tabor',104,18),('kot',142,18),('shkaf',250,27),('palec',250,15),('zhelanie',200,12),('dush',150,9),('vremya',190,9),('koncert',250,12),('klub',250,5),('babushka',300,5)]
if __name__=='__main__':
    import sys,shutil,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
    K=R/'kadry/legenda'; w,t1=times(); n=round(t1*24); (K/'n.txt').write_text(str(n)); (K/'sub.json').write_text(json.dumps([[],'Гитара, |которая понятна сразу.'],ensure_ascii=False),encoding='utf-8')
    k=round(17.6*24); assert sum(c[2] for c in CUT)==168,sum(c[2] for c in CUT)
    for f,a,q in CUT:
        for i in range(q):
            im=Image.open(R/f'kadry/{f}/{a+i:04d}.jpg').convert('RGB'); u=1+.05*i/q; W,H=im.size; im=im.resize((int(W*u),int(H*u)),Image.LANCZOS); x,y=(im.width-W)//2,(im.height-H)//2; im=im.crop((x,y,x+W,y+H))
            if i<2: im=Image.blend(im,Image.new('RGB',im.size,(255,244,224)),(.55,.2)[i])      # вспышка на склейке
            im.save(K/f'{k:04d}.jpg',quality=94); k+=1
    im.save(K/f'{k:04d}.jpg',quality=94)      # стык с немой сценой
    W,H=1280,720; ft=lambda s: ImageFont.truetype('C:/Windows/Fonts/palab.ttf',s); g=np.linspace(0,1,H)[:,None]
    def slovo(s,u):   # золото: светлый верх, тёмная середина, блик
        L=s.split('|'); sz=(92 if len(L)==1 else 78)
        while max(ft(sz).getlength(q) for q in L)*1.12>W-150: sz-=2
        f=ft(sz); m=Image.new('L',(W,H)); d=ImageDraw.Draw(m); hh=sz*1.2
        for j,q in enumerate(L):
            tr=sz*.06*(1+.35*u); wd=sum(f.getlength(ch)+tr for ch in q)-tr; x=(W-wd)/2; y=H/2+(j-(len(L)-1)/2)*hh
            for ch in q: d.text((x,y),ch,font=f,fill=255,anchor='lm'); x+=f.getlength(ch)+tr
        a=np.asarray(m,float)/255; yy=np.arange(H)[:,None]; ph=((yy-H/2+hh*len(L)/2)%hh)/hh; c=np.stack([np.interp(ph,[0,.35,.52,.56,.8,1],v) for v in([255,250,205,120,226,255],[240,205,140,74,165,215],[190,110,52,22,78,130])],-1)
        sh=np.exp(-((np.arange(W)[None]-(-200+1700*u)-(yy-H/2)*.5)/70)**2)[...,None]*110; o=np.clip(c+sh,0,255)*a[...,None]; gl=np.asarray(m.filter(ImageFilter.GaussianBlur(26)),float)/255; return o+gl[...,None]*np.array([150,84,24])*.8
    for a,b,_,s in w:
        i0,i1=round(a*24),round(b*24)
        for i in range(i0,i1):
            z=(i-i0)/24; u=(i-i0)/(i1-i0); o=slovo(s,u); br=min(1,.35+z*9)*min(1,(i1-i)/24/.16+.15); fl=np.exp(-z*16)*.9; Image.fromarray(np.clip(o*br*(1+fl)+fl*np.array([26,17,8]),0,255).astype('uint8')).save(K/f'{i:04d}.jpg',quality=95)
    for i in range(round(w[-1][1]*24),n): Image.new('RGB',(W,H)).save(K/f'{i:04d}.jpg')
    [p.unlink() for p in K.glob('[0-9]*.jpg') if int(p.stem)>=n]; print('кадров',n,'конец',round(t1,2))
