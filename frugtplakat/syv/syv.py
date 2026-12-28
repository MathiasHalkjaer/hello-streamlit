"""Seven directions. In every one a season = three neighbours seen together (shared / only / shared)."""
import sys,os
D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(os.path.dirname(D),'hjul')]
from hjul import *
import hjul as HJ
from shapely.geometry import LineString
from shapely.ops import substring
from fontTools.ttLib import TTFont
os.chdir(D)
HJ.FONT['F6']=('familjen-grotesk',600)
RED,PUR,W_='#e8432e','#43123a','#ffffff'
SEQ=['EW','W','WF','F','FS','S','SE','E']
TRI=dict(W=('EW','W','WF'),F=('WF','F','FS'),S=('FS','S','SE'),E=('SE','E','EW'))
low=lambda q:LONG[q].lower()
full=dict(ART)
_s=N.shade;N.shade=lambda b,dx,dy:Polygon();HJ.ART.clear()
FLAT={n:norm([(g,c) for g,c in f() if not g.is_empty]) for n,f in RAW.items()}
HJ.ART.update(full);N.shade=_s
def flat(on): HJ.ART.update(FLAT if on else full)
# --- one-colour cut: white shape, details knocked out in the ground colour
def mono(L,x,y,fg,bg,sw=1.):
    out=[];s=''
    for g,c in L:
        g=g.buffer(0);par=None
        for h,hc,ht in reversed(out):
            if h.intersection(g).area>.6*g.area: par=(h,hc,ht);break
        tone=1
        if par:
            tone=par[2]^1 if abs(lum(c)-lum(par[1]))>.09 else par[2]
            if tone!=par[2]: g=g.intersection(par[0].buffer(-.55))
        if g.is_empty: continue
        thin=g.buffer(-.75).is_empty
        if thin and tone: g=g.buffer(max(0,.42-g.area/max(g.length,.1)))
        out.append((g,c,tone));s+=f'<path d="{N.path(g.simplify(.02))}" fill="{fg if tone else bg}"'+(f' stroke="{bg}" stroke-width="{sw*.7:.2f}"' if tone and not thin else '')+'/>'
    return f'<g transform="translate({x:.2f} {y:.2f})">{s}</g>'
def outline(L,x,y,ink,sw=1.):
    s=''
    for g,c in L:
        small=g.area<9 or g.buffer(-.85).is_empty;q=sw*(.5 if g.area<34 and not small and g.area/max(g.length**2,.1)<.068 else 1);s+=f'<path d="{N.path(g.simplify(.02))}" fill="{ink if small else W_}"'+('' if small else f' stroke="{ink}" stroke-width="{q}" stroke-linejoin="round"')+'/>'
    return f'<g transform="translate({x:.2f} {y:.2f})">{s}</g>'
def save2(name,body,w=500,h=700):
    css=''.join(f'@font-face{{font-family:{k};src:url(data:font/woff2;base64,{base64.b64encode(open(f"../fonts/{f}-latin-{q}-normal.woff2","rb").read()).decode()})}}' for k,(f,q) in HJ.FONT.items() if f'"{k}"' in body)
    open(f'out/{name}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{css}text{{font-synthesis:none}}body{{margin:0}}svg{{display:block;width:100vw}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>')
def bracket(x,y0,y1,label,col,font='F5',z=9,side=-1):
    m=(y0+y1)/2;return f'<path d="M{x} {y0}V{y1}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'+t(label,x+side*7,m,z,col,font,rot=-90)

# 1 ---- the turning disc: the window is three fields wide
def drejeskiven():
    BG,BLU,INK,WH,TI,RD='#f7c6d0','#2540a8','#16245c','#fffaf0','#e3e8f8','#f0452e'
    P={s:pack(sector(50,199,a-22.5,a+22.5).buffer(-3.2),MEM[s],.68,4.6,7,gap=2.4,pw=.35 if len(MEM[s])>5 else .5,kmax=5) for s,a in SEC.items()}
    def disc(q,det=True):
        s=circ(222,WH,0,0)
        for z in TRI[q]:
            a=SEC[z]
            if len(z)==2: s+=poly(sector(0,216,a-22.5,a+22.5),TI)
            for n,x,y,Q,L,S,ly in P[z]: s+=draw(L,x,y)+(t(n,x,y+ly,4.6,INK,'U4') if det else '')
            if det:
                lb=('kun '+low(z)) if len(z)==1 else ' + '.join(low(c) for c in(z if z!='EW' else 'EW'))
                s+=onarc(lb,204,a,6.4,INK,'U7')
        w=sector(47,216,SEC[q]-67.5,SEC[q]+67.5).buffer(-3.5).buffer(3.5)
        cov=Point(0,0).buffer(222,128).difference(w);hx,hy=pol(178,SEC[q]+180)
        s+=poly(cov,BLU)+circ(17,RD,hx,hy)+(t('Drej',hx,hy+2.4,7,WH,'U7') if det else '')
        L,U=scaled('Æble',.62);s+=circ(42,WH,0,0)+draw(L,0,-3)+(t('Æble',0,35,4.6,INK,'U4') if det else '')
        return s
    o=rect(BG)+t('Hvad er i sæson?',250,55,33,INK,'U7')+at(250,323,disc('S'))
    for q in LONG: o+=at(250,323,onarc(LONG[q],227,SEC[q],12,RD if q=='S' else INK,'U7'))
    for i,q in enumerate('WFE'):
        o+=at(85+i*92,630,f'<g transform="scale(.17)">{disc(q,False)}</g>'+t(LONG[q],0,50,7,INK,'U7'))
    for i,l in enumerate(('Vinduet viser hele','årstiden: det, den deler','med naboerne, og det,','der kun er her nu.')): o+=t(l,342,613+i*11.5,7.2,INK,'U4',anchor='start')
    save2('1-drejeskiven',o)

# 2 ---- the slice: white paper, two colours, seasons as overlapping rind
def skiven2():
    flat(True);b='';R0=201
    for s,a in SEC.items():
        w=sector(0,R0,a-22.5,a+22.5).buffer(-5.5).buffer(3.5).difference(Point(0,0).buffer(44)).buffer(-2.5).buffer(2.5)
        c=PUR if len(s)==2 else RED;b+=poly(w,c)
        for n,x,y,Q,L,S,ly in pack(w.buffer(-3.6),MEM[s],.6,5.3,3,gap=1.4,pw=.3 if len(MEM[s])>5 else .45,kmax=5): b+=mono(L,x,y,W_,c)+t(n,x,y+ly,5.3,W_,'BF')
    for q,a in((k,SEC[k]) for k in 'WFSE'):
        r=(207,220) if q in 'FE' else (224,237)
        b+=poly(sector(r[0]+2.5,r[1]-2.5,a-65,a+65).buffer(2.5),RED)
        b+=onarc(LONG[q],(r[0]+3.2),a,9,W_,'BF')
    L,U=scaled('Æble',.62);b+=mono(L,0,-3,RED,W_)+t('Æble',0,36,5.3,RED,'BF')
    save2('2-skiven',rect(W_)+at(250,262,b)+t('Årets frugt',250,590,58,PUR,'BF')+t('og bær',250,646,58,PUR,'BF'));flat(False)

# 3 ---- the tower
def solid(U,d=1.6): 
    g=U.buffer(-d).buffer(d);return (g if not g.is_empty else U).simplify(.4)
def taarnet():
    INK='#1f2a44';col=dict(W='#4f86b8',F='#6fa65a',S='#efb02e',E='#d8582f')
    rows=[('EW',['Pære']),('W',['Mandarin','Kiwi']),('W',['Ananas']),('WF',['Citron','Lime']),('WF',['Appelsin','Grapefrugt']),('F',['Mango','Passionsfrugt']),('FS',['Rabarber']),
      ('S',['Jordbær','Hindbær','Stikkelsbær']),('S',['Kirsebær','Ribs','Solbær']),('S',['Fersken','Abrikos']),('SE',['Brombær','Blåbær']),('SE',['Vindrue']),('SE',['Hyben','Tyttebær','Blomme']),('SE',['Vandmelon']),('E',['Hyldebær','Tranebær']),('EW',['Pære'])]
    def rabh(): return N.T([(g.intersection(box(-60,-60,60,150)),c) for g,c in N.rabarber()],a=-90)
    L=rabh();keep=HJ.ART['Rabarber'];HJ.ART['Rabarber']=norm(L)
    def build(K):
        placed=[];out=[];R=random.Random(3);floor=0
        for z,ns in reversed(rows):
            it=[]
            for n in ns:
                k=K*size(n)**-.5
                L,U=scaled(n,k);it.append((n,L,U,solid(U)))
            w=sum(i[3].bounds[2]-i[3].bounds[0] for i in it)+1.*(len(it)-1);x=-w/2+R.uniform(-7,7);top=0
            tmp=[]
            for n,L,U,s in it:
                b=s.bounds;cx=x-b[0];x+=b[2]-b[0]+1.
                near=[p for p in placed[-9:]]
                y=(min([p.bounds[1] for p in near],default=0))-b[3]-3
                while y+b[3]<0 and all(AF.translate(s,cx,y+.5).distance(p)>.25 for p in near): y+=.5
                tmp.append(AF.translate(s,cx,y));out.append((n,L,cx,y,z,U))
            placed+=tmp
        return out,-min(y+U.bounds[1] for n,L,x,y,z,U in out)
    lo,hi=1,12
    for _ in range(9):
        m=(lo+hi)/2;o,h=build(m)
        if h<578: lo=m
        else: hi=m
    o,h=build(lo);cx,fl=262,664;b='';ext={};lab={}
    for n,L,x,y,z,U in o:
        b+=draw(L,cx+x,fl+y);yy=(fl+y+U.bounds[1],fl+y+U.bounds[3]);key=z
        if z=='EW': key='EWb' if yy[1]>fl-5 else 'EWt'
        e=ext.setdefault(key,[999,0]);e[0]=min(e[0],yy[0]);e[1]=max(e[1],yy[1])
    L,U=scaled('Æble',.62);ty=ext['EWt'][0];b+=draw(L,cx,ty-U.bounds[3]+1.5)
    i=0
    for z,ns in reversed(rows):
        g=o[i:i+len(ns)];i+=len(ns);y=sum(fl+q[3]+(q[5].bounds[1]+q[5].bounds[3])/2 for q in g)/len(g);lab[id(ns)]=y
        ll=[ns[:2],ns[2:]] if len(ns)>2 else [ns]
        for j,l in enumerate(ll): b+=t(', '.join(l).lower() if 1 else '',372,y+2+(j-(len(ll)-1)/2)*8.5,7,INK,'F5',anchor='start')
    b+=t('æble, hele året',372,ty-20,7,INK,'F5',anchor='start')
    sp=dict(W=('EWt','WF',118),F=('WF','FS',96),S=('FS','SE',118),E=('SE','EWb',96))
    for q,(p,r,x) in sp.items(): b+=bracket(x,ext[p][0]+3,ext[r][1]-3,LONG[q],col[q],'F6',13)
    HJ.ART['Rabarber']=keep
    b+=t('Årets frugt og bær',34,668,18,INK,'F5',rot=-90,anchor='start',ls=-.3)
    save2('3-taarnet',rect('#faf9f5')+f'<path d="M150 {fl+.6}H360" stroke="{INK}" stroke-width="1.2"/>'+b)

# 4 ---- the shelf: every row is a whole season
def pile(names,w,h,seed,kmax=9.):
    best=None;lo,hi=.6,kmax
    def go(K,sd):
        R=random.Random(sd);pl=[];out=[]
        for n in sorted(names,key=lambda n:-size(n)):
            L,U=scaled(n,K*size(n)**-.5,0);s=solid(U,1.2);b=s.bounds;best=None
            if b[2]-b[0]>w: return None
            for x in [-w/2-b[0]+(w-(b[2]-b[0]))*(i+R.random()*.9)/13 for i in range(13)]:
                y=-h-b[1]
                st=6.
                while st>.2:
                    while y+st+b[3]<=0 and all(AF.translate(s,x,y+st).distance(p)>.3 for p in pl): y+=st
                    st/=2
                if best is None or y+b[1]*.5>best[0]: best=(y+b[1]*.5,x,y)
            _,x,y=best;q=AF.translate(s,x,y)
            if y+U.bounds[1]<-h or any(q.distance(p)<.05 for p in pl): return None
            pl.append(q);out.append((n,L,x,y))
        c=(min(p.bounds[0] for p in pl)+max(p.bounds[2] for p in pl))/2
        return [(n,L,x-c,y) for n,L,x,y in out]
    for _ in range(8):
        m=(lo+hi)/2;r=next((g for g in(go(m,seed+i) for i in range(3)) if g),None)
        if r: best,lo=r,m
        else: hi=m
    return best
def reolen():
    BG,OAK,INK='#ece7dc','#c8965a','#26302b'
    C=dict(EW='#8f7f9e',W='#a9c3d6',WF='#8fb5a3',F='#c3d08c',FS='#e2cb5f',S='#f5d678',SE='#eb9a58',E='#d9785a')
    X=[(50,175),(180,345),(350,475)];H=112;b=''
    piles={z:pile(m,(165 if len(z)==1 else 125)-8,H-9,5) for z,m in MEM.items()}
    o=rect(BG);y0=92
    fr=''
    for i,q in enumerate('WFSE'):
        y=y0+i*143
        for (xa,xb),z in zip(X,TRI[q]):
            o+=f'<rect x="{xa}" y="{y}" width="{xb-xa}" height="{H}" fill="{C[z]}"/>'
            for n,L,x,yy in piles[z]: o+=draw(L,(xa+xb)/2+x,y+H+yy)
            ns=[n.lower() for n in MEM[z]];lines=[];cur=''
            for n in ns:
                if cur and (len(cur)+len(n)+2)*2.75>xb-xa: lines.append(cur+',');cur=n
                else: cur=cur+', '+n if cur else n
            lines.append(cur)
            for j,l in enumerate(lines): b+=t(l,xa+1,y+H+11.5+j*6.6,5.8,INK,'F5',anchor='start')
        fr+=f'<rect x="45" y="{y+H}" width="435" height="5" fill="{OAK}"/><rect x="45" y="{y-5}" width="435" height="5" fill="{OAK}"/>'
        for x in(45,175,345,475): fr+=f'<rect x="{x}" y="{y-5}" width="5" height="{H+10}" fill="{OAK}"/>'
        b+=t(LONG[q],33,y+H/2,17,INK,'F6',rot=-90)
    L,U=scaled('Æble',.42);o+=draw(L,458,y0-5-U.bounds[3])+t('æble, hele året',436,y0-10,5.2,INK,'F5',anchor='end')
    save2('4-reolen',o+fr+b+t('Årets frugt og bær',45,60,29,INK,'F6',anchor='start',ls=-.6))

# 5 ---- the words
def width(s,f):
    F=TTFont(f'../fonts/{f}');cm=F.getBestCmap();h=F['hmtx'];return sum(h[cm[ord(c)]][0] for c in s)/F['head'].unitsPerEm
def ordene():
    INK='#1b1b1b';col=dict(W='#3d79c2',F='#4f9d57',S='#f7b500',E='#e4512b')
    lines=[(z,n) for z in SEQ for n in MEM[z]]+[('EW','Pære')];lh=22.05;y0=30;o=rect('#ffffff')
    rng={}
    for i,(z,n) in enumerate(lines):
        o+=t(n,24,y0+(i+.79)*lh,22.5,INK,'F5',anchor='start',ls=-.6)
        for q in z: 
            if z=='EW': q='W' if i==0 else 'E'
            e=rng.setdefault(q,[i,i]);e[1]=i
    x={'W':236,'F':0,'S':0,'E':0}
    for q,(a,b_) in rng.items():
        L=(b_-a+1)*lh-5;w=width(LONG[q],'familjen-grotesk-latin-600-normal.woff2');z=L/(w-.07);cap=.70*z
        yb=y0+a*lh+2.5
        # reads downwards; baseline on the left
        X={'W':190,'F':292,'S':190,'E':292}[q]
        o+=f'<text transform="translate({X} {yb-.035*z:.2f}) rotate(90)" font-family="F6" font-size="{z:.2f}" fill="{col[q]}">{LONG[q]}</text>'
    s_='Æble hele året';z=(len(lines)*lh-5)/(width(s_,'familjen-grotesk-latin-600-normal.woff2')-.07)
    o+=f'<text transform="translate(396 {y0+2.5-.02*z:.2f}) rotate(90)" font-family="F6" font-size="{z:.2f}" fill="#a81c2b">{s_}</text>'
    save2('5-ordene',o)

# 6 ---- four prints that belong together
def fire():
    C=dict(W='#c5d8e6',F='#cfe0ae',S='#fbd774',E='#f0a888');INK='#1f3a30';PW,PH,G=236,372,16;o=f'<rect width="1120" height="640" fill="#efece6"/>'
    col={}
    for z in('EW','WF','FS','SE'):
        ns=MEM[z];k=1.
        if z=='FS':
            keep=HJ.ART['Rabarber'];HJ.ART['Rabarber']=norm(N.T([(g.intersection(box(-60,-60,60,150)),c) for g,c in N.rabarber()],a=-90));col[z]=[(scaled('Rabarber',.62)[0],150,0)];HJ.ART['Rabarber']=keep;continue
        ns={'SE':['Hyben','Vandmelon','Blåbær','Vindrue','Tyttebær','Blomme','Brombær']}.get(z,ns)
        def lay(K): 
            it=[scaled(n,K*size(n)**-.5) for n in ns];return it,sum(U.bounds[3]-U.bounds[1] for _,U in it)
        lo,hi=1,9 if z!='EW' else 11
        for _ in range(14):
            m=(lo+hi)/2
            if lay(m)[1]+9*(len(ns)-1)<276: lo=m
            else: hi=m
        def zig(K):
            r=[];pl=[];y=0
            for j,n in enumerate(ns):
                L,U=scaled(n,K*size(n)**-.5);w=U.bounds[2]-U.bounds[0];X=(.2*w*(1 if j%2 else -1)) if z=='SE' else 0
                yy=y-U.bounds[1]
                if pl:
                    yy=pl[-1].centroid.y
                    while any(AF.translate(U,X,yy).distance(p)<5 for p in pl): yy+=1
                pl.append(AF.translate(U,X,yy).simplify(.4));r.append((L,yy,X));y=0
            t0=min(p.bounds[1] for p in pl);return r,t0,max(p.bounds[3] for p in pl)-t0
        lo,hi=1,(9 if z!='EW' else 11)
        for _ in range(9):
            m=(lo+hi)/2
            if zig(m)[2]<284: lo=m
            else: hi=m
        r,t0,h=zig(lo);d=14+(284-h)/2-t0;r=[(L,y+d,X) for L,y,X in r]
        col[z]=r
    o+=''
    def poster(q,x,y,k=1):
        a,m,b=TRI[q];s=f'<rect width="{PW}" height="{PH}" fill="{C[q]}"/>'
        for z,X in((a,0),(b,PW)):
            for L,yy,dx in col[z]: s+=draw(L,X+dx,yy)
        if q not in POS:
            r=box(50,20,PW-50,292) if q!='F' else box(58,20,PW-58,118).union(box(58,190,PW-58,292))
            if q=='F':
                POS[q]=[(scaled('Passionsfrugt',.95)[0],PW/2,70),(scaled('Mango',.82)[0],PW/2,236)]
            else: POS[q]=[(L,xx,yy) for n,xx,yy,Q,L,S,ly in pack(box(44,18,PW-54,294).difference(box(0,122,82,178)) if q=='S' else box(48,18,PW-48,294),MEM[m],0,.01,4,gap=3,pw=.42,kmax=5)]
        for L,xx,yy in POS[q]: s+=draw(L,xx,yy)
        s+=t(LONG[q],PW/2,336,34,INK,'F6',ls=-.8)
        names=[n.lower() for z in(a,m,b) for n in MEM[z]];ls=[];cur=''
        for n in names:
            if cur and len(cur)+len(n)>62: ls.append(cur+',');cur=n
            else: cur=cur+', '+n if cur else n
        ls.append(cur)
        for j,l in enumerate(ls): s+=t(l,PW/2,348+j*6,4.7,INK,'F4')
        i=f'c{q}{int(x)}{int(y)}'
        return f'<g transform="translate({x} {y}) scale({k})"><rect x="1.5" y="3" width="{PW}" height="{PH}" fill="#000" opacity=".10"/><clipPath id="{i}"><rect width="{PW}" height="{PH}"/></clipPath><g clip-path="url(#{i})">{s}</g></g>'
    POS={};x0=(1120-4*PW-3*G)/2
    for i,q in enumerate('WFSE'): o+=poster(q,x0+i*(PW+G),44)
    o+=t('Hæng årstiden i midten',x0,480,20,INK,'F6',anchor='start',ls=-.3)
    for j,l in enumerate(('Hvert tryk deler frugter med sine naboer.','Når året går, flytter du bare et tryk fra','den ene ende til den anden.')): o+=t(l,x0,498+j*11,8.2,INK,'F4',anchor='start')
    for i,(nm,tr) in enumerate((('Nu er det sommer','FSE'),('Nu er det efterår','SEW'),('Nu er det vinter','EWF'))):
        bx=x0+255+i*252;k=.27
        for j,q in enumerate(tr): o+=poster(q,bx+j*(PW*k+5),478,k)
        o+=t(nm,bx+(3*PW*k+10)/2,594,8.2,INK,'F5')
    save2('6-fire-tryk',o,1120,640)

# 7 ---- the path
def stien():
    flat(True);INK='#1d2433';C=dict(W='#8dbbe0',F='#a5cf7b',S='#ffd04a',E='#f58a5b');WD=71
    pts=[];ys=[142,256,370,484,598];xl,xr=110,390;r=57
    for i,y in enumerate(ys):
        a,b=((xl,xr) if i%2==0 else(xr,xl))
        s=66 if i==0 else a;e=(434 if i==4 else b);pts+=[(s+(e-s)*j/40,y) for j in range(41)]
        if i<4:
            sg=1 if i%2==0 else -1;pts+=[(b+sg*r*sin(pi*j/40),y+r-r*cos(pi*j/40)) for j in range(1,40)]
    LN=LineString(pts);lst=[('EW','Pære')]+[(z,n) for z in SEQ[1:] for n in MEM[z]]+[('EW','Pære')];n_=len(lst);st=LN.length/n_
    o=rect('#ffffff');runs=[]
    for i,(z,n) in enumerate(lst):
        if runs and runs[-1][0]==z: runs[-1][2]=i+1
        else: runs.append([z,i,i+1])
    lane=lambda a,b,off:substring(LN,a,b).offset_curve(off).buffer(WD/4,cap_style=2) if off else substring(LN,a,b).buffer(WD/2,cap_style=2)
    for z,a,b in runs:
        a,b=a*st-.2,b*st+.2;a=max(a,0)
        if len(z)==1: o+=poly(lane(a,b,0),C[z])
        else:
            for q in z: o+=poly(lane(a,b,WD/4 if q in 'WS' else -WD/4),C[q])
    for i in range(1,n_):
        p=LN.interpolate(i*st);u=LN.interpolate(i*st+.5);dx,dy=(u.x-p.x)*2,(u.y-p.y)*2
        o+=f'<path d="M{p.x-dy*WD/2:.1f} {p.y+dx*WD/2:.1f}L{p.x+dy*WD/2:.1f} {p.y-dx*WD/2:.1f}" stroke="#fff" stroke-width="2.4"/>'
    for i,(z,n) in enumerate(lst):
        p=LN.interpolate((i+.5)*st);U0=HJ.ART[n][1].bounds;k=min(46/(U0[2]-U0[0]),46/(U0[3]-U0[1]));k=min(k,9.2*size(n)**-.55*1.1)
        L,U=scaled(n,k);o+=outline(L,p.x,p.y-4.5,INK,.95)+t(n,p.x,p.y+29,6 if len(n)<11 else 5.4,INK,'F6')
    for q,z in zip('WFSE','WFSE'):
        a,b=[(a,b) for zz,a,b in runs if zz==z][0]
        LABEL[q]=(LN.interpolate((a+b)/2*st),a,b)
    flat(False);L,U=scaled('Æble',.6);
    o+=t('Smag på året',64,62,42,INK,'F6',anchor='start',ls=-1.2)+t('Følg stien. Farvelæg frugten, når du har smagt den.',65.5,83,9.4,INK,'F4',anchor='start')
    o+=draw(L,412,52)+t('Æblet er med hele året',412,90,6,INK,'F6')
    for q,x in zip('WFSE',(66,154,242,330)): o+=f'<rect x="{x}" y="655" width="13" height="13" rx="6.5" fill="{C[q]}"/>'+t(LONG[q],x+18,665,11,INK,'F6',anchor='start')
    o+=t('To farver: frugten hører til i begge årstider',66.5,683,7,INK,'F4',anchor='start')
    save2('7-stien',o)
LABEL={}
for f in(drejeskiven,skiven2,taarnet,reolen,ordene,fire,stien):
    if f.__name__ in sys.argv[1:]: f();print('ok',f.__name__)
