#!/usr/bin/env python3
"""《倒悬海》 / The Sea Above. 120 bpm; 60 bars. Score shared by audio and image engines.
All time in beats except transients and rendered event sheet. No samples."""
import random, json, math, pathlib
pr=random.Random(94121)
E=[]
def n(k,b,p,d,v,pan=0,room=.3,echo=0,art=0):
    assert 0<=b<240.05 and d>0 and 0<=p<125 and -1<=pan<=1,(k,b,p,d)
    E.append((k,round(.5*b,6),p,round(.5*d,6),round(v,6),round(pan,5),round(room,5),round(echo,5),art))
def air(v):return pr.uniform(-v,v)
# bass | complete chord, ascending, around middle C
H={
    'd':(38,[50,57,60,64,65,69]), 'b':(34,[48,53,57,62,65,69]),
    'g':(31,[50,53,57,58,65,69]), 'c':(36,[48,55,60,62,64,67]),
    'f':(41,[48,53,57,60,64,69]), 'fa':(33,[48,53,57,60,65,69]),
    'b6':(34,[50,53,55,60,62,65]), 'dg':(31,[50,55,57,60,65,69]),
    'a':(33,[49,52,55,58,64,67]), 'as':(33,[50,52,55,57,64,69]),
    'df':(41,[50,53,57,60,62,69]), 'ca':(33,[48,52,55,60,64,67]),
    'bb':(34,[50,53,57,60,62,69]), 'eb':(39,[51,55,58,62,65,70]),
    'b7':(35,[51,54,57,59,63,66]),'d9':(38,[50,57,62,64,65,69]),
}
seq=('d b g as   d fa b c g b6 d as   bb c ca as '
     'b c d fa b c g as   b c d d9   eb b df c g d b as '
     'b c ca a   b c d fa b c g b7   b c d fa b c g as   d b d d9').split()
assert len(seq)==60,len(seq)
def ch(i):
    k=seq[min(i,59)]
    r,cs=H[k]
    tr=2 if i>=48 else 0
    return r+tr,[x+tr for x in cs],tr
# Common seed for all refrains: upward fourth leading into a falling third.
# Musical symbols "3.5:74:.45" are beat:pitch[MIDI]:length.
intro=['0:69:1 1.5:74:.75 2.5:77:.25 3:76:.9','0:74:1.8 2.25:69:.6 3:65:.9',
       '0:67:.8 1:69:.7 2:72:1.1 3.5:69:.48','0:64:1.4 2:62:1.2']
verse=['.5:57:.64 1.5:62:1.35 3:65:.84','0:64:.95 1:60:1.55 3:57:.8',
       '0:62:1.43 1.5:65:1 2.5:69:.86 3.5:67:.46','0:64:1.9 2:62:1.1',
       '.5:58:.66 1.5:62:1 2.5:65:1.27','0:67:.81 1:65:.44 1.5:62:1.67 3.5:60:.38',
       '0:62:.97 1:64:.48 1.5:65:1.12 3:69:.9','0:64:2.56 3.5:62:.43']
rise=['0:65:1.35 1.5:69:.88 2.5:72:.89 3.5:74:.36','0:76:1.12 1.5:74:1.27 3:72:.91',
      '0:69:1.36 1.5:67:.54 2.25:64:.63 3:67:.83','0:69:1.87 2:72:.45']
hook=['0:69:1.22 1.5:74:.87 2.5:77:.36 3:76:.92','0:74:1.28 1.5:72:.77 2.5:67:.44 3:69:.94',
      '0:65:.45 .5:67:.44 1:69:.38 1.5:74:1.11 3:72:.57 3.75:69:.24','0:69:1.36 1.5:67:.7 2.5:65:.42 3:64:.7 3.75:65:.24',
      '0:65:.67 1:69:.43 1.5:74:.86 2.5:77:1.33','0:79:.73 1:77:.37 1.5:76:1.19 3:72:.76',
      '0:74:.85 1:72:.42 1.5:70:.8 2.5:69:.38 3:67:.86','0:69:1.34 1.5:64:.8 2.5:62:1.05']
after=['0:69:.4 .5:74:.55 1.5:69:.56 2.5:77:.37 3:74:.78',
       '.5:67:.44 1:72:1 2.5:76:.4 3:72:.92',
       '0:65:.42 .5:69:.6 1.5:74:1.2 3:76:.84','0:77:1.3 1.5:76:.64 2.5:74:.6']
bridge=['0:67:2.4 3:65:.76','0:62:1.22 1.333:60:.55 2:58:1.6','0:57:1.2 1.333:60:.46 2:62:.98 3.333:65:.63','0:64:2.05 2.667:62:.6 3.333:60:.57',
        '0:58:1.8 2:57:.57 2.667:55:.82','0:53:1.2 1.333:57:.5 2:62:1.18 3.333:64:.6',
        '0:65:1.25 1.333:69:.5 2:70:.97 3.333:69:.51','0:64:1.74 2:62:1.04']
end=['0:74:1.36 1.5:69:.7 2.5:65:.39 3:64:.93','0:62:2.42 3:57:.5','0:62:1.92','']
def parse(row):
    for a in row.split():
        s,k,d=a.split(':');yield float(s),int(k),float(d)
def voice(b,p,d,v,idx,k,choir=0):
    # Distant second singer and overtones leave a little space around the lead.
    art=(idx*3+k*7+idx//3)%8
    n('vox',b,p,d,v*1.12,.035,.71,.22,art)
    if choir:
        n('vox',b+.017,p-.086,d*.97,v*.37*choir,-.51,.83,.18,(art+2)%8)
        n('vox',b+.028,p+.051,d*.98,v*.34*choir,.48,.84,.07,(art+3)%8)
        if d>=.7:n('vox',b+.026,p-12,d*.994,v*.5*choir,-.05,.63,.09,(art+4)%8)
drops=(16,40,48)
for i in range(60):
    q=i*4
    root,c,tr=ch(i)
    delta=i%4
    loud=16<=i<28 or 40<=i<56
    build=12<=i<16 or 36<=i<40
    odd=28<=i<36
    endbar=i in [15,27,39,47,55]
    amp=(.72 if i<4 else .86 if i<12 else .94) if not odd else .78
    if i>=56:amp=[.70,.48,.36,0][i-56]
    if i<4:phrase=intro[i]
    elif i<12:phrase=verse[i-4]
    elif i<16:phrase=rise[i-12]
    elif i<24:phrase=hook[i-16]
    elif i<28:phrase=after[i-24]
    elif i<36:phrase=bridge[i-28]
    elif i<40:phrase=rise[i-36]
    elif i<48:phrase=hook[i-40]
    elif i<56:phrase=hook[i-48]
    else:phrase=end[i-56]
    if i==39:phrase='0:69:1.45'
    if i==47:phrase='0:69:1.26 1.5:66:.8 2.5:63:.32 3:66:.34 3.5:71:.44'
    if i==51:phrase='0:69:1.2 1.5:67:.45 2:65:.43 2.5:64:.44 3:67:.48 3.5:69:.47'
    if i==53:phrase='0:79:1.33 1.5:81:.91 2.5:79:.36 3:76:.68'
    if i==55:phrase='0:69:1.28 1.5:72:.9 2.5:74:1.37'
    if i==56:phrase='0:74:1.38 1.5:69:.81 2.5:65:.4 3:64:.92'
    for j,(s,p,d) in enumerate(parse(phrase)):
        b=q+s;p+=tr
        if i<4 or i>=56:
            n('glass',b,p,d+.03,.279 if i<4 else .212,air(.2),.79,.32)
            n('felt',b+.008,p-12,d*1.4,.187,-.17,.4,.08)
            if i in [1,2,57] and d>1:voice(b+.08,p-12,d,.083,j,i)
        elif 4<=i<12:
            voice(b,p,d,.183*(.93+air(.06)),j,i,.40 if i>=8 else 0)
            n('reed',b+.009,p,d,.054,.15,.55,.18)
            if (i%2==0 and j==1) or (d>1.3):n('glass',b+.016,p+12,d,.102,.36,.78,.4)
        elif build:
            voice(b,p,d,.197,j,i,.66)
            n('reed',b+.009,p,d,.116,.08,.56,.13)
            n('strike',b,p,d,.118,.20,.55,.07,j)
        elif loud:
            if 24<=i<28:
                n('glass',b,p,d,.237,air(.55),.55,.16)
                n('reed',b+.009,p-12,d,.126,-.28,.48,.11)
                if j%2==1 or d>.8:voice(b+.022,p,d,.162,j,i,.52)
                n('strike',b,p,d,.135,.09,.42,.13,j)
            else:
                voice(b,p,d,.197*(1.0 if d>.52 else .83),j,i,.8 if i<40 else 1)
                n('reed',b+.012,p,d,.116,.14,.52,.11)
                n('blade',b+.004,p,d,.139 if i<40 else .166,-.11,.4,.12,j)
                n('strike',b,p,d,.094,.09,.42,.12,j)
                if d>1 or (i>=48 and s==0):n('glass',b+.005,p+12,d,.094,air(.5),.67,.28)
        elif odd:
            n('felt',b,p,d+.48,.222,.12,.59,.08,j)
            n('reed',b+.039,p-12,d,.125,-.18,.68,.16,j)
            if i>=32:voice(b,p+12,d,.152,j,i,.4)
            if i<32 and d>1:n('glass',b+.056,p+12,d,.101,-.4,.88,.38)
    if not amp:continue
    # airy bed, wide ensemble, breathing soft pad
    for j in [0,1,2,4]:
        s=air(.04)+.05
        v=[.098,.083,.067,0,.052][j]*amp
        n('pad',q+s,c[j],(2.24 if i==39 else 3.71 if endbar else 4.17),v,[-.23,.45,-.38,0,.2][j],.66,.02,(i+j)%4)
    if i in [0,1,2,4,8,28,30,32,36,56,57,58] or loud:
        n('felt',q,root+12,3.51,.18 if not loud else .115,-.1,.54)
        for j in [1,2,4]:n('felt',q+.015*j,c[j],2.55,.089*amp,air(.52),.62,.05,j)
    if i<4 or odd or i>=56:
        n('bow',q+.008,root,3.82,.16*amp,.0,.38)
    elif not loud:
        n('bow',q,root,2 if i==39 else 3.75,.182,0,.36)
        n('bass',q,root-12 if root>=36 else root,1.81 if i==39 else 3.24,.215,0,.051,.00)
    if odd:
        pattern=[0,1,3,2,4,1,0,3,4,5,3,1] if i%2==0 else [1,3,4,5,3,4,2,3,4,5,4,3]
        for j,k in enumerate(pattern):
            s=j/3
            n('harp',q+s+air(.014)+.016,c[k]+12*(j in [3,7,10]),.88, (.106 if j%3==0 else .054)*(.94+air(.1)),.60*math.sin(j*.74),.68,.18)
        if delta%2:
            for s,p in [(2.667,c[3]+12),(3.333,c[2]+12)]:n('glass',q+s,p,.62,.078,.42,.75,.31)
    if 4<=i<28 or 36<=i<56:
        roll=(build and i%4>0) or loud
        cnt=16 if roll else 8
        pp=[0,2,4,3,1,5,2,3,4,2,5,3,1,4,3,2] if i%2==0 else [1,2,4,2,0,4,3,5,2,4,3,2,4,5,2,3]
        for j in range(cnt):
            s=4*j/cnt
            if (i==15 and s>=2.5) or (i==39 and s>=1.5) or (i in [27,55] and s>=2.95):continue
            if cnt==16 and j%4==0 and (loud and j!=12):continue
            if cnt==8 and j in [0,4]:continue
            amp2=(.075 if roll else .079)*(1 if j%3==0 else .65)
            k=pp[j]
            n('harp',q+s+(0 if j%2==0 else .014),c[k]+12*(j%4==3 and k<4),.56,amp2*(1+air(.12)),math.sin(j*1.04+i)*.55,.44,.16,j)
    if loud:
        sub=root-12 if root>=36 else root
        basspattern=[(0,1.25,0), (1.5,.55,0),(2.25,.68,0),(3,.36,12),(3.5,.39,7)] if i%2==0 else [(0,.83,0), (1,.36,12),(1.5,.8,0),(2.5,.38,0),(3,.77,0)]
        if 24<=i<28:basspattern=[(0,1.1,0),(1.5,.62,0),(2.25,.44,12),(3,.72,0)]
        for s,d,k in basspattern:
            if i in [27,55] and s>=2.8:continue
            n('bass',q+s,sub+k,d,.414 if k==0 else .24,0,.013,0,1)
        for s,d in [(0,.98),(1.5,.72),(2.5,.38),(3,.60)]:
            if i in [27,55] and s>=2.8:continue
            for j in [0,1,2,4]:
                n('strings',q+s+.009*j,c[j],d,.076 if i<40 else .085,[-.33,.56,-.43,.14,.23][j],.35,.07,j)
    if 4<=i<12 or build:
        for s in ([.08,1.5,2.92] if not build else [0,1.5,2.25,3,3.5]):
            if i in [15,39] and s>1.5:continue
            n('tom',q+s,35+((3 if s>0 else 0)+i%2*2),1,.113 if not build else .165,air(.21),.39,.06)
    # Split drum writing: different backbeats and hand-placed ghost transients.
    if loud:
        kicks=[0,1.5,2.5,3.25] if i%2==0 else [0,.75,1.5,2.75,3.5]
        if i in [16,20,40,44,48,52]:kicks=[0,1.5,2.5,3]
        if i>=48 and not endbar:kicks=[0,1,1.75,2,3] if i%2 else [0,1,2,2.75,3]
        if i in (27,55):kicks=[0,1.5]
        for s in kicks:n('kick',q+s,37,1,.66 if s==0 else .58 if s%1==0 else .49,0,.07)
        snare=[2] if i<48 else [1,3]
        for s in snare:
            if i==55 and s>2:break
            n('snare',q+s+.014,52,1,.32,.025,.44,.045)
            n('clap',q+s+.039,52,1,.168,-.15,.53,.035)
            n('tom',q+s,40,1,.194,-.04,.28)
        for j in range(16):
            if endbar and j>=12:continue
            if j%2 and (j not in [5,11,15] and i<48):continue
            if j%4==0 and j>0:continue
            s=j*.25+(.018 if j%2 else 0)
            n('hat',q+s,82,.48 if j%4==2 else .16,(.077 if j%4==2 else .041)*(1+air(.17)),air(.56),.16,.03,j)
        if delta in [1,3]:
            for j,s in enumerate([3.12,3.39,3.63,3.76,3.88]):
                if i in [27,55]:break
                n('tom',q+s,54-j*3,1,.079+j*.025,.52-.24*j,.33)
    if build:
        for j in range((delta+1)*4):
            s=4*j/((delta+1)*4)
            if (i==39 and s>=1.5) or (i==15 and s>=2.5):continue
            n('snare',q+s+.006,49+delta*2,.55,(.062+.025*delta)*(1 if j%2==0 else .65),air(.40),.45,.06)
        if delta!=3:
            for s in [0,1.5,3]:n('kick',q+s,37,1,.344,.0,.071)
    if i in [0,4,8,12,16,20,24,28,32,36,40,44,48,52,56]:
        n('bloom',q,65,6,(.210 if i in [16,40,48] else .108 if i!=0 else .047),.0,.82)
        n('tom',q,31,2,.33 if i in [16,40,48] else .18,0,.65)
    if i in [4,9,28,34,56]:
        for k in range(5):
            n('tick',q+.55+k*.39,79+k,1,.076-.009*k,-.5+k*.16,.57,.35)
# very low breathing sweeps, reverse chimes, water and a distant whale
for bar,lenb,vol in [(0,7,.087),(6,9,.062),(26,8,.084),(28,13,.135),(33,9,.075),(54,10,.091),(57,7,.09)]:n('sing',bar*4+.54,42 if bar not in [57] else 44,lenb,vol,-.27,.81,.16,bar%3)
for i in [4,8,12,16,20,24,28,32,36,40,44,48,52,56]:
    d=7.99 if i in [16,40,48] else 3.96
    pre=1.4 if i==15 else 2.25 if i==40 else .94 if i==16 else .10
    n('wave',i*4-d-pre,57,d,.158 if i in [16,40,48] else .073,0,.48)
    n('invert',i*4-d*.46-.04,69+(2 if i>=48 else 0),d*.46,.16 if i in [16,40,48] else .079,.1,.52)
for t in [0,27.85,56,94,108,114]:n('surf',t*2,60,12,.061 if t==0 else .049,.0,.30)
for beat in [63.25,159.25]:
    for j in range(3):n('tick',beat+.23*j,75+3*j,1,.18-.052*j,-.25+.28*j,.64,.096)
# wide countermelody / birds, fourth triplet call
for i,p in [(17,60),(19,60),(21,64),(25,76),(41,67),(42,65),(43,64),(45,67),(46,65),(47,63),(49,69),(51,67),(53,69),(54,69)]:
    for s,x in [(1.875,0),(2.5,2),(3.25,5)]:
        if p==64:x=[0,1,5][[1.875,2.5,3.25].index(s)]
        if i==46 and x==2:x=2
        if i==54:x=[0,2,5][[1.875,2.5,3.25].index(s)]
        if i==47:x=[0,3,8][[1.875,2.5,3.25].index(s)]
        n('glass',i*4+s,p+12+x,.58,.076 if i<40 else .083,.44,.72,.32)
E.sort(key=lambda x:x[1])
out=pathlib.Path('build');out.mkdir(exist_ok=True)
with (out/'score.txt').open('w',encoding='utf8') as f:
    for e in E:print(*e,file=f)
print('events',len(E),'last onset',E[-1][1])

