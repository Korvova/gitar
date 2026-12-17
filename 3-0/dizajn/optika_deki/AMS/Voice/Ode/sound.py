from pathlib import Path
import csv,wave,math
import numpy as np
p=Path(__file__).parent
sr=48000
audio=np.zeros(sr*9)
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
add(0,9,153,36,'Бетховен   /   Ода к радости')
add(0,9,1144,36,'GUITAR CAR    •    120 BPM')
for j,r in enumerate(seq):
 a=float(r['sec']);d=float(r['duration']);n=int(r['string']);l=int(r['fret'])
 midi=[0,64,59][n]+l
 assert {'C4':60,'D4':62,'E4':64,'F4':65,'G4':67}[r['note']]==midi
 assert (int(r['frame'])-1)/16==a
 pitch=440*2**((midi-69)/12)
 t=np.arange(int(sr*(d+.16)))/sr
 hit=np.zeros_like(t)
 for h in range(1,26):
  env=np.exp(-t*(2+.37*h))
  hit+=np.sin(2*np.pi*h*pitch*t*(1+.000013*h*h)+.21*h)*np.sin(.225*np.pi*h)*env/h**1.28
 hit+=rng.normal(size=t.shape)*.047*np.exp(-t*130)
 hit*=(1-np.exp(-t*1500))*np.exp(-np.maximum(0,t-d+.025)*36)*(.88+.11*(j%4==0))
 start=int(sr*a);audio[start:start+len(t)]+=hit
 label={'C':'ДО','D':'РЕ','E':'МИ','F':'ФА','G':'СОЛЬ'}[r['note'][0]]
 finger={0:'открытая струна',1:'1-й лад   /   указательный',3:'3-й лад   /   безымянный'}[l]
 add(a,a+d,175,660,label,'Note')
 add(a,a+d,474,660,'Правая   ·   '+('безымянный' if n==1 else 'средний')+f'   /   {n}-я струна')
 add(a,a+d,942,660,'Левая   ·   '+finger)
 add(a,a+.125,175,697,'●','Cap')
for ms,v in [(19,.13),(41,.085),(73,.045),(119,.035)]:
 k=sr*ms//1000;audio[k:]+=audio[:-k]*v
with wave.open(str(p/'Ode.wav'),'wb') as f:
 f.setparams((1,2,sr,0,'NONE','NONE'));f.writeframes((audio/max(abs(audio))*28500).astype('<i2').tobytes())
(p/'guide.ass').write_text(ass,encoding='utf-8-sig')
