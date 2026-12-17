from pathlib import Path
import csv,wave,math
import numpy as np
p=Path(__file__).parent
sr=48000
audio=np.zeros(sr*13)
seq=list(csv.DictReader(open(p/'notes.csv')))
rng=np.random.default_rng(22)
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Note,Arial,34,&H00FFF1A0,&H000000FF,&H00302010,&H80302010,-1,0,0,0,100,100,0,0,1,1.5,0,5,0,0,0,1
Style: Cap,Arial,21,&H00EFEBE8,&H000000FF,&H00171008,&H80202020,0,0,0,0,100,100,0,0,1,1,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def tm(t):return '0:00:%05.2f'%t
def add(a,b,x,y,txt,sty='Cap'):
 global ass
 ass+=f'Dialogue: 0,{tm(a)},{tm(b)},{sty},,0,0,0,,{{\\pos({x},{y})}}{txt}\n'
add(0,13,153,36,'GUITAR CAR    /    SHIFT')
add(0,13,1144,36,'96 BPM   •   Am')
for j,r in enumerate(seq):
 a=float(r['sec']);d=float(r['duration']);n=int(r['string']);l=int(r['fret'])
 midi=[0,64,59,55,50,45,40][n]+l
 assert not l or l==int(r['position'])+int(r['left'])-1
 assert (int(r['frame'])-1)/16==a
 pitch=440*2**((midi-69)/12)
 t=np.arange(round(sr*min(13-a,1.9 if n>3 else d+.18)))/sr
 hit=np.zeros_like(t)
 for h in range(1,26):
  env=np.exp(-t*(2+.37*h))
  hit+=np.sin(2*np.pi*h*pitch*t*(1+.000013*h*h)+.21*h)*np.sin(.225*np.pi*h)*env/h**1.28
 hit+=rng.normal(size=t.shape)*.047*np.exp(-t*130)
 hit*=(1-np.exp(-t*1500))*np.exp(-np.maximum(0,t-(1.7 if n>3 else d))*36)*(1.32 if n>3 else .92)
 start=int(sr*a);audio[start:start+len(t)]+=hit
 label={'A':'ЛЯ','B':'СИ','C':'ДО','D':'РЕ','E':'МИ','F':'ФА','G':'СОЛЬ'}[r['note'][0]]
 finger='открытая струна' if not l else str(l)+'-й лад   /   '+['','указательный','средний','безымянный','мизинец'][int(r['left'])]
 add(a,a+d,175,660,label,'Note')
 add(a,a+d,474,660,'Правая   ·   '+['','безымянный','средний','указательный','большой','большой','большой'][n]+f'   /   {n}-я струна')
 add(a,a+d,942,660,'Левая   ·   '+finger)
 add(a,a+.125,175,697,'●','Cap')
for a,b,pos in [(0,44,'I'),(44,52,'I   →   V'),(52,84,'V'),(84,92,'V   →   VIII'),(92,124,'VIII'),(124,132,'VIII   →   V'),(132,164,'V'),(164,172,'V   →   I'),(172,208,'I')]:
 add(a/16,b/16,153,82,'ПОЗИЦИЯ    '+pos)
for j in range(36):
 t=np.arange(int(.24*sr))/sr
 start=int((.5+j*.3125)*sr)
 noise=rng.normal(size=t.shape)
 beat=.012*np.diff(noise,prepend=0)*np.exp(-t*53)
 if j%4==0:beat+=.34*np.sin(2*np.pi*(52*t+.82*(1-np.exp(-t*38))))*np.exp(-t*16)
 if j%4==2:beat+=.053*noise*np.exp(-t*22)
 audio[start:start+len(t)]+=beat
audio=np.tanh(audio*1.24)
for ms,v in [(19,.13),(41,.085),(73,.045),(119,.035)]:
 k=sr*ms//1000;audio[k:]+=audio[:-k]*v
audio[-12000:]*=np.linspace(1,0,12000)
with wave.open(str(p/'Shift.wav'),'wb') as f:
 f.setparams((1,2,sr,0,'NONE','NONE'));f.writeframes((audio/max(abs(audio))*28500).astype('<i2').tobytes())
(p/'guide.ass').write_text(ass,encoding='utf-8-sig')


