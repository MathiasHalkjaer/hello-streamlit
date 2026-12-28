import base64,sys
from math import *
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('out',exist_ok=True)
BG='#f1f0ec';INK='#22282b'
D='#2b2833';BR='#6b4a37';RED='#b53c2f';COR='#cf6a5b';PINK='#d18f88';CR='#f4ead6';SAND='#f2dcb8';TAN='#dfcba2'
OR='#df9445';ROR='#cd6e33';APR='#e8b37b';YE='#ebcb72';YR='#ddb348';OC='#d3a141';PL='#573855';WI='#842835';DW='#54202f'
GR='#76853f';LG='#a9b768';PG='#c0c98c';VG='#e4e7c8';DG='#335244';OL='#b8b163';BL='#435c7a'
f=lambda v:f'{v:.2f}'
def pt(r,a): # clockwise from up
    return r*sin(radians(a)),-r*cos(radians(a))
def C(r,c,x=0,y=0): return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{c}"/>'
def P(d,c,extra=''): return f'<path d="{d}" fill="{c}" {extra}/>'
def L(x1,y1,x2,y2,c,w): return f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
def S(d,c,w): return P(d,'none',f'stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"')
def G(s,x=0,y=0,rot=0): return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)})">{s}</g>'
def rays(n,r1,r2,c,w,off=0):
    return ''.join(L(*pt(r1,a),*pt(r2,a),c,w) for a in [off+i*360/n for i in range(n)])
def seed(l,w,c): # round end up (outward), point down, centred
    r=w/2;t=-l/2+r
    return P(f'M0 {f(l/2)}C{f(-r*.35)} {f(l*.2)} {f(-r)} {f(t+r*.9)} {f(-r)} {f(t)}A{f(r)} {f(r)} 0 0 1 {f(r)} {f(t)}C{f(r)} {f(t+r*.9)} {f(r*.35)} {f(l*.2)} 0 {f(l/2)}Z',c)
def ring(n,rad,l,w,c,off=0,tilt=0):
    return ''.join(G(seed(l,w,c),*pt(rad,a),a+tilt*(-1)**i) for i,a in enumerate(off+k*360/n for k in range(n)))
def leaf(l,w,c,sharp=.0): # base at origin, pointing up
    return P(f'M0 0C{f(-w*.75)} {f(-l*.25)} {f(-w*.72)} {f(-l*.72)} 0 {f(-l)}C{f(w*.72)} {f(-l*.72)} {f(w*.75)} {f(-l*.25)} 0 0Z',c)
def star(n,ro,ri,c,sw=3):
    q=[pt(ro if i%2==0 else ri,i*180/n) for i in range(2*n)]
    return P('M'+'L'.join(f'{f(x)} {f(y)}' for x,y in q)+'Z',c,f'stroke="{c}" stroke-width="{sw}" stroke-linejoin="round"')
def clip(id,r,s): return f'<clipPath id="{id}"><circle r="{f(r)}"/></clipPath><g clip-path="url(#{id})">{s}</g>'
def citrus(R,rind,pith,flesh,n,rw,r0,r1,gap,off,k=2.2):
    s=C(R,rind)+C(R-rw,pith)
    d=gap/2+k; a0,a1=r0+k,r1-k; h=180/n
    for i in range(n):
        m=off+i*360/n
        e=lambda r,sg: pt(r,m+sg*(h-degrees(asin(min(1,d/r)))))
        if a0*sin(radians(h))<d: a0=d/sin(radians(h))+.3
        q=[e(a0,-1),e(a1,-1),e(a1,1),e(a0,1)]
        s+=P(f'M{f(q[0][0])} {f(q[0][1])}L{f(q[1][0])} {f(q[1][1])}A{f(a1)} {f(a1)} 0 0 1 {f(q[2][0])} {f(q[2][1])}L{f(q[3][0])} {f(q[3][1])}Z',flesh,f'stroke="{flesh}" stroke-width="{2*k}" stroke-linejoin="round"')
    return s

# --- fruits: fn(angle on wheel) -> svg centred on 0,0
def kiwi(a):
    s=C(52,BR)+C(48.3,GR)
    for i in range(24):
        w=degrees(2.1/43)
        x1,y1=pt(14,i*15-w);x2,y2=pt(43.5,i*15-w);x3,y3=pt(43.5,i*15+w);x4,y4=pt(14,i*15+w)
        s+=P(f'M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}L{f(x3)} {f(y3)}L{f(x4)} {f(y4)}Z',LG)
    return s+ring(24,22.5,6.4,3.1,D,7.5)+C(14,VG)
def rabarber(a):
    s='';y=-66
    for h,c,l in [(20,WI,'#c25a69'),(25,PINK,SAND),(24,RED,COR),(27,PG,VG),(40,COR,PINK)]:
        y0,y1=max(y,-65.99),min(y+h,65.99);h0,h1=sqrt(66**2-y0*y0),sqrt(66**2-y1*y1)
        s+=P(f'M{f(-h0)} {f(y0)}L{f(h0)} {f(y0)}A66 66 0 0 1 {f(h1)} {f(y1)}L{f(-h1)} {f(y1)}A66 66 0 0 1 {f(-h0)} {f(y0)}Z',c)
        ys=(y+h*.36,y+h*.66) if h<40 else (y+9.5,y+17)
        for yy in ys:
            hw=sqrt(max(0,66**2-yy**2))-5
            s+=L(-hw,yy,hw,yy,l,1.3)
        y+=h+2
    return G(s,rot=17)
def jordbaer(a):
    s=C(45.5,RED)
    for n,r,o in [(12,27,0),(17,34.5,8),(21,40.5,0)]: s+=ring(n,r,4.6,2.7,YE,o)
    return s+''.join(G(leaf(20.5,6,DG),*pt(1.5,x),x+9) for x in range(0,360,45))
def stikkel(a):
    s=C(38.5,PG)
    for k in (-34,-19,0,19,34):
        s+=S(f'M0 -33C{f(k*1.27)} -22 {f(k*1.27)} 22 0 33',VG,1.7)
    return G(s+C(3.9,BR,0,-33.5),rot=a)
def drup(R,base,c,rows,core=None,id='x'):
    s=C(R,base)
    for n,r,q,o in rows: s+=''.join(C(q,c,*pt(r,o+i*360/n)) for i in range(n))
    if core: s+=C(*core)
    return s
def kirse(a): return G(C(40,WI)+C(9.5,DW)+S('M0 0C4 -15 4 -32 -2 -47','#76853f',3.2),rot=a)
def fersken(a):
    s=C(65.5,PINK)+C(61.3,SAND)
    for i in range(44): s+=L(*pt(20,i*360/44),*pt(41.5 if i%2==0 else 33,i*360/44),COR,2.2)
    return s+P('M0 -27.5C6 -25 21.5 -19 21.5 1C21.5 17 9 24 1 27.5C-7 25 -21.5 17 -21.5 0C-21.5 -17 -8 -26 0 -27.5Z',BR)
def ribs(a):
    s=''
    for q in range(-2,3):
        for r in range(-2,3):
            if abs(q+r)<=2: s+=C(7.7,RED,16.2*(q+r/2),16.2*r*sqrt(3)/2)
    return G(s,rot=9)
def melon(a):
    return C(90,DG)+C(83.3,VG)+C(77.6,COR)+ring(11,51,14,8.6,D,-2,9)+ring(5,22.5,14,8.6,D,-5,8)
def hylde(a):
    N=78;ps=[(59*sqrt((i+.5)/N),i*137.508) for i in range(N)]
    s=''.join(L(0,0,*pt(*p),WI,1.2) for p in ps[-13:])
    return s+''.join(C(4.8,D,*pt(*p)) for p in ps)
def trane(a):
    s=C(36.5,WI)+C(32,'#edd2c0')
    for i in range(4):
        q='M0 -5.5C-5 -9 -11.5 -17 -11.5 -21C-11.5 -26 -5 -27.5 0 -27.5C5 -27.5 11.5 -26 11.5 -21C11.5 -17 5 -9 0 -5.5Z'
        s+=G(P(q,PINK)+G(seed(8,5,BR),0,-14.5),rot=20+90*i)
    return s
def paere(a):
    s=C(68,OL);N=74
    for i in range(6,N):s+=C(1.15,GR,*pt(63.5*sqrt((i+.5)/N),i*137.508+20))
    return s+S('M0 0C-7 -6 -13 -16 -16 -29',BR,3.6)+C(7.6,BR)
def mandarin(a):
    n=10;e=54;s=''
    for i in range(n):
        x1,y1=pt(e,i*36);x2,y2=pt(e,i*36+36)
        s+=P(f'M0 0L{f(x1)} {f(y1)}A18.4 18.4 0 0 1 {f(x2)} {f(y2)}Z',OR,f'stroke="{OR}" stroke-width=".3"')
    return s+rays(n,9.5,54,SAND,1.9)+C(4.7,SAND)
def ananas(a):
    s=''.join(C(13,'#94762f',*pt(72.5,i*360/26)) for i in range(26))+C(75,YE)
    s+=rays(24,48.5,64,OC,3)+rays(24,31,40.5,OC,2.4,7.5)
    return s+C(17.6,BG)
def blomme(a):
    st=P('M-27 0C-17 -13 -5 -17 7 -17A17 17 0 0 1 7 17C-5 17 -17 13 -27 0Z',BR)+S('M-19 .5C-9 9 3 11 16 9',TAN,1.7)
    return C(51,PL)+C(45,OC)+st
def mango(a):
    st=P('M0 -47C21 -31 25 14 3 47Q0 50 -3 47C-25 14 -21 -31 0 -47Z',SAND,f'stroke="{SAND}" stroke-width="2.5" stroke-linejoin="round"')
    for x,y1,y2 in [(-8.5,-19,21),(0,-31,31),(8.5,-21,19)]: st+=S(f'M{x*.7} {y1}Q{x*1.35} 0 {x*.7} {y2}',APR,1.6)
    return C(74.5,'#b5502f')+C(69.3,OR)+G(st,rot=-37)
def vindrue(a):
    return C(41,PL)+C(36.7,PG)+rays(20,24.5,32,VG,2,4)+G(seed(23,12.5,BR),-1,-8,62)+G(seed(23,12.5,BR),2,8,80)

F=[ # name, radius, art
('Kiwi',52,kiwi),
('Citron',59,lambda a:citrus(59,YR,CR,YE,8,4.2,6,50.3,3,35)),
('Appelsin',69,lambda a:citrus(69,ROR,CR,OR,10,4.6,10,59.5,3.4,10)),
('Lime',51,lambda a:citrus(51,GR,VG,LG,9,3.5,7,44.3,2.6,22)),
('Grapefrugt',78.5,lambda a:citrus(78.5,APR,CR,COR,12,4.5,14,65.5,3.2,13)),
('Passionsfrugt',56.5,lambda a:C(56.5,PL)+C(51,'#edd2c0')+C(43,OC)+ring(11,32,11,6.6,D,-5,7)+ring(5,14,11,6.6,D,2,8)),
('Mango',74.5,mango),('Rabarber',66,rabarber),('Jordbær',45.5,jordbaer),('Stikkelsbær',38.5,stikkel),
('Hindbær',41,lambda a:drup(41,WI,'#c25a69',[(14,34,7,0),(9,20.3,6.2,0)],(12.2,DW),'hi')),
('Abrikos',48.5,lambda a:C(48.5,OR)+C(44.3,APR)+G(f'<ellipse rx="15.5" ry="18.5" fill="#9c6a43"/>'+S('M3 -12.5C9 -7 10.5 2 8 10',SAND,1.7),rot=-22)),
('Kirsebær',40,kirse),('Fersken',65.5,fersken),('Ribs',40,ribs),
('Solbær',30.5,lambda a:C(30.5,D)+C(26.2,DW)+ring(7,13.5,9.8,5.4,PINK,-6)),
('Vandmelon',90,melon),
('Blåbær',33.5,lambda a:C(33.5,BL)+star(5,16,9.8,D)+C(6.6,'#64798f')),
('Hyben',37,lambda a:C(37,ROR)+C(25.6,CR)+ring(10,16.8,8.6,5.2,OC,8,5)+ring(5,5.8,7.2,4.4,OC,-20)),
('Brombær',41,lambda a:drup(41,D,PL,[(14,33.6,7.4,0),(8,18.5,6.5,5),(3,6.2,4.6,20)],None,'br')),
('Vindrue',41,vindrue),
('Tyttebær',32.3,lambda a:C(32.3,RED)+G(star(4,13.8,5.6,DW),rot=-6)+C(3.7,COR)),
('Blomme',51,blomme),('Hyldebær',64,hylde),('Tranebær',36.5,trane),('Pære',68,paere),('Mandarin',61,mandarin),('Ananas',85,ananas)]

CX,CY=0,0;OUT=565
def place(gap):
    t=0;out=[0]
    n=len(F)
    for i in range(n):
        R1,R2=F[i][1],F[(i+1)%n][1];a,b=OUT-R1,OUT-R2;c=R1+R2+gap
        t+=degrees(acos((a*a+b*b-c*c)/(2*a*b)));out.append(t)
    return out
lo,hi=0,60
for _ in range(60):
    m=(lo+hi)/2
    if place(m)[-1]>360: hi=m
    else: lo=m
A=[t-1.3 for t in place(lo)[:-1]]
ang={n:a for (n,_,_),a in zip(F,A)}
rad={n:r for n,r,_ in F}
print('gap',round(lo,2),{k:round(v) for k,v in ang.items()},file=sys.stderr)
def T(s,x,y,size,w=400,anchor='middle',fill=INK,rot=0,ls=.01):
    return f'<text transform="translate({f(x)} {f(y)}) rotate({f(rot)})" text-anchor="{anchor}" font-size="{size}" font-weight="{w}" fill="{fill}" letter-spacing="{f(size*ls)}">{s}</text>'
def arc(r,a,b):
    (x1,y1),(x2,y2)=pt(r,a),pt(r,b)
    return P(f'M{f(x1)} {f(y1)}A{r} {r} 0 {int(b-a>180)} 1 {f(x2)} {f(y2)}','none',f'stroke="{INK}" stroke-width="1.5"')
def wheel(FS=17):
    s=''
    for n,R,fn in F:
        a=ang[n]; s+=G(fn(a),*pt(OUT-R,a))
        r=OUT-2*R-14
        if n=='Kirsebær': r=OUT-2*R-13
        x,y=pt(r,a); m=a%360
        # baseline shift so x-height is centred on the radius
        if m<180: s+=G(T(n,0,FS*.33,FS,anchor='end'),x,y,a-90) if m>1 else ''
        else: s+=G(T(n,0,FS*.33,FS,anchor='start'),x,y,a+90)
    # apple
    s+=C(126,RED)+C(117,CR)
    for i in range(5): s+=G(G(leaf(59,25,TAN),0,-5)+G(seed(29,15.5,BR),0,-35.5),rot=72*i)
    for i in range(10): s+=C(2.4,TAN,*pt(80.5,18+36*i))
    s+=T('Æble',0,160,FS)+T('hele året',0,183,FS,fill='#6d7072')
    # seasons: each arc covers exactly the fruit in season
    def edge(n,side): return ang[n]+side*degrees(asin((rad[n])/(OUT-rad[n])))
    def mid(a,b): return (ang[a]+ang[b]+(360 if ang[b]<ang[a] else 0))/2
    I,O,g=587,601,4.6
    e=lambda n,sd: edge(n,sd)
    s+=arc(I,e('Pære',-1),360-g)+arc(I,g,e('Grapefrugt',1))
    s+=arc(O,max(e('Citron',-1),5.5),90-g)+arc(O,90+g,e('Rabarber',1))
    s+=arc(I,e('Rabarber',-1),180-g)+arc(I,180+g,e('Blomme',1))
    s+=arc(O,e('Vandmelon',-1),270-g)+arc(O,270+g,e('Pære',1))
    fs=19
    s+=T('Vinter',0,-I+fs*.35,fs,500)+T('Sommer',0,I+fs*.35,fs,500)
    s+=G(T('Forår',0,fs*.35,fs,500),O,0,90)+G(T('Efterår',0,fs*.35,fs,500),-O,0,-90)
    return s
W=1415
def page(ratio,cy,ty,bleed=0):
    H=W*ratio
    b64=lambda w:base64.b64encode(open(f'fonts/figtree-latin-{w}-normal.woff2','rb').read()).decode()
    ff=''.join(f'@font-face{{font-family:Figtree;font-weight:{w};src:url(data:font/woff2;base64,{b64(w)})}}' for w in(400,500))
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {f(H)}" font-family="Figtree"><rect width="{W}" height="{f(H)}" fill="{BG}"/><g transform="translate({W/2} {f(cy*H)})">{wheel()}</g>{T("Årets frugt og bær",W/2,ty*H,45,500)}</svg>'
    return f'<!doctype html><meta charset=utf-8><style>{ff}@page{{margin:0}}html,body{{margin:0;background:{BG}}}svg{{display:block;width:100vw;height:100vh}}</style>{svg}'
open('out/5070.html','w').write(page(1.4,.435,.93))
open('out/A.html','w').write(page(sqrt(2),.435,.93))
