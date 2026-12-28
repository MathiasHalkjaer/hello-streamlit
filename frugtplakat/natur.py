"""Aarets frugt og baer - every fruit at actual size on 50x70 cm. Units are millimetres."""
import base64,os
from math import *
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely import affinity as AF
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('out',exist_ok=True)
BG='#f3efe6';INK='#1f3a30'
GREEN='#24513f';LEAF='#4b7a50';SAGE='#a9b985';PALE='#e3e6c3';MOSS='#74893a'
RED='#cf3a2b';DRED='#a82a26';CORAL='#e9705a';PINK='#f0a99b';BLUSH='#f6d5c4'
ORA='#ee8a2c';DORA='#d96c1f';SAF='#f0b03a';LEM='#f6d04d';DLEM='#e9b52f';CREAM='#fbf1d9'
WINE='#6d1f33';PLUM='#4c2a4b';LILAC='#7d4d78';NIGHT='#2a2438';BLUE='#3f5f8c';DBLUE='#2b4268';BROWN='#6a4630';TAN='#b98452'
# ---------- geometry
def pol(r,a): return (r*sin(radians(a)),-r*cos(radians(a)))
def circ(r,x=0,y=0): return Point(x,y).buffer(r,64)
def ell(a,b,x=0,y=0): return AF.translate(AF.scale(circ(1),a,b),x,y)
def mv(g,x=0,y=0): return AF.translate(g,x,y)
def rot(g,a,o=(0,0)): return AF.rotate(g,a,origin=o)
def blob(p,n=28,closed=True): # smooth curve through points
    N=len(p);out=[]
    for i in range(N if closed else N-1):
        g=lambda k:p[k%N] if closed else p[max(0,min(N-1,k))]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for j in range(n):
            t=j/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in(0,1)))
    if closed: return Polygon(out).buffer(0)
    return LineString(out+[p[-1]])
def sym(h): return blob(h+[(-x,y) for x,y in reversed(h) if abs(x)>1e-6])
def line(p,w): return blob(p,closed=False).buffer(w/2,16)
def tear(l,w): # point at bottom
    r=w/2;return unary_union([circ(r,0,-l/2+r),Polygon([(-r*.93,-l/2+r*1.35),(r*.93,-l/2+r*1.35),(0,l/2)])]).buffer(-w*.08).buffer(w*.08)
def shade(b,dx,dy): return b.difference(mv(b,-dx,-dy)).buffer(-.05)
def leaf(l,w,a=0,x=0,y=0,c=(GREEN,LEAF)):
    R=(l*l/4+w*w/4)/w;b=circ(R,R-w/2,-l/2).intersection(circ(R,-R+w/2,-l/2))
    return [(mv(rot(g,a),x,y),k) for g,k in((b,c[0]),(b.intersection(box(0,-l,w,0)),c[1]))]
def star(n,ro,ri):return Polygon([pol(ro if i%2==0 else ri,i*180/n) for i in range(2*n)]).buffer(ro*.12)
T=lambda L,x=0,y=0,a=0:[(mv(rot(g,a),x,y),c) for g,c in L]
# ---------- fruit
def ananas():
    s=[];b=Polygon([(54*copysign(abs(cos(t))**.8,cos(t)),76*copysign(abs(sin(t))**.8,sin(t))) for t in[i*pi/180 for i in range(360)]])
    crown=[(-74,30,0),(-60,34,0),(60,34,0),(74,30,0),(-46,52,1),(46,52,1),(-30,72,0),(30,72,0),(-15,88,1),(15,88,1),(0,100,0)]
    for a,l,k in crown: s+=leaf(l+7,17,a*.72,a*.32,-66,(GREEN,LEAF) if k==0 else(LEAF,SAGE))
    s.append((b,DORA))
    w,h=18,21;ins=b.buffer(-1.6)
    for r in range(-9,10):
        for q in range(-5,6):
            x=q*w+(w/2 if r%2 else 0);y=r*h/2
            d=Polygon([(x,y-h/2),(x+w/2,y),(x,y+h/2),(x-w/2,y)]).buffer(-2.6).buffer(1.7).intersection(ins)
            if d.area>4:
                s.append((d,SAF))
                if d.area>70: s.append((circ(1.5,x,y),DORA))
    return s
def citrus(R,rind,pith,flesh,n,rw,pw,gap,off=0,k=2):
    s=[(circ(R),rind),(circ(R-rw),pith)];F=circ(R-rw-pw)
    for i in range(n):
        a=off+i*360/n;h=180/n
        w=Polygon([(0,0)]+[pol(R*1.5,a-h+j*2*h/8) for j in range(9)]).intersection(F)
        s.append((w.buffer(-gap/2-k).buffer(k),flesh))
    return s
def kiwi():
    b=ell(31,25);s=[(b,BROWN),(ell(29,23),MOSS),(ell(22,16.5),SAGE),(ell(10,6.5),PALE)]
    return s+[(mv(rot(tear(4.6,2.3),a),15.5*sin(radians(a)),-11.2*cos(radians(a))),NIGHT) for a in range(0,360,18)]
def mandarin():
    b=blob([(0,-22),(17,-25),(31,-6),(26,17),(0,26),(-26,17),(-31,-6),(-17,-25)])
    return [(b,ORA),(shade(b,8,7),DORA)]+leaf(30,13,62,1,-20)+leaf(24,11,-58,-1,-20)+[(circ(2.6,0,-21),GREEN)]
def paere():
    b=sym([(0,-52),(11,-49),(17,-34),(21,-14),(33,8),(35,28),(24,47),(0,51)])
    f=[(circ(.7,*p),MOSS) for p in[(-14,10),(-20,24),(-9,30),(-4,14),(2,36),(-14,40),(-9,-6),(-3,-22),(3,2),(8,24)]]
    return [(b,'#c3bf55'),(shade(b,10,3),'#a3a440')]+f+leaf(32,13,64,2,-54)+[(line([(0,-49),(1,-58),(5,-66)],3),BROWN)]
def citron():
    b=blob([(-47,0),(-39,-7),(-22,-26),(0,-32),(22,-27),(37,-9),(46,-5),(47,3),(38,9),(22,27),(0,32),(-22,26),(-39,7)])
    return T([(b,LEM),(shade(b,5,11),DLEM)],a=-20)
def appelsin():
    b=circ(39);d=[(circ(.75,*pol(r,a)),DORA) for r,a in[(12,300),(20,330),(24,285),(14,235),(26,255),(29,310),(10,20),(22,200),(6,150),(24,5)]]
    return [(b,ORA),(shade(b,9,9),DORA)]+d+[(mv(star(5,3.6,1.7),4,-29),GREEN)]
def aeble():
    b=sym([(0,-31),(13,-37),(30,-33),(41,-12),(39,10),(29,29),(13,38),(0,35.5)])
    hole=blob([(-13,-33),(0,-25),(13,-33),(0,-30)])
    return [(b,RED),(shade(b,10,5),DRED),(hole,DRED)]+leaf(34,15,58,2,-37)+[(line([(0,-28),(-1,-40),(-6,-50)],3.2),BROWN)]
def mango():
    b=blob([(-62,4),(-48,-26),(-12,-43),(28,-39),(55,-18),(61,8),(44,33),(8,44),(-32,36)])
    c=b.intersection(blob([(-80,-60),(20,-60),(-2,-22),(8,8),(-10,30),(-14,70),(-80,60)]))
    return T([(b,SAF),(c,CORAL),(shade(b,5,10),ORA),(line([(60,-3),(66,-6),(70,-12)],4),BROWN)],a=-22)
def passion():
    s=[(circ(27),PLUM),(circ(23.5),BLUSH),(circ(19.5),SAF)]
    for n,r,o in((9,14,0),(5,6.6,20)): s+=[(mv(rot(tear(6.2,3.6),o+i*360/n),*pol(r,o+i*360/n)),NIGHT) for i in range(n)]
    return s
def rabarber():
    s=[]
    for x,t,h,c,l,g in((11,30,288,PINK,CORAL,(LEAF,GREEN)),(-10.5,6,306,CORAL,DRED,(GREEN,LEAF))):
        st=Polygon([(x-6.4,t-4),(x+6.4,t-4),(x+9,h),(x-9,h)]).buffer(-1).buffer(1)
        s+=[(st,c)]+[(LineString([(x+d*.75,t+22+abs(d)*4),(x+d,h-12-abs(d)*2)]).buffer(.5),l) for d in(-4.4,0,4.4)]
        s+=[(st.intersection(box(-60,h-6,60,h)),PALE)]
        lf=mv(sym([(0,6),(9,9),(15,2),(14,-7),(17,-15),(13,-23),(11,-31),(5,-36),(0,-42)]),x,t)
        s+=[(lf,g[0])]+[(line([(x,t+6),(x+a*.4,t-10+b*.3),(x+a,t+b)],w),c) for a,b,w in((0,-30,1.8),(-9,-15,1.1),(9,-15,1.1))]
    return s
def jordbaer1():
    b=sym([(0,-17),(10,-18.5),(17.5,-10),(14,5),(6,18),(0,21.5)])
    s=[(b,RED),(shade(b,4.5,1),DRED)]
    for x,y in[(0,-6),(-8,-7),(8,-7),(-12,-2),(-4,0),(4,0),(12,-3),(-8,5),(0,6),(8,5),(-4,11),(4,11),(0,16)]: s.append((mv(tear(2.3,1.3),x,y),LEM))
    for a in(-100,-62,-25,25,62,100): s+=leaf(13,5.5,180+a,0,-18,(GREEN,GREEN))
    return s+[(line([(0,-17),(1,-23),(4,-26)],1.8),GREEN)]
def jordbaer(): return T(jordbaer1(),-13,3,14)+T(jordbaer1(),22,-4,-16)
def drupe(c1,c2,w,h,n=(3,4,5,4,3,2)):
    s=[];r=w/9.2;H=len(n)
    s.append((ell(w/2-1.2,h/2-1.2),c2))
    for j,k in enumerate(n):
        for i in range(k): s.append((circ(r,(i-(k-1)/2)*r*1.85,-h/2+r+j*(h-2*r)/(H-1)),(c1,c2)[0] if (i+j)%3 else c2[:0] or c1))
    return s
def berry(c1,c2,w,h):
    s=[(sym([(0,-h/2+1),(w*.36,-h/2+2),(w*.47,-h*.12),(w*.33,h*.3),(0,h/2)]),c2)];rows=(3,4,3,2,1);r=w*.112
    for j,k in enumerate(rows):
        for i in range(k): s.append((circ(r,(i-(k-1)/2)*w*.245,-h/2+r+1.6+j*(h-2*r-3)/4.1),c1))
    for a in(-72,-36,0,36,72): s+=leaf(7,3.6,a,0,-h/2+2,(GREEN,GREEN))
    return s
def hindbaer(): c=('#dc5a68','#b5344b');return T(berry(*c,21,23),-17,4,12)+T(berry(*c,21,23),8,-5,-8)
def brombaer(): c=(LILAC,NIGHT);c=('#5a3a63',NIGHT);return T(berry(*c,23,28),-14,2,10)+T(berry(*c,23,28),13,-1,-12)
def stik1():
    b=ell(10.5,11.5);s=[(b,SAGE)]
    for k in(-7.4,-3.8,0,3.8,7.4): s.append((line([(k*.15,-10.6),(k,-3),(k,3),(k*.15,10.6)],.7).intersection(b),PALE))
    return s+[(Polygon([(-1.6,10.5),(1.6,10.5),(2.6,16),(0,14),(-2.6,16)]),BROWN)]
def stikkel(): return T(stik1(),-12,1,14)+T(stik1(),12,-3,-16)
def abrikos(): return [(circ(23.5),ORA),(circ(21.4),'#f8c06a'),(ell(9.5,11.5),BROWN),(shade(ell(9.5,11.5),3.4,1),'#4e3222')]
def kirse():
    s=[(line([(-13,16),(-9,-6),(4,-26)],1.7),MOSS),(line([(15,12),(13,-8),(4,-26)],1.7),MOSS)]
    for x,y in((-13,24),(15,20)):
        b=mv(sym([(0,-9.5),(6,-11.2),(12,-3),(9,8.5),(0,11.5)]),x,y);s+=[(b,DRED),(shade(b,4,2.5),WINE)]
    return s+leaf(32,14,72,4,-26)
def fersken():
    b=circ(36);c=circ(44,-30,-6).intersection(b)
    return [(b,PINK),(b.difference(circ(46,-22,-8)),CORAL),(line([(3,-35),(10,-16),(9,2),(2,14)],1.3),DRED)]
def ribs():
    s=[]
    for ox,n,a in((-8,6,9),(8,5,-9)):
        t=[(line([(0,-28),(.6,-10),(0,-24+n*8.6)],1.1),MOSS)]
        for j in range(n):
            y=-20+j*8.8
            t+=[(circ(4.2,d,y),c) for d,c in(((-4.5,RED),(4.5,DRED)) if j<n-1 else((0,RED),))]
        s+=[(mv(rot(g,a,(0,-28)),ox*.6,0),c) for g,c in t]
    return s+leaf(24,15,-62,0,-27)
def solbaer():
    s=[(line([(0,-22),(-1,-6),(1,14)],1),MOSS)]
    for i,(x,y) in enumerate([(-7,-8),(6,-10),(-13,1),(-1,0),(12,-1),(-7,10),(6,9),(0,19)]):
        s+=[(circ(5.8,x,y),NIGHT),(mv(star(5,1.7,.8),x+1,y+2.4),LILAC)]
    return s
def blomme():
    b=ell(22,26);return [(b,PLUM),(shade(b,-7,2),LILAC),(line([(3,-25),(8,-10),(7,6),(1,17)],1.1),NIGHT)]+[(line([(1,-24),(3,-33)],2.4),BROWN)]
def blaabaer():
    s=[]
    for x,y,a in((-17,3,0),(-2,8,20),(13,2,40),(-8,-7,55),(6,-10,10)):
        s+=[(circ(7.6,x,y),BLUE if(x+y)%2 else '#54749f'),(mv(rot(star(5,3.7,1.8),a),x,y),DBLUE)]
    return s
def hyben():
    s=[];top=(0,-30)
    for x,y,a in((-19,2,24),(1,9,0),(20,1,-24)):
        b=sym([(0,-12),(5.5,-9),(9,1),(5.5,10),(0,12.5)])
        t=[(b,RED),(shade(b,3,1),DRED)]+[(rot(Polygon([(-.9,0),(.9,0),(0,8)]),q),BROWN) for q in()]
        t+=[(mv(rot(Polygon([(-1.1,0),(1.1,0),(0,8)]),q),0,11),BROWN) for q in(-28,0,28)]
        e=mv(rot(Point(0,-12),a),x,y);s+=[(line([(e.x,e.y),(x*.45,-18),top],1.4),BROWN)]+T(t,x,y,a)
    return s+leaf(24,11,-62,*top)
def vindrue():
    s=[(line([(0,-50),(0,-64),(6,-70)],3.4),BROWN)];rows=(3,4,5,4,3,2,1);c=(PLUM,LILAC,'#643a62')
    for j,k in enumerate(rows):
        for i in range(k):
            x=(i-(k-1)/2)*17.4;s.append((circ(9.4,x,-46+j*15.4),c[(round(x/8.7)+3*j)//2%3]))
    return s+leaf(38,24,-64,-1,-55)
def hylde():
    import random;R=random.Random(4);ps=[];s=[]
    top=lambda x:-34+24*(x/46)**2; bot=lambda x:0+5*(x/46)**2
    for _ in range(60000):
        x=R.uniform(-46,46);y=R.uniform(top(x),bot(x))
        if all((x-a)**2+(y-b)**2>6.7**2 for a,b in ps): ps.append((x,y))
    b=(0,27)
    for k in(-38,-26,-14,-4,7,17,28,39): s.append((line([b,(k*.42,10),(k,-11+5*(k/46)**2)],1.3),WINE))
    s.append((line([(0,20),b,(-1,38)],2.8),WINE))
    return s+[(circ(3,x,y),NIGHT) for x,y in ps]
def trane():
    s=[]
    for x,y,a in((-15,3,20),(0,-6,-10),(15,2,30),(1,10,80)):
        b=ell(8.2,7);s+=T([(b,WINE if x else '#8f2740'),(shade(b,2.6,2),'#52162a' if x else WINE),(circ(1,-6,0),PINK)],x,y,a)
    return s
def tytte():
    s=[(line([(-14,8),(0,-3),(18,-11)],1),BROWN)]
    for x,y,a in((-10,3,-50),(-1,-3,-20),(9,-8,10),(18,-11,66),(6,-5,130)): s+=leaf(11,6.5,a,x,y)
    return s+[(circ(4,x,y),RED if i%2 else DRED) for i,(x,y) in enumerate([(-9,10),(-2,6),(0,13),(7,8)])]
MR=88
def melon():
    pg=box(0,0,500,700);s=[(circ(MR),GREEN),(circ(MR-7),PALE),(circ(MR-12),CORAL)]
    for n,r,o in((15,66,0),(9,42,20)):
        s+=[(mv(rot(tear(11,6.4),o+i*360/n),*pol(r,o+i*360/n)),NIGHT) for i in range(n)]
    return [(g.intersection(box(-200,-200,200,8)),c) for g,c in s]
A,B,C,D=145,345,300,415 # the four sheets overlap between A-B (across) and C-D (down)
def sc(f,k): return lambda:[(AF.scale(g,k,k,origin=(0,0)),c) for g,c in f()]
# name, art, x, y, label y, label x
ITEMS=[
('Ananas',sc(ananas,.8),91,149,221,91),('Mandarin',sc(mandarin,.94),39,253,287,39),('Kiwi',sc(kiwi,.94),106,253,287,106),
('Grapefrugt',lambda:citrus(56,SAF,CREAM,CORAL,11,3.4,5,3,8),215,98,166,215),('Lime',lambda:citrus(25.5,MOSS,PALE,SAGE,9,2.4,1.6,1.7,0,1.3),307,76,113,307),
('Appelsin',appelsin,292,181,232,292),('Citron',citron,208,229,275,208),
('Mango',mango,422,122,183,422),('Passionsfrugt',passion,422,234,273,422),
('Pære',sc(paere,.88),100,363,403,34),('Æble',aeble,202,361,0,202),
('Rabarber',lambda:T(rabarber(),a=-90),397,363,404,424),
('Vindrue',sc(vindrue,.93),199,516,580,199),('Blomme',sc(blomme,.95),265,475,511,265),('Hyben',sc(hyben,.88),315,479,516,315),
('Blåbær',blaabaer,265,543,569,263),('Brombær',sc(brombaer,.95),315,545,573,315),('Tyttebær',sc(tytte,.88),318,600,627,321),('Vandmelon',melon,245,700,674,245),
('Fersken',sc(fersken,.9),459,458,502,459),('Jordbær',sc(jordbaer,.96),380,479,514,383),('Kirsebær',sc(kirse,.9),382,554,596,382),('Abrikos',sc(abrikos,.96),462,536,570,462),
('Hindbær',hindbaer,466,597,623,463),('Solbær',solbaer,424,636,672,424),('Ribs',ribs,380,650,686,381),('Stikkelsbær',stikkel,469,653,680,469),
('Hyldebær',sc(hylde,1.25),72,535,597,72),('Tranebær',trane,72,632,662,72)]
def path(g):
    if g.is_empty: return ''
    gs=getattr(g,'geoms',[g]);d=''
    for p in gs:
        if p.geom_type!='Polygon': continue
        for r in[p.exterior,*p.interiors]: d+='M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in r.coords[:-1])+'Z'
    return d
NS=6.2
def txt(s,x,y,size,w=400,fill=INK,anchor='middle',ls=0): return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>'
WI,FO,SO,EF='#cbdbe7','#d3e1b5','#f8da86','#f0b898'
WF,FS,SE,EW='#a9cbc0','#e3d06c','#f0a766','#d4b3bb'; MID='#fbf5e7'
def R(x0,y0,x1,y1,c): return f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{c}"/>'
bg=''.join([R(-5,-5,B,D,WI),R(A,-5,505,D,FO),R(A,C,505,705,SO),R(-5,C,B,705,EF),R(-5,-5,A,C,WI),
  R(A,-5,B,C,WF),R(B,C,505,D,FS),R(A,D,B,705,SE),R(-5,C,A,D,EW),R(A,C,B,D,MID)])
art='';lab='';boxes=[]
def head(n,m,x,y): 
    boxes.append(('H:'+n,box(0,0,.01,.01),box(x,y-11,x+len(n)*7.6,y+2)));boxes.append(('M:'+n,box(0,0,.01,.01),box(x,y+5,x+len(m)*2.25,y+10)))
    return txt(n,x-.6,y,16,500,INK,'start',-.3)+txt(m,x,y+9,4.8,400,INK,'start')
def cap(n,x,y):
    boxes.append(('C:'+n,box(0,0,.01,.01),box(x,y-5,x+len(n)*2.9,y+1.5)));return txt(n,x,y,6.2,400,INK,'start')
lab+=head('Vinter','december–februar',13,27)+head('Forår','marts–maj',B+13,27)
lab+=head('Sommer','juni–august',B+13,D+20)+head('Efterår','september–november',13,D+20)
lab+=cap('Vinter og forår',A+12,21)+cap('Forår og sommer',B+13,C+15)+cap('Sommer og efterår',A+12,D+14)+cap('Efterår og vinter',13,C+15)
lab+=''.join(txt(t,256,345+i*17,17.5,500,INK,'start',-.35) for i,t in enumerate(('Årets','frugt','og bær')))+txt('Tegnet i naturlig størrelse',256.6,391,4.8,400,INK,'start')
for n,fn,x,y,ly,lx in ITEMS:
    ly=ly or 409;L=T(fn(),x,y);U=unary_union([g.buffer(0) for g,_ in L]).intersection(box(-9,-9,500,700))
    art+=f'<g id="{n}">'+''.join(f'<path d="{path(g.simplify(.012))}" fill="{c}"/>' for g,c in L)+'</g>'
    lab+=txt(n,lx,ly,NS,500,CREAM if n=='Vandmelon' else INK)
    if n=='Æble': lab=lab.replace('>Æble<','>Æble, hele året<')
    w=len(n)*NS*.5;boxes.append((n,U,box(lx-w/2,ly-5,lx+w/2,ly+1.5)))
    b=U.bounds;cx=[0,A,B,500];cy=[0,C,D,700]
    i=sum(x>v for v in(A,B));j=sum(y>v for v in(C,D))
    if b[0]<cx[i]+4 or b[2]>cx[i+1]-4 or b[1]<cy[j]+4 or b[3]>cy[j+1]-4: print('cell',n,[round(v) for v in b])
for i,(n,u,l) in enumerate(boxes):
    if n!='Vandmelon' and l.distance(u)<2.5: print('own label tight',n,round(l.distance(u),1))
    for m,v,k in boxes[i+1:]:
        for t,p,q,lim in(('art',u if len(n)>1 and n[1]!=':' else box(-99,-99,-98,-98),v if m[1]!=':' else box(-199,-99,-198,-98),3),('label>art',l,v,3),('art<label',u,k,3),('labels',l,k,3)):
            if p.distance(q)<lim: print(t,n,m,round(p.distance(q),1))
b64=lambda w:base64.b64encode(open(f'fonts/familjen-grotesk-latin-{w}-normal.woff2','rb').read()).decode()
ff=''.join(f'@font-face{{font-family:FG;font-weight:{w};src:url(data:font/woff2;base64,{b64(w)})}}' for w in(400,500))
for fn,vb,w,h in(('natur','0 0 500 700',500,700),('natur-bleed','-3 -3 506 706',506,706)):
    open(f'out/{fn}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{ff}@page{{size:{w}mm {h}mm;margin:0}}html,body{{margin:0;background:{EF}}}svg{{display:block;width:100vw;height:100vh}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" font-family="FG">{bg}{art}{lab}</svg>')
