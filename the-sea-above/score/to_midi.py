"""Make an editable Standard MIDI File from the same score; no third-party packages.
MIDI is the note grid, not an emulation of our resynthesized timbres, reverb or ocean."""
from pathlib import Path
from struct import pack
from collections import defaultdict
import math
R=Path(__file__).resolve().parents[1]
PPQ=960
END=240*PPQ
def vlq(x):
    assert x>=0; parts=[x&127]; x>>=7
    while x:parts.insert(0,128|(x&127));x>>=7
    return bytes(parts)
def meta(t,x):return bytes([255,t])+vlq(len(x))+x
def track(n,ev):
    src=meta(3,n.encode())
    b=bytearray(vlq(0)+src);p=0
    for t,pr,e in sorted(ev):
        b+=vlq(t-p)+e;p=t
    b+=vlq(END-p)+meta(47,b'')
    return b'MTrk'+pack('>I',len(b))+b
markers=[(0,'Iris / A D F E'),(4,'The Sea Above'),(8,'The ferry'),(16,'Descent'),(24,'Approach'),
         (32,'First breach'),(48,'Orrery'),(56,'Suspension'),(64,'The other sea'),
         (72,'Eclipse'),(80,'Two horizons'),(88,'The crossing'),(96,'Lift to E minor'),(104,'Return'),(112,'Lantern'),(116,'Afterglow')]
m=[(0,0,meta(81,bytes.fromhex('07 a1 20'))),(0,1,meta(88,bytes([4,2,24,8]))),
   (0,2,meta(89,bytes([255,1]))),(96*2*PPQ,2,meta(89,bytes([1,1])))]
for t,s in markers:m.append((int(t*2*PPQ),3,meta(6,s.encode())))
T=[track('THE SEA ABOVE / grid',m)]
# 0-origin GM patch and channel. Extra backing voices use separate channels so
# that their note-offs never cut the lead on the exact same pitch.
parts={'vox':(0,53),'left':(1,52),'right':(2,52),'down':(3,53),
       'glass':(4,8),'felt':(5,0),'harp':(6,46),'bow':(7,42),'bass':(8,38),
       'kit':(9,0),'reed':(10,68),'strike':(11,11),'strings':(12,48),'blade':(13,81),
       'pad':(14,89),'response':(15,14)}
drums={'kick':36,'snare':38,'hat':42,'clap':39,'tom':45,'tick':76}
o=defaultdict(list);count=0
for line in (R/'build/score.txt').read_text().splitlines():
    raw,*data=line.split();start,p,dur,vel,pan,room,echo,art=map(float,data)
    k=raw
    if k=='vox':k={.035:'vox',-.51:'left',.48:'right',-.05:'down'}[pan]
    if k=='glass' and abs(pan-.44)<.00001:k='response'
    if k in drums:p=drums[k] if k!='tom' else min(50,max(41,round(p)));k='kit'
    if k not in parts:continue
    tick=max(0,min(END-1,round(start*PPQ*2)))
    stop=min(END,max(tick+1,round((start+dur)*PPQ*2)))
    velocity=max(10,min(125,int(175*math.sqrt(vel))))
    o[k].append((tick,stop,round(p),velocity))
for nm,(ch,pc) in parts.items():
    if not o[nm]:continue
    ev=[]
    if nm!='kit':ev.append((0,-2,bytes([192+ch,pc])))
    evt=sorted(o[nm]);pending={}
    for at,stop,p,v in reversed(evt):
        if p in pending:
            if pending[p]==at:continue
            stop=min(stop,pending[p])
        pending[p]=at
        ev.append((at,2,bytes((144+ch,p,v))))
        ev.append((stop,1,bytes((128+ch,p,0))))
        count+=1
    T.append(track(nm,ev))
file=R/'score'/'倒悬海_分轨草谱.mid'
file.write_bytes(b'MThd'+pack('>IHHH',6,1,len(T),PPQ)+b''.join(T))
print(file.name,len(T),'tracks (incl. conductor),',count,'notes,',file.stat().st_size,'bytes')
