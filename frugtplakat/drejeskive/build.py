"""Drejeskiven, print files: poster sheet + sheet with the turning cover and the hub.
CMYK (FOGRA39), text as outlines, 3 mm bleed, TrimBox/BleedBox, spot colour CutContour.
Run with `groent` for the version with vegetables (out/groent).
Construction: poster | 2 x spacer glued to the poster | cover turns round the spacer | apple cap glued on top."""
import sys,os
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(os.path.dirname(D),'syv'))
import syv as Y
from hjul import *
os.chdir(D)
G='groent' in sys.argv;TAG='_frugt-og-groent' if G else '';OUT='out/groent/' if G else 'out/';os.makedirs(OUT,exist_ok=True)
from multiprocessing import Pool
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from PIL import ImageCms,Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColor,CMYKColorSep,Color
from pypdf import PdfReader,PdfWriter
from pypdf.generic import *
MM=72/25.4
# ---- colour
ICC='FOGRA39L_coated.icc';_s=ImageCms.createProfile('sRGB')
_to=ImageCms.buildTransform(_s,ICC,'RGB','CMYK',1);_back=ImageCms.buildTransform(ICC,_s,'CMYK','RGB',1)
BG,BLU,INK,WH,TI,RD='#f7c6d0','#2540a8','#16245c','#fffaf0','#e3e8f8','#f0452e'
HAND={BG:(0,28,9,0),BLU:(100,80,0,0),INK:(100,85,20,30),WH:(0,1,6,0),TI:(11,6,0,0),RD:(0,85,85,0),'#ffffff':(0,0,0,0),'#dddddd':(0,0,0,14)}
def cmyk(h):
    if h in HAND: return HAND[h]
    c=h.lstrip('#');p=Image.new('RGB',(1,1),tuple(int(c[i:i+2],16) for i in(0,2,4)));v=[round(x/2.55) for x in ImageCms.applyTransform(p,_to).getpixel((0,0))]
    return tuple(0 if x<3 else x for x in v)
def proof(q): return tuple(x/255 for x in ImageCms.applyTransform(Image.new('CMYK',(1,1),tuple(round(x*2.55) for x in q)),_back).getpixel((0,0)))
used={}
# ---- text -> outlines (with kerning)
FN={}
def font(k):
    if k not in FN:
        f,w=FONT[k];tt=TTFont(f'../fonts/{f}-latin-{w}-normal.woff2');tt.flavor=None;b=io.BytesIO();tt.save(b)
        FN[k]=(hb.Font(hb.Face(b.getvalue())),tt.getGlyphSet(),tt.getGlyphOrder(),tt['head'].unitsPerEm)
    return FN[k]
def shape(s,k,z):
    F,gs,o,u=font(k);b=hb.Buffer();b.add_str(s);b.guess_segment_properties();hb.shape(F,b);x=0;r=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        assert i.codepoint,s;r.append((o[i.codepoint],(x+p.x_offset)*z/u,p.x_advance*z/u));x+=p.x_advance
    return r,x*z/u
class Pen(BasePen):
    def __init__(s,gs,p,f): super().__init__(gs);s.p=p;s.f=f
    def _moveTo(s,a): s.p.moveTo(*s.f(a))
    def _lineTo(s,a): s.p.lineTo(*s.f(a))
    def _curveToOne(s,a,b,c): s.p.curveTo(*s.f(a),*s.f(b),*s.f(c))
    def _closePath(s): s.p.close()
# ---- a sheet; origin top left of the trimmed page, mm, y down
class Sheet:
    def __init__(s,name,rgb=False,bleed=3,w=500,h=700):
        s.alpha=1;s.rgb,s.bl,s.w,s.h,s.name=rgb,bleed,w,h,name
        s.c=canvas.Canvas(name,pagesize=((w+2*bleed)*MM,(h+2*bleed)*MM),pageCompression=1);s.c.translate(bleed*MM,(h+bleed)*MM);s.c.scale(MM,-MM)
    def col(s,h):
        q=cmyk(h);used[h]=q;return Color(*proof(q),alpha=s.alpha) if s.rgb else CMYKColor(*[x/100 for x in q])
    def geom(s,g,h=None,x=0,y=0,line=None,lw=.25,dash=None,spot=False):
        p=s.c.beginPath()
        for q in getattr(g,'geoms',[g]):
            if q.geom_type!='Polygon': continue
            for r in[q.exterior,*q.interiors]:
                pts=list(r.coords)[:-1];p.moveTo(pts[0][0]+x,pts[0][1]+y)
                for a,b in pts[1:]: p.lineTo(a+x,b+y)
                p.close()
        if h: s.c.setFillColor(s.col(h))
        if line or spot:
            s.c.setStrokeColor(CMYKColorSep(0,1,0,0,spotName='CutContour') if spot else s.col(line));s.c.setLineWidth(lw);s.c.setDash(dash or [])
            if spot: s.c.setStrokeOverprint(True)
        s.c.drawPath(p,fill=int(bool(h)),stroke=int(bool(line or spot)),fillMode=0)
    def art(s,L,x,y):
        for g,h in L:
            g=g.simplify(.015)
            if not g.is_empty: s.geom(g,h,x,y)
    def glyphs(s,items,k,z,h):
        F,gs,o,u=font(k);p=s.c.beginPath();e=z/u
        for n,ox,oy,a in items:
            C,S=cos(radians(a)),sin(radians(a));gs[n].draw(Pen(gs,p,lambda q:(ox+(q[0]*C+q[1]*S)*e,oy+(q[0]*S-q[1]*C)*e)))
        s.c.setFillColor(s.col(h));s.c.drawPath(p,fill=1,stroke=0,fillMode=1)
    def text(s,q,x,y,z,h,k,anchor='middle'):
        r,w=shape(q,k,z);x-=w/2 if anchor=='middle' else 0;s.glyphs([(n,x+a,y,0) for n,a,_ in r],k,z,h);return w
    def arc(s,q,cx,cy,r,a,z,h,k):
        """text centred on compass angle a; r = radius of the inner edge of the letters"""
        g,w=shape(q,k,z);a%=360;f=90<a<270;R=r+z*.7 if f else r;it=[]
        for n,x,d in g:
            th=(x+d/2-w/2)/R*180/pi;b=a-th if f else a+th;px,py=pol(R,b);rot=b-180 if f else b
            it.append((n,cx+px-cos(radians(rot))*d/2,cy+py-sin(radians(rot))*d/2,rot))
        s.glyphs(it,k,z,h)
    def done(s,title):
        s.c.setTitle(title);s.c.save()
        if s.rgb: return
        w=PdfWriter(clone_from=PdfReader(s.name));pg=w.pages[0];b=s.bl*MM;W,H=(s.w+2*s.bl)*MM,(s.h+2*s.bl)*MM
        pg[NameObject('/TrimBox')]=RectangleObject([b,b,W-b,H-b]);pg[NameObject('/BleedBox')]=RectangleObject([0,0,W,H])
        pg.pop('/ArtBox',None);pg['/Resources'].pop('/Font',None);c=pg.get_contents().get_data();k=c.replace(b'BT /F1 12 Tf 14.4 TL ET',b'');assert k!=c and b' Tf' not in k
        q=StreamObject();q._data=k;pg[NameObject('/Contents')]=w._add_object(q.flate_encode())
        st=StreamObject();st._data=open(ICC,'rb').read();st[NameObject('/N')]=NumberObject(4)
        w._root_object[NameObject('/OutputIntents')]=ArrayObject([DictionaryObject({NameObject('/Type'):NameObject('/OutputIntent'),NameObject('/S'):NameObject('/GTS_PDFX'),
            NameObject('/OutputConditionIdentifier'):TextStringObject('FOGRA39'),NameObject('/RegistryName'):TextStringObject('http://www.color.org'),NameObject('/DestOutputProfile'):w._add_object(st.flate_encode())})])
        w.write(s.name)
# ---- geometry (mm)
CX,CY=250,354;R=222;WIN=(51,206);HOLE,SPACER,CAP=30.5,29,42;LZ=5
if G:
    # A vegetable with three seasons sits in two fields that never share a window, so every window shows it exactly once.
    import veg
    HJ=sys.modules['hjul']
    for n,f in veg.VEG.items(): HJ.ART[n]=norm(f())
    WIN=(56,206);HOLE,SPACER,CAP=35,33.5,48;LZ=4.6
    HUB=['Æble','Gulerod','Kartoffel','Løg','Porre'];LONGVEG='Tomat Agurk Peberfrugt Salat Radiser Spinat'.split()
    MEM=dict(MEM,WF=MEM['WF'],F=MEM['F']+['Rødbede','Pastinak'],FS=MEM['FS']+['Asparges']+LONGVEG,S=MEM['S']+['Ærter'],
        SE=MEM['SE']+['Majs','Broccoli','Blomkål','Squash','Aubergine'],E=MEM['E']+['Græskar']+LONGVEG,EW=MEM['EW']+['Grønkål','Rosenkål','Rødkål','Jordskokker','Rødbede','Pastinak'])
    SHOWN={q:sum((MEM[z] for z in Y.TRI[q]),[]) for q in 'WFSE'}
    for q,l in SHOWN.items(): assert len(l)==len(set(l)),(q,l)
COVER=Point(0,0).buffer(R,180)
window=lambda a:sector(*WIN,a-66.8,a+66.8,180).buffer(-4).buffer(4,32)
disc=lambda r:Point(0,0).buffer(r,90)
def grow(region,o,lz,pw,gap,seed,secs):
    """start from a packing, then repeatedly enlarge everything a little and push neighbours apart until it fits again"""
    import time;R=random.Random(seed);end=time.time()+secs;names=[q[0] for q in o];pos=[(q[1],q[2]) for q in o]
    def make(k):
        out=[]
        for n in names:
            L,U=scaled(n,k*size(n)**(pw-1)*4);w=len(n)*lz*.35+.9;ly=U.bounds[3]+lz*1.15
            out.append((L,U.convex_hull.union(box(-w,ly-lz*.8,w,ly+lz*.2)).convex_hull.simplify(.25) if n not in('Citron','Rabarber') else U.simplify(.4).union(box(-w,ly-lz*.8,w,ly+lz*.2)),ly))
        return out
    n=len(names);cost=lambda i,Q,P:3*Q.difference(region).area**.5+sum(max(0,gap-Q.distance(P[j]))+(Q.intersection(P[j]).area**.5 if Q.intersects(P[j]) else 0) for j in range(n) if j!=i)
    k=.2;good=None;step=1.06
    while time.time()<end:
        S=make(k*step);p=list(pos);P=[AF.translate(q[1],*c) for q,c in zip(S,p)];C=[cost(i,P[i],P) for i in range(n)];stop=time.time()+secs/7
        while sum(C)>1e-6 and time.time()<stop:
            i=R.choices(range(n),[c+.02 for c in C])[0]
            if R.random()<.12: # swap two places
                j=R.randrange(n);a,b=p[j],p[i];mvs=[(i,a),(j,b)] if i!=j else []
            else: q=R.choice((.6,2,7,25));mvs=[(i,(p[i][0]+R.gauss(0,q),p[i][1]+R.gauss(0,q)))]
            if not mvs: continue
            P2=list(P)
            for a,c in mvs: P2[a]=AF.translate(S[a][1],*c)
            old=sum(cost(a,P[a],P) for a,_ in mvs);new=sum(cost(a,P2[a],P2) for a,_ in mvs)
            if new<=old+R.expovariate(1)*.03:
                P=P2
                for a,c in mvs: p[a]=c
                C=[cost(a,P[a],P) for a in range(n)]
        if sum(C)<=1e-6: k*=step;pos=p;good=(k,[(names[i],*p[i],P[i],S[i][0],S[i][1],S[i][2]) for i in range(n)])
        else:
            step=1+(step-1)*.5
            if step<1.004: break
    return good
def job(v):
    s,i=v
    if s=='HUB': return pack(disc(CAP-3).difference(box(-60,-60,60,-CAP+12.5)),HUB,.70,4.2,i,gap=1.3,pw=.4,kmax=5)
    a=SEC[s];many=len(MEM[s])>5
    if G and many:
        g=sector(WIN[0]+3,190.5,a-22.5,a+22.5).buffer(-2.8);o=[]
        R=random.Random(i)
        for n in MEM[s]:
            while 1:
                x,y=pol(R.uniform(70,180),a+R.uniform(-16,16))
                if g.contains(Point(x,y)): break
            o.append((n,x,y))
        return grow(g,o,LZ,.22,1.5,i,18)
    try: return pack(sector(WIN[0]+3,190,a-22.5,a+22.5).buffer(-3.6),MEM[s],.70,LZ,i,gap=1.5 if G else 1.9,pw=.35 if many else .5,kmax=5)
    except TypeError: return None # no fit found for this seed
def layout():
    import json
    fn='layout-groent.json' # delete to search for a new layout (about a minute)
    if G and os.path.exists(fn):
        P={}
        for s,o in json.load(open(fn)).items(): P[s]=[(n,x,y,None,scaled(n,k)[0],None,ly) for n,x,y,k,ly in o]
        return P
    P=search()
    if G:
        out={}
        for s,o in P.items():
            out[s]=[]
            for q in o:
                U=unary_union([g.buffer(0) for g,_ in q[4]]).bounds;B=HJ.ART[q[0]][1].bounds
                out[s].append((q[0],round(q[1],2),round(q[2],2),round((U[3]-U[1])/(B[3]-B[1]),4),round(q[6],2)))
        json.dump(out,open(fn,'w'),ensure_ascii=False,indent=1)
        return layout()
    return P
def search():
    jobs=[(s,i) for s in list(SEC)+(['HUB'] if G else []) for i in (range((6 if s=='HUB' else 3) if G else 16) if s=='HUB' or len(MEM[s])>5 else range(5))]
    with Pool() as p: r=p.map(job,jobs,1)
    P={};K={}
    for (s,_),o in zip(jobs,r):
        if o and isinstance(o,tuple):
            if o[0]>K.get(s,0): K[s],P[s]=o
            continue
        if o and (s not in P or sum(q[5].area for q in o)>sum(q[5].area for q in P[s])): P[s]=o
    return P
def under(S,cx,cy):
    S.geom(disc(215),WH,cx,cy)
    for z,a in SEC.items():
        if len(z)==2: S.geom(sector(20,215,a-22.5,a+22.5),TI,cx,cy)
        for n,x,y,Q,L,_,ly in P[z]: S.art(L,cx+x,cy+y);S.text(n,cx+x,cy+y+ly,LZ,INK,'U4')
        S.arc(('' if G else 'kun ')+LONG[z].lower() if len(z)==1 else ' + '.join(LONG[c].lower() for c in z),cx,cy,192.5,a,6.8,INK,'U7')
def poster(S,guide=True):
    S.geom(box(-3,-3,503,703),BG);S.text('Hvad er i sæson?',250,66,35,INK,'U7')
    under(S,CX,CY)
    S.geom(disc(CAP-1),WH,CX,CY)
    if guide:
        S.geom(disc(SPACER),None,CX,CY,line=INK,lw=.25);S.text('Lim afstands-',CX,CY-1,5,INK,'U4');S.text('skiverne her',CX,CY+6,5,INK,'U4')
    for q in LONG: S.arc(LONG[q],CX,CY,228.5,SEC[q],12,INK,'U7')
    if G: S.text('Alt i vinduet er i sæson nu.',250,650,9,INK,'U4');return
    y=650;a,b='Kun i den ene årstid','Deles af to årstider';z=7.4;wa,wb=shape(a,'U4',z)[1],shape(b,'U4',z)[1];x=250-(wa+wb+2*18+22)/2
    for s_,c,w in((a,WH,wa),(b,TI,wb)): S.geom(disc(6),c,x+6,y-2.7);S.text(s_,x+17,y,z,INK,'U4','start');x+=w+18+22
def face(S,cx,cy,a,bleed=0):
    """printed side of the cover, window centred on compass angle a"""
    S.geom(COVER.buffer(bleed,90).difference(window(a).buffer(-bleed)).difference(disc(HOLE-bleed)),BLU,cx,cy)
    m=pol(214,a);tip,l,r=pol(219.5,a),pol(209.8,a-1.7),pol(209.8,a+1.7);S.geom(Polygon([tip,l,r]).buffer(.6),RD,cx,cy)
    k=pol(150,a+180);S.geom(disc(19),RD,cx+k[0],cy+k[1])
    if a==180: S.text('Drej',cx+k[0],cy+k[1]+2.8,8,WH,'U7')
    else:
        g,w=shape('Drej','U7',8);A=a-180;C,Q=cos(radians(A)),sin(radians(A));S.glyphs([(n,cx+k[0]+(x-w/2)*C-2.8*Q,cy+k[1]+(x-w/2)*Q+2.8*C,A) for n,x,_ in g],'U7',8,WH)
    for d in(-1,1):
        b=a+180;S.geom(sector(148.8,151.2,*sorted((b+d*11,b+d*23))),WH,cx,cy)
        S.geom(Polygon([pol(150,b+d*26),pol(144.6,b+d*22.6),pol(155.4,b+d*22.6)]).buffer(.5),WH,cx,cy)
def cap(S,x,y,bleed=0):
    S.geom(disc(CAP+bleed),WH,x,y)
    if G:
        for n,u,v,Q,L,_,ly in P['HUB']: S.art(L,x+u,y+v);S.text(n,x+u,y+v+ly,4.2,INK,'U4')
        S.arc('hele året',x,y,CAP-9.5,0,6,INK,'U7');return
    L,U=scaled('Æble',.62);S.art(L,x,y-3);S.text('Æble',x,y+35,5,INK,'U4')
def parts(S,mode):
    """mode hand = thin line to cut along by hand, die = CutContour for a print shop"""
    S.geom(box(-3,-3,503,703),'#ffffff');dx,dy=250,240
    cy=575;X0,X1,X2=(68,154,224) if G else (66,150,218);items=[(COVER.difference(window(180)).difference(disc(HOLE)),dx,dy),(disc(CAP),X0,cy),(disc(SPACER),X1,cy),(disc(SPACER),X2,cy)]
    face(S,dx,dy,180,3)
    S.geom(disc(CAP+3),WH,X0,cy);cap(S,X0,cy)
    for g,x,y in items:
        if mode=='die': S.geom(g,None,x,y,spot=True)
        else: S.geom(g,None,x,y,line='#ffffff' if g is items[0][0] else INK,lw=.3)
    for x in(X1,X2): S.text('Afstand',x,cy+1.8,5,INK,'U4')
    if mode=='hand':
        TX=274 if G else 268
        S.text('Sådan samler du den',TX,522,8.4,INK,'U7','start')
        for i,(n,l) in enumerate((('1','Klip den blå skive, vinduet og hullet ud.'),('','Følg de tynde streger.'),('2',('Klip den runde midte og de to' if G else 'Klip æblet og de to')+' afstandsskiver ud.'),('3','Lim afstandsskiverne oven på hinanden,'),('','midt i cirklen på plakaten.'),('4','Læg den blå skive ned over dem. Uden lim!'),('5',('Lim midten' if G else 'Lim æblet')+' fast på afstandsskiverne.'),('6','Lad limen tørre. Drej.'))):
            if n: S.text(n,TX,536+i*9.4,5.6,INK,'U7','start')
            S.text(l,TX+9,536+i*9.4,5.6,INK,'U4','start')
        S.geom(box(24,650,124,650.4),INK);S.geom(box(24,648,24.4,652.4),INK);S.geom(box(123.6,648,124,652.4),INK);S.text('Målestok: stregen skal være 100 mm',24,660,5,INK,'U4','start')
if __name__=='__main__':
    P=layout()
    for rgb in(False,True):
        x=OUT+('_' if rgb else '')
        S=Sheet(x+'1-plakat'+TAG+'_50x70_3mm-bleed.pdf',rgb);poster(S);S.done('Hvad er i sæson? Plakat')
        S=Sheet(x+'2-drejeskive_klip-selv'+TAG+'_50x70_3mm-bleed.pdf',rgb);parts(S,'hand');S.done('Hvad er i sæson? Drejeskive')
        if not rgb: S=Sheet(x+'2-drejeskive_CutContour'+TAG+'_50x70_3mm-bleed.pdf');parts(S,'die');S.done('Hvad er i sæson? Drejeskive, CutContour')
    for q in LONG:
        S=Sheet(OUT+f'_samlet-{q}.pdf',True,0);poster(S,False)
        for k in range(5): S.alpha=.04;S.geom(COVER.difference(window(SEC[q])).buffer(.5*k),INK,CX+.6,CY+1.2)
        S.alpha=1;face(S,CX,CY,SEC[q]);cap(S,CX,CY);S.done(q)
    if G: print({z:(len(o),'smallest',round(min(sqrt((q[4] and unary_union([g for g,_ in q[4]]).envelope.area)) for q in o),1)) for z,o in P.items()})
    print('max ink %',max(sum(v) for v in used.values()));print({h:v for h,v in used.items() if sum(v)>280})
