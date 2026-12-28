"""Drejeskiven, print files: poster sheet + sheet with the turning cover and the hub.
CMYK (FOGRA39), text as outlines, 3 mm bleed, TrimBox/BleedBox, spot colour CutContour.
Construction: poster | 2 x spacer glued to the poster | cover turns round the spacer | apple cap glued on top."""
import sys,os
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(os.path.dirname(D),'syv'))
import syv as Y
from hjul import *
os.chdir(D)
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
CX,CY=250,354;R=222;WIN=(51,206);HOLE,SPACER,CAP=30.5,29,42
COVER=Point(0,0).buffer(R,180)
window=lambda a:sector(*WIN,a-66.8,a+66.8,180).buffer(-4).buffer(4,32)
disc=lambda r:Point(0,0).buffer(r,90)
def best(s,a):
    many=len(MEM[s])>5
    return max((pack(sector(54,190,a-22.5,a+22.5).buffer(-3.6),MEM[s],.70,5,i,gap=1.9,pw=.35 if many else .5,kmax=5) for i in range(16 if many else 5)),key=lambda o:sum(q[5].area for q in o))
P={s:best(s,a) for s,a in SEC.items()}
def under(S,cx,cy):
    S.geom(disc(215),WH,cx,cy)
    for z,a in SEC.items():
        if len(z)==2: S.geom(sector(20,215,a-22.5,a+22.5),TI,cx,cy)
        for n,x,y,Q,L,_,ly in P[z]: S.art(L,cx+x,cy+y);S.text(n,cx+x,cy+y+ly,5,INK,'U4')
        S.arc('kun '+LONG[z].lower() if len(z)==1 else ' + '.join(LONG[c].lower() for c in z),cx,cy,192.5,a,6.8,INK,'U7')
def poster(S,guide=True):
    S.geom(box(-3,-3,503,703),BG);S.text('Hvad er i sæson?',250,66,35,INK,'U7')
    under(S,CX,CY)
    S.geom(disc(CAP-1),WH,CX,CY)
    if guide:
        S.geom(disc(SPACER),None,CX,CY,line=INK,lw=.25);S.text('Lim afstands-',CX,CY-1,5,INK,'U4');S.text('skiverne her',CX,CY+6,5,INK,'U4')
    for q in LONG: S.arc(LONG[q],CX,CY,228.5,SEC[q],12,INK,'U7')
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
    S.geom(disc(CAP+bleed),WH,x,y);L,U=scaled('Æble',.62);S.art(L,x,y-3);S.text('Æble',x,y+35,5,INK,'U4')
def parts(S,mode):
    """mode hand = thin line to cut along by hand, die = CutContour for a print shop"""
    S.geom(box(-3,-3,503,703),'#ffffff');dx,dy=250,240
    cy=575;items=[(COVER.difference(window(180)).difference(disc(HOLE)),dx,dy),(disc(CAP),66,cy),(disc(SPACER),150,cy),(disc(SPACER),218,cy)]
    face(S,dx,dy,180,3)
    S.geom(disc(CAP+3),WH,66,cy);cap(S,66,cy)
    for g,x,y in items:
        if mode=='die': S.geom(g,None,x,y,spot=True)
        else: S.geom(g,None,x,y,line='#ffffff' if g is items[0][0] else INK,lw=.3)
    for x in(150,218): S.text('Afstand',x,cy+1.8,5,INK,'U4')
    if mode=='hand':
        S.text('Sådan samler du den',268,522,8.4,INK,'U7','start')
        for i,(n,l) in enumerate((('1','Klip den blå skive, vinduet og hullet ud.'),('','Følg de tynde streger.'),('2','Klip æblet og de to afstandsskiver ud.'),('3','Lim afstandsskiverne oven på hinanden,'),('','midt i cirklen på plakaten.'),('4','Læg den blå skive ned over dem. Uden lim!'),('5','Lim æblet fast på afstandsskiverne.'),('6','Lad limen tørre. Drej.'))):
            if n: S.text(n,268,536+i*9.4,5.6,INK,'U7','start')
            S.text(l,277,536+i*9.4,5.6,INK,'U4','start')
        S.geom(box(24,650,124,650.4),INK);S.geom(box(24,648,24.4,652.4),INK);S.geom(box(123.6,648,124,652.4),INK);S.text('Målestok: stregen skal være 100 mm',24,660,5,INK,'U4','start')
if __name__=='__main__':
    for rgb in(False,True):
        x='out/_' if rgb else 'out/'
        S=Sheet(x+'1-plakat_50x70_3mm-bleed.pdf',rgb);poster(S);S.done('Hvad er i sæson? Plakat')
        S=Sheet(x+'2-drejeskive_klip-selv_50x70_3mm-bleed.pdf',rgb);parts(S,'hand');S.done('Hvad er i sæson? Drejeskive')
        if not rgb: S=Sheet(x+'2-drejeskive_CutContour_50x70_3mm-bleed.pdf');parts(S,'die');S.done('Hvad er i sæson? Drejeskive, CutContour')
    for q in LONG:
        S=Sheet(f'out/_samlet-{q}.pdf',True,0);poster(S,False)
        for k in range(5): S.alpha=.04;S.geom(COVER.difference(window(SEC[q])).buffer(.5*k),INK,CX+.6,CY+1.2)
        S.alpha=1;face(S,CX,CY,SEC[q]);cap(S,CX,CY);S.done(q)
    print('max ink %',max(sum(v) for v in used.values()));print({h:v for h,v in used.items() if sum(v)>280})
