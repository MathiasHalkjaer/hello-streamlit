"""Five directions for the fruit wheel. 500x700 mm artboards."""
import sys,os,random,io,contextlib,base64
from math import *
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(H))
with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
    import natur as N, poster as P
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
from shapely import affinity as AF
os.chdir(H)
pol=N.pol
SEC={'W':0,'WF':45,'F':90,'FS':135,'S':180,'SE':225,'E':270,'EW':315}
MEM=dict(W='Ananas Mandarin Kiwi',WF='Grapefrugt Lime Appelsin Citron',F='Mango Passionsfrugt',FS='Rabarber',S='Fersken Jordbær Kirsebær Abrikos Hindbær Solbær Ribs Stikkelsbær',SE='Vindrue Vandmelon Blomme Hyben Blåbær Brombær Tyttebær',E='Hyldebær Tranebær',EW='Pære')
MEM={k:v.split() for k,v in MEM.items()}
RAW={n:fn for n,fn,*_ in N.ITEMS}
def melon():
    s=[(N.circ(88),N.GREEN),(N.circ(81),N.PALE),(N.circ(76),N.CORAL)]
    for n,r,o in((13,58,0),(7,30,15)): s+=[(N.mv(N.rot(N.tear(13,7.4),o+i*360/n),*pol(r,o+i*360/n)),N.NIGHT) for i in range(n)]
    return s
def rab():
    return N.T([(g.intersection(box(-60,-60,60,130)),c) for g,c in N.rabarber()],a=38)
RAW['Vandmelon']=melon;RAW['Rabarber']=rab
def norm(L):
    U=unary_union([g.buffer(0) for g,_ in L]);a,b,c,d=U.bounds;L=N.T(L,-(a+c)/2,-(b+d)/2);return L,AF.translate(U,-(a+c)/2,-(b+d)/2)
ART={n:norm(f()) for n,f in RAW.items()}
def size(n): a,b,c,d=ART[n][1].bounds;return sqrt((c-a)*(d-b))
def scaled(n,k,a=0):
    f=lambda g:AF.rotate(AF.scale(g,k,k,origin=(0,0)),a,origin=(0,0));return [(f(g),c) for g,c in ART[n][0]],f(ART[n][1].simplify(.5))
def draw(L,x,y,cm=lambda c:c): return f'<g transform="translate({x:.2f} {y:.2f})">'+''.join(f'<path d="{N.path(g.simplify(.02))}" fill="{cm(c)}"/>' for g,c in L)+'</g>'
def t(s,x,y,z,fill,font,w=400,anchor='middle',ls=0,rot=0): return f'<text transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f})" font-family="{font}" font-size="{z}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>'
def rect(c): return f'<rect width="500" height="700" fill="{c}"/>'
def circ(r,c,x=250,y=0,e=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {e}/>'
def poly(g,c,e=''): return f'<path d="{N.path(g)}" fill="{c}" {e}/>'
def sector(r0,r1,a0,a1,n=60): 
    a=[a0+(a1-a0)*i/n for i in range(n+1)];return Polygon([pol(r1,x) for x in a]+[pol(r0,x) for x in reversed(a)])
def arcd(r,a0,a1,rev=False):
    (x,y),(u,v)=(pol(r,a1),pol(r,a0)) if rev else(pol(r,a0),pol(r,a1));return f'M{x:.2f} {y:.2f}A{r} {r} 0 {int(abs(a1-a0)>180)} {int(not rev)} {u:.2f} {v:.2f}'
ID=[0]
def onarc(s,r,a,z,fill,font,w=400,ls=0,flip=None):
    """text centred on angle a of radius r, always readable"""
    ID[0]+=1;a%=360;fl=(90<a<270) if flip is None else flip
    R=r+z*.7 if fl else r
    return f'<path id="p{ID[0]}" d="{arcd(R,a-80,a+80,fl)}" fill="none"/><text font-family="{font}" font-size="{z}" font-weight="{w}" fill="{fill}" letter-spacing="{ls}" text-anchor="middle"><textPath href="#p{ID[0]}" startOffset="50%">{s}</textPath></text>'
FONT={'YS':('young-serif',400),'BF':('bagel-fat-one',400),'J3':('jost',300),'J4':('jost',400),'U4':('unbounded',400),'U7':('unbounded',700),'F4':('familjen-grotesk',400),'F5':('familjen-grotesk',500)}
def save(name,body):
    css=''.join(f'@font-face{{font-family:{k};src:url(data:font/woff2;base64,{base64.b64encode(open(f"../fonts/{f}-latin-{w}-normal.woff2","rb").read()).decode()})}}' for k,(f,w) in FONT.items() if f'"{k}"' in body)
    open(f'out/{name}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{css}text{{font-synthesis:none}}body{{margin:0}}svg{{display:block;width:100vw}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700">{body}</svg>')
def at(x,y,s): return f'<g transform="translate({x} {y})">{s}</g>'
def pack(region,names,cw,lz,seed,gap=3,pw=.55,kmax=3.):
    """largest common scale at which every fruit + its label fits the region; then spread out"""
    R=random.Random(seed);x0,y0,x1,y1=region.bounds;names=sorted(names,key=size,reverse=True)
    def shape(n,k):
        s=k*size(n)**(pw-1)*4;L,U=scaled(n,s);b=U.bounds;w=len(n)*lz*cw/2;ly=b[3]+lz*1.15
        return L,unary_union([U.convex_hull if n!='Citron' else U,box(-w,ly-lz*.8,w,ly+lz*.2)]).convex_hull,ly
    def go(k):
        out=[]
        for n in names:
            L,S,ly=shape(n,k);ok=None
            for _ in range(500):
                x,y=R.uniform(x0,x1),R.uniform(y0,y1);Q=AF.translate(S,x,y)
                if region.contains(Q) and all(Q.distance(o[3])>gap for o in out): ok=(n,x,y,Q,L,S,ly);break
            if not ok:return None
            out.append(ok)
        return out
    best=None;lo,hi=.1,kmax
    for _ in range(11):
        m=(lo+hi)/2;r=next((g for g in(go(m) for _ in range(6)) if g),None)
        if r: best,lo=r,m
        else: hi=m
    def clr(Q,o,i): return min([region.exterior.distance(Q)*1.0]+[Q.distance(p[3])*.8 for j,p in enumerate(o) if j!=i])
    for it in range(2500):
        i=R.randrange(len(best));b=best[i];q=6*(1-it/2500)+.4;x,y=b[1]+R.gauss(0,q),b[2]+R.gauss(0,q);Q=AF.translate(b[5],x,y)
        if region.contains(Q) and clr(Q,best,i)>clr(b[3],best,i): best[i]=(b[0],x,y,Q,*b[4:])
    return best
LONG={'W':'Vinter','F':'Forår','S':'Sommer','E':'Efterår'}

# 1 ---- KRANSEN: a wreath
def kransen():
    BG,INK='#f3d3cb','#24413a';R=random.Random(11);cx,cy=250,290;placed=[];front='';back=''
    big=1.0
    pal=((N.GREEN,N.LEAF),(N.LEAF,N.SAGE),(N.GREEN,N.GREEN),(N.GREEN,N.LEAF))
    for i in range(150): # three even rows of leaves, all pointing clockwise
        d=i*7.2+(i//50)*2.4;r=(150,186,168)[i//50]+R.uniform(-3,3);l=R.uniform(36,43);x,y=pol(r,d)
        back+=draw(N.leaf(l,l*.42,d+90+(38,-38,R.uniform(-12,12))[i//50],0,0,pal[(i*3+i//50)%4]),x,y)
    todo=[]
    for q,m in MEM.items():
        for n in m: todo.append((n,q,1.,1500))
    todo.sort(key=lambda v:-size(v[0]))
    fill=[]
    for q,m in MEM.items():
        for j in range(16 if len(m)<4 else 12):
            n=sorted(m,key=size)[j%len(m)]
            if n in('Ananas','Vandmelon','Vindrue','Mango','Grapefrugt') : continue
            if n in('Rabarber','Hyldebær','Pære') and j>=(2 if n!='Hyldebær' else 4)*1: continue
            fill.append((n,q,.84,500))
    for n,q,f,tr in todo+fill:
        k=3.55*size(n)**-.43*f;best=None
        for _ in range(tr):
            a=SEC[q]+R.uniform(-22.5,22.5);r=R.uniform(136,199);x,y=pol(r,a)
            L,U=scaled(n,k,R.uniform(-24,24) if n!='Rabarber' else R.uniform(-8,8));Q=AF.translate(U.buffer(0),x,y)
            if all(Q.distance(o)>1.5 for o in placed): best=(Q,L,x,y);break
        if best: placed.append(best[0]);front+=draw(*best[1:])
        elif f==1: print('krans missing',n)
    L,U=scaled('Æble',.56);front+=draw(L,0,-78)
    b=at(cx,cy,back+front+t('Årets',0,-8,36,INK,'YS')+t('frugt og bær',0,26,31,INK,'YS'))
    b+=at(cx,cy,''.join(onarc(LONG[k],224,SEC[k],10,INK,'YS',flip=(k=='S')) for k in LONG))
    cols=[('Vinter',['EW','W','WF']),('Forår',['WF','F','FS']),('Sommer',['FS','S','SE']),('Efterår',['SE','E','EW'])]
    for i,(h,ss) in enumerate(cols):
        x=42+i*108;b+=t(h,x,574,9.5,INK,'YS',anchor='start')
        names=sorted(sum((MEM[q] for q in ss),['Æble']))
        two=[names[j:j+1] for j in range(len(names))]
        lines=[];cur=''
        for n in names:
            if len(cur)+len(n)>27: lines.append(cur+',');cur=n
            else: cur=(cur+', '+n) if cur else n
        lines.append(cur)
        for j,l in enumerate(lines): b+=t(l.lower().replace('æble','æble'),x,585+j*7.6,5.3,INK,'YS',anchor='start')
    save('1-kransen',rect(BG)+b)

# 2 ---- KREDSLØB: a solar system. Every fruit has its own orbit; the lit part is its season
def kredsloeb():
    BG,INK='#10182b','#f3ead8';cx,cy=250,272;b='';R=random.Random(5)
    sp={'W':(-45,45),'WF':(-45,135),'F':(45,135),'FS':(45,225),'S':(135,225),'SE':(135,315),'E':(225,315),'EW':(225,405)}
    rad={n:r for n,r,_ in P.F};art={n:f for n,_,f in P.F};ang=P.ang
    fr=[(n,s) for s,m in MEM.items() for n in m]
    fr.sort(key=lambda q:rad[q[0]]+R.uniform(-14,14))
    k=lambda n:1.75*rad[n]**.5
    r0,step=43,6.7;pos=[]
    for i,(n,s) in enumerate(fr):
        r=r0+i*step;a0,a1=sp[s];best=None
        m=9 if len(s)==1 else 42
        for a in range(int(a0+m),int(a1-m+1)):
            if r>200 and min(abs((a-z+180)%360-180) for z in(0,90,180,270))<17: continue
            x,y=pol(r,a);c=min([hypot(x-u,y-v)-k(n)-q for u,v,q in pos]+[r-26-k(n)])
            if best is None or c>best[0]: best=(c,a,x,y)
        pos.append((best[2],best[3],k(n)));fr[i]=(n,s,r,best[1],best[0])
    for n,s,r,a,_ in fr:
        a0,a1=sp[s]
        b+=f'<circle r="{r:.2f}" fill="none" stroke="#3a4663" stroke-width=".35"/><path d="{arcd(r,a0+1,a1-1)}" fill="none" stroke="#d9b877" stroke-width=".9" stroke-linecap="round"/>'
    for j in(45,135,225,315): 
        x,y=pol(36,j);u,v=pol(237,j);b+=f'<path d="M{x} {y}L{u} {v}" stroke="{BG}" stroke-width="2.2"/>'
    lab=''
    for n,s,r,a,c in fr:
        x,y=pol(r,a);K=k(n)/rad[n]
        if c<0: print('orbit overlap',n,round(c,1))
        b+=circ(k(n)+1.6,BG,x,y)+f'<g transform="translate({x:.2f} {y:.2f}) scale({K:.3f})">{art[n](ang[n]).replace("#f1f0ec",BG).replace("#2b2833","#6b6f9c" if n=="Hyldebær" else "#2b2833").replace("#573855","#80567f" if n=="Brombær" else "#573855")}</g>'
        lab+=t(n,x,y+k(n)+5,4.3,INK,'J4').replace('<text',f'<text stroke="{BG}" stroke-width="1.6" paint-order="stroke"')
    ap=P.C(126,P.RED)+P.C(117,P.CR)+''.join(P.G(P.G(P.leaf(59,25,P.TAN),0,-5)+P.G(P.seed(29,15.5,P.BR),0,-35.5),rot=72*i) for i in range(5))
    b+=circ(33,BG,0,0)+f'<g transform="scale(.2)">{ap}</g>'+t('Æble',0,32,4.3,INK,'J4').replace('<text',f'<text stroke="{BG}" stroke-width="1.6" paint-order="stroke"')+lab
    for q in LONG: b+=onarc(LONG[q].upper(),236.5 ,SEC[q],8,'#d9b877','J4',ls=2.4)
    st=''.join(circ(R.choice((.35,.5,.8)),'#8b95b3',R.uniform(8,492),y) for y in [R.uniform(8,692) for _ in range(120)] if not 565<y<630)
    save('2-kredsloeb',rect(BG)+st+circ(243,BG,cx,cy)+at(cx,cy,b)+t('ÅRETS FRUGT OG BÆR',253,600,25,INK,'J3',ls=5.5)+t('Hver frugt har sin egen bane. Den lyser, når den er i sæson.',250,618,7.6,'#aeb6cb','J4'))

# 3 ---- SKIVEN: the year is one giant slice, three inks
def lum(c): c=c.lstrip('#');r,g,b=[int(c[i:i+2],16)/255 for i in(0,2,4)];return .3*r+.59*g+.11*b
def skiven():
    DK,RD,CR='#4a0f2a','#f2553a','#ffe9d2';PK='#f9a48a'
    def ink(c): v=lum(c);return DK if v<.36 else RD if v<.47 else PK if v<.64 else CR
    cx,cy=250,276;Ro=262
    b=circ(Ro,PK,0,0)+circ(Ro-13,CR,0,0)
    for s,a in SEC.items():
        w=sector(0,Ro-24,a-22.5,a+22.5).buffer(-7).buffer(4.5);w=w.difference(Point(0,0).buffer(48));w=w.buffer(-3).buffer(3)
        shared=len(s)==2;f=DK if shared else RD
        b+=poly(w,f)
        def cm(c,sh=shared):
            q=ink(c)
            if sh: return RD if q==DK else(PK if q==RD else q)
            return q if q!=RD else DK
        reg=w.buffer(-3.5)
        if not shared: reg=reg.difference(Point(0,0).buffer(400).difference(Point(0,0).buffer(Ro-46)))
        best=pack(reg if reg.geom_type=='Polygon' else max(reg.geoms,key=lambda g:g.area),MEM[s],.6,5.6,3,gap=1.6,pw=.35 if s in('S','SE') else .5,kmax=5)
        for n,x,y,Q,L,S,ly in best:
            o={'Lime':{N.SAGE:PK,N.MOSS:RD,N.PALE:CR},'Brombær':{'#5a3a63':PK,N.NIGHT:RD,N.GREEN:CR},'Stikkelsbær':{N.SAGE:PK,N.PALE:CR}}.get(n,{})
            b+=draw(L,x,y,lambda c:o.get(c) or cm(c))+t(n,x,y+ly,5.6,CR,'BF')
        if not shared: b+=onarc(LONG[s],Ro-42,a,13,CR,'BF')
    L,U=scaled('Æble',.62);b+=draw(L,0,-3,lambda c:ink(c))+t('Æble',0,36,5.6,DK,'BF')
    save('3-skiven',rect(RD)+at(cx,cy,b)+t('Årets frugt',250,606,62,CR,'BF')+t('og bær',250,662,62,CR,'BF'))

# 4 ---- FARVERNE: no pictures, only the colours of each fruit
def farverne():
    BG,INK='#faf8f3','#1d1d1b';p=P
    B={'Kiwi':[(1,p.BR),(5,p.GR),(1.4,p.D),(3,p.VG)],'Citron':[(1.2,p.YR),(1,p.CR),(8,p.YE)],'Appelsin':[(1.4,p.ROR),(1,p.CR),(8,p.OR)],'Lime':[(1.5,p.GR),(.8,p.VG),(8,p.LG)],
    'Grapefrugt':[(1,p.APR),(1.8,p.CR),(8,p.COR)],'Passionsfrugt':[(2,p.PL),(1.4,'#edd2c0'),(5,p.OC),(1,p.D),(1,p.OC)],'Mango':[(2.4,'#b5502f'),(5,p.OR),(3,p.SAND)],
    'Rabarber':[(2,p.WI),(2,p.PINK),(2,p.RED),(2,p.PG)],'Jordbær':[(8,p.RED),(1,p.SAND),(1.6,p.DG)],'Stikkelsbær':[(3,p.PG),(.6,p.VG),(3,p.PG),(.6,p.VG),(2,p.PG),(1,p.BR)],'Hindbær':[(7,'#c25a69'),(3,p.WI)],
    'Abrikos':[(1.4,p.OR),(6,p.APR),(3,'#9c6a43')],'Kirsebær':[(8,p.WI),(1.6,p.DW),(.8,p.GR)],'Fersken':[(1.4,p.PINK),(5,p.SAND),(1.4,p.COR),(3,p.BR)],'Ribs':[(9,p.RED),(1,p.GR)],'Solbær':[(3,p.D),(6,p.DW),(1,p.PINK)],
    'Vandmelon':[(1.6,p.DG),(1.2,p.VG),(5,p.COR),(.8,p.D),(1.6,p.COR)],'Blåbær':[(7,p.BL),(1,'#64798f'),(2.4,p.D)],'Hyben':[(4,p.ROR),(3,p.CR),(3,p.OC)],'Brombær':[(6,p.PL),(4,p.D)],'Vindrue':[(1.4,p.PL),(6,p.PG),(2,p.BR)],
    'Tyttebær':[(8,p.RED),(2,p.DW)],'Blomme':[(2,p.PL),(5,p.OC),(3,p.BR)],'Hyldebær':[(7,p.D),(2.6,p.WI)],'Tranebær':[(1.6,p.WI),(1.6,'#edd2c0'),(5,p.PINK),(1.6,'#edd2c0')],'Pære':[(1,p.GR),(7,p.OL),(1.6,p.CR),(1,p.BR)],
    'Mandarin':[(7,p.OR),(.7,p.SAND),(2,p.OR),(.7,p.SAND)],'Ananas':[(1,p.DG),(2,'#94762f'),(6,p.YE),(1.4,p.OC)]}
    names=[n for n,*_ in P.F];w=360/28;b='';ro,ri=197,88
    for i,n in enumerate(names):
        a=i*w;tot=sum(x for x,_ in B[n]);r=ro
        for v,c in B[n]:
            q=r-(ro-ri)*v/tot;b+=poly(sector(q,r+.05,a-w/2+.0,a+w/2,16),c);r=q
        x,y=pol(203,a);m=a%360
        b+=t(n,*((x,y)),6.1,INK,'F5',anchor='start' if m<180 else 'end',rot=a-90 if m<180 else a+90).replace('<text ','<text dominant-baseline="central" ')
    for i in range(28):
        x,y=pol(ri-1,(i+.5)*w);u,v=pol(ro+1,(i+.5)*w);b+=f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{BG}" stroke-width="1.1"/>'
    ix=names.index
    for nm,s,e,r in(('Vinter','Pære','Grapefrugt',80),('Forår','Citron','Rabarber',70.5),('Sommer','Rabarber','Blomme',80),('Efterår','Vandmelon','Pære',70.5)):
        a0,a1=ix(s)*w-w/2+1.5,ix(e)*w+w/2-1.5
        if a1<a0:a0-=360
        m=(a0+a1)/2;g=degrees((len(nm)*1.65+2)/r)
        b+=''.join(f'<path d="{arcd(r,*q)}" stroke="{INK}" stroke-width=".7" fill="none"/>' for q in((a0,m-g),(m+g,a1)))+onarc(nm,r-2,m,6.1,INK,'F5')
    for r,c in((56,p.RED),(51,p.CR),(25,p.TAN),(12,p.BR)): b+=circ(r,c,0,0)
    b+=t('Æble',0,40,6.1,INK,'F5')
    save('4-farverne',rect(BG)+at(250,276,b)+t('Årets frugt og bær',30,634,27,INK,'F5',anchor='start',ls=-.6)+t('29 frugter, kun i farver. Skræl yderst, kerne inderst.',31,650,7,INK,'F4',anchor='start'))

# 5 ---- DREJESKIVEN: a disc the children turn
def drej():
    BG,BLU,INK,WH='#f7c6d0','#2540a8','#16245c','#fffaf0';RED='#f0452e'
    alls=dict(W=['EW','W','WF'],F=['WF','F','FS'],S=['FS','S','SE'],E=['SE','E','EW'])
    inner={}
    for q,ss in alls.items():
        reg=sector(48,206,SEC[q]-42,SEC[q]+42).buffer(-3);names=sum((MEM[x] for x in ss),[])
        inner[q]=pack(reg,names,.68,4.4,7,gap=1.3,pw=.35 if q=='S' else .5,kmax=5)
    def disc(q,full=True):
        s=circ(214,WH,0,0)
        for n,x,y,Q,L,S,ly in inner[q]: s+=draw(L,x,y)+(t(n,x,y+ly,4.4,INK,'U4') if full else '')
        cover=Point(0,0).buffer(214,128).difference(sector(44,209,SEC[q]-44,SEC[q]+44).buffer(-4).buffer(4))
        a=SEC[q]+180
        hx,hy=pol(186,a);cover=cover.difference(Point(hx,hy).buffer(13))
        s+=poly(cover,BLU)+circ(13,BG,hx,hy)
        s+=circ(40,RED if 0 else WH,0,0);L,U=scaled('Æble',.6);s+=draw(L,0,-3)+(t('Æble',0,34,4.4,INK,'U4') if full else '')
        return s
    b=disc('S')
    b+=t('Hvad er',0,-128,24,WH,'U7')+t('i sæson?',0,-99,24,WH,'U7')
    b+=t('Drej skiven og se,',0,-76,8,WH,'U4')+t('hvad vi kan spise nu',0,-65,8,WH,'U4')
    for q in LONG: b+=onarc(LONG[q],220,SEC[q],13,RED if q=='S' else INK,'U7')
    o=rect(BG)+at(250,258,b)
    for i,q in enumerate(('W','F','E')):
        o+=at(92+i*88,594,f'<g transform="scale(.175)">{disc(q,False)}</g>'+t(LONG[q],0,52,7,INK,'U7'))
    o+=t('Årets',348,574,21,INK,'U7',anchor='start')+t('frugt',348,598,21,INK,'U7',anchor='start')+t('og bær',348,622,21,INK,'U7',anchor='start')
    save('5-drejeskiven',o)
for f in(kransen,kredsloeb,skiven,farverne,drej):
    if __name__=='__main__' and (len(sys.argv)<2 or f.__name__ in sys.argv[1:]): f();print('ok',f.__name__)
