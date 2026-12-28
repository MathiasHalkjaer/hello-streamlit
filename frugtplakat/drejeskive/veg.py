"""Vegetables, same flat style and helpers as the fruit in natur.py. Lists of (geometry, colour), millimetres."""
from math import *
import natur as N
from natur import *
VIO='#7b3f77';DVIO='#54264f';WHITE='#fffdf6';TANL='#d9b27a';DTAN='#c29558';MID='#6b9a4e';LIME='#b9cf7a';BEET='#8a2146';HOT='#d94467'
def wavy(r,n,d,x=0,y=0,k=1,o=0): return Polygon([(x+(r+d*sin(radians(a*n+o)))*cos(radians(a))*k,y+(r+d*sin(radians(a*n+o)))*sin(radians(a))) for a in range(0,360,2)])
def cut(L,g): return [(a.intersection(g),c) for a,c in L if a.intersects(g)]
def frond(l,w,a,x,y,c,n=5): # feathery top
    s=[(line([(0,0),(0,-l)],1.5),c)]
    for i in range(1,n+1):
        for q in(-1,1): s+=[(mv(rot(ell(w*.2,w*(.62-.06*i)),q*42),q*w*.32,-l*(.3+.7*i/n)+2),c)]
    return T(s+[(ell(w*.22,w*.4,0,-l-1),c)],x,y,a)
def root(h,body,sh,ring,rings):
    b=sym(h);return [(b,body),(shade(b,5,1),sh)]+[(line([(x,y),(x+l*.5,y+1.1),(x+l,y)],1.1).intersection(b),ring) for x,y,l in rings]
def gulerod():
    s=[]
    for a,l,c in((-24,34,LEAF),(24,34,LEAF),(0,42,GREEN)): s+=frond(l,15,a,a*.1,-40,c)
    return T(s+root([(0,-43),(9,-42),(14,-34),(11,-6),(5,26),(0,50)],ORA,DORA,DORA,[(-13,-27,10),(-3,-15,9),(-11,-3,8),(-1,8,6),(-6,20,6)]),a=20)
def pastinak():
    s=[]
    for a,l,c in((-20,20,MID),(18,22,LEAF)): s+=[(line([(0,-36),pol(l+38,a*.55)],3.2),SAGE)]+T(leaf(20,10,0,0,0,(LEAF,MID)),*pol(l+35,a*.56),a)
    return T(s+root([(0,-36),(12,-38),(19,-30),(14,-8),(6,24),(0,52)],'#efdcae','#dcc186','#c9a968',[(-17,-22,12),(-1,-13,11),(-13,-2,8),(0,9,6),(-7,22,6)]),a=-18)
def kartoffel():
    a=blob([(-26,2),(-16,-15),(6,-17),(25,-8),(27,8),(10,17),(-14,16)]);b=blob([(-19,1),(-9,-13),(9,-12),(19,0),(12,13),(-7,13)])
    d=lambda ps:[(mv(rot(ell(1.7,.8),r),x,y),'#a57a42') for x,y,r in ps]
    return T([(a,TANL),(shade(a,4,6),DTAN)]+d([(-12,-5,20),(3,-9,-20),(12,1,10),(-3,5,0),(-17,5,-30)]),-8,-7,-14)+[(mv(b.buffer(1.6),17,13),WHITE)]*0+T([(b,'#e6c48e'),(shade(b,4,5),TANL)]+d([(-7,-3,20),(5,-5,-20),(4,5,10)]),19,14,12)
def loeg(c='#d08a3e',d='#b26c2a',l='#8f4f1e'):
    b=sym([(0,-34),(3,-29),(6,-21),(24,-9),(29,7),(19,23),(5,28),(0,28)])
    s=[(line([(q,27),(q*1.9,34)],.9),BROWN) for q in(-4,-1.5,1.5,4)]+[(b,c),(shade(b,8,3),d)]
    for k in(-19,-10,0,10,19): s.append((line([(k*.1,-25),(k*.75,-12),(k,5),(k*.65,19),(k*.12,27)],1).intersection(b),l))
    return s
def porre():
    st=Polygon([(-7,-6),(7,-6),(7.6,52),(-7.6,52)]).buffer(-1).buffer(1);s=[(line([(q,52),(q*1.6,60)],.8),TANL) for q in(-5,-2.5,0,2.5,5)]
    for a,l,c in((-30,54,LEAF),(30,54,LEAF),(-14,66,GREEN),(15,64,GREEN),(0,70,MID)):
        s.append((mv(rot(sym([(0,-l),(5.5,-l*.72),(6.5,-l*.3),(5,0),(0,3)]),a),a*.08,-2),c))
    g=Polygon([(-7.4,-8),(7.4,-8),(7.2,14),(0,20),(-7.2,14)])
    return T(s+[(st,WHITE),(shade(st,3.5,0),PALE),(g,MID),(g.intersection(box(2.6,-30,20,40)),LEAF)]+[(line([(q,16),(q,48)],.7),SAGE) for q in(-3,1.5)],a=24)
def asparges1(h,c,d):
    b=blob([(-4.6,h),(-4.8,0),(-5.4,-20),(-3.4,-34),(0,-42),(3.4,-34),(5.4,-20),(4.8,0),(4.6,h)]);s=[(b,c)]
    for y,q in((-31,0),(-25,-1),(-25,1),(-17,0),(-3,-1),(12,1),(25,-1)): s.append((mv(Polygon([(0,-6.5),(3,-.5),(0,3),(-3,-.5)]).buffer(.4),q*2.1,y).intersection(b),d))
    return s
def asparges():
    s=T(asparges1(48,MID,GREEN),-12,3,-7)+T(asparges1(46,MID,GREEN),12,3,7)+T(asparges1(48,'#8fb35c',GREEN),0,-3)
    return T(s+[(box(-17,20,17,27).buffer(1),HOT),(box(-17,20,17,22).buffer(.8),'#b5344b')],a=28)
def aerter():
    o=blob([(-52,-2),(-30,-15),(0,-19),(30,-15),(52,-2),(28,14),(0,18),(-28,14)]);i=blob([(-46,-2),(-26,-9),(0,-12),(26,-9),(46,-2),(26,7),(0,10),(-26,7)])
    s=[(line([(50,-2),(60,-9)],2.6),GREEN),(o,LEAF),(shade(o,1,5),GREEN),(i,GREEN)]
    for x,r in((-31,6),(-18,7.6),(-2,8.4),(14.5,7.8),(29,6.4)): b=circ(r,x,-1);s+=[(b,LIME),(shade(b,2,2),'#94b356')]
    return T(s+leaf(14,7,-30,-52,-5),a=-22)
def majs():
    b=sym([(0,-52),(9,-47),(15,-28),(17,0),(15,28),(0,42)]);s=[(b,DLEM)]
    for r in range(-9,8):
        for q in range(-3,4):
            k=cos(asin(min(1,abs(q)/3.6)));g=mv(ell(2.9*max(.55,k),3),16.5*sin(q/3.6*1.45),r*5.7+(2.8 if q%2 else 0)).intersection(b.buffer(-.8))
            if g.area>3: s.append((g,LEM))
    L=sym([(0,-34),(9,-14),(11,14),(5,38),(0,44)])
    for a,x,c,d in((-17,-13,LEAF,GREEN),(17,13,MID,LEAF)):
        g=mv(rot(L,a),x,14);s+=[(g,c),(line([(x*.45,50),(x*1.1,20),(x*1.65,-12)],1.1).intersection(g),d)]
    return T(s+[(box(-3.4,50,3.4,62).buffer(1),MID)],a=20)
def floret(pts,c,sh,dot,rs):
    s=[];U=unary_union([circ(r,x,y) for x,y,r in pts]);s=[(U,c),(shade(U,5,5),sh)]
    import random;R=random.Random(rs);pl=[]
    for _ in range(4000):
        x,y=R.uniform(-45,45),R.uniform(-45,30)
        if U.buffer(-3).contains(Point(x,y)) and all((x-a)**2+(y-b)**2>49 for a,b in pl): pl.append((x,y))
    return s+[(circ(1.2,*p),dot) for p in pl]
def broccoli():
    st=[(Polygon([(-9,44),(-8,14),(-26,-2),(26,-2),(8,14),(9,44)]).buffer(-2).buffer(2),SAGE),(Polygon([(2,44),(2,12),(12,0),(26,-2),(8,14),(9,44)]),'#8fa86a')]
    return st+[(line([(-3,40),(-3,18)],1),MID)]+floret([(-27,-6,13),(-19,-22,14),(0,-30,16),(20,-22,14),(27,-6,13),(0,-10,16),(-13,-4,12),(13,-4,12)],LEAF,GREEN,SAGE,3)
def blomkaal():
    s=[]
    for a in(-128,128,-96,96,-62,62): x,y=pol(6,a);s+=[(g,c) for g,c in T(leaf(41,25,0,0,0,(LEAF,MID)),x,y+4,a*.72)]
    s+=floret([(-23,-3,15),(-16,-21,15),(5,-27,16),(23,-13,15),(21,6,14),(0,-4,20),(-10,10,14),(8,11,13)],CREAM,'#ecd9ad','#d8bf88',5)
    for a,x in((-34,-15),(34,15),(0,0)): s+=T(leaf(31,20,0,0,0,(GREEN,LEAF)),x,35,a)
    return s
def capsule(p,w,c,d): b=line(p,w);return b,[(b,c),(shade(b,2,6),d)]
def squash():
    b,s=capsule([(-50,8),(-20,0),(15,-1),(48,7)],25,LEAF,GREEN)
    s=[(line([(52,8),(68,8)],7),MID),(Polygon([(55,-1),(62,2),(62,14),(55,18)]).buffer(1),MID)]+s
    for x,y,l in((-46,2,9),(-30,-3,12),(-34,8,8),(-10,-6,10),(-14,4,13),(8,-7,9),(12,3,11),(30,-3,10),(34,7,7)): s.append((line([(x,y),(x+l,y-.6)],1.5).intersection(b),LIME))
    return T(s,a=-26)
def agurk():
    b,s=capsule([(-46,-8),(-10,-13),(26,-10)],24,GREEN,'#183a2c')
    for x,y in((-46,-14),(-38,-5),(-28,-16),(-20,-7),(-9,-18),(-2,-9),(8,-16)): s.append((circ(1.2,x,y),SAGE))
    for x,y in((24,2),(40,14)):
        s+=[(circ(17.5,x,y),GREEN),(circ(15.4,x,y),PALE),(circ(10.5,x,y),LIME)]+[(mv(rot(tear(4.8,2.2),a+180),x+6.3*sin(radians(a)),y-6.3*cos(radians(a))),WHITE) for a in range(0,360,45)]
    return T(s,a=-8)
def aubergine():
    b=blob([(0,-34),(11,-29),(16,-8),(27,18),(20,42),(0,50),(-20,42),(-27,18),(-16,-8),(-11,-29)])
    cap=unary_union([mv(rot(sym([(0,-24),(6,-14),(6,0),(0,4)]),a),0,-34) for a in(180,140,-140,105,-105)])
    return T([(b,DVIO),(shade(b,-6,1),VIO),(cap,LEAF),(line([(0,-34),(1,-46),(5,-52)],5.4),GREEN)],a=24)
def graeskar():
    s=[]
    for x,w in((-27,15),(27,15),(-15,18),(15,18),(0,16)):
        b=ell(w,30-abs(x)*.16,x,2);s+=[(b,'#e2622b' if abs(x)!=15 else '#ea7836')]
    for x in(-27,27): s.append((shade(ell(15,25.7,x,2),3*copysign(1,x),4),'#c94f20'))
    return s+[(Polygon([(-6,-24),(6,-24),(3.5,-34),(8,-41),(1,-43),(-4,-35)]).buffer(1),MOSS)]
def tomat():
    b=blob([(0,-25),(17,-27),(33,-10),(29,16),(0,29),(-29,16),(-33,-10),(-17,-27)]);s=[(b,'#dd4030'),(shade(b,8,6),RED)]
    for a in(0,72,144,216,288): s.append((mv(rot(sym([(0,-19),(3.6,-9),(2.4,0),(0,2)]),a+90),0,0),GREEN))
    s=s[:2]+[(AF.translate(AF.scale(g,1,.55,origin=(0,0)),0,-21),c) for g,c in s[2:]]
    return s+[(line([(0,-21),(1,-29),(5,-34)],3.2),LEAF)]
def peber():
    b=blob([(0,-24),(12,-30),(28,-23),(31,-2),(23,26),(12,33),(0,28),(-12,33),(-23,26),(-31,-2),(-28,-23),(-12,-30)])
    return [(b,SAF),(shade(b,8,4),'#e59624'),(line([(-9,-20),(-12,0),(-6,25)],1.4),'#d98a1e'),(line([(9,-20),(12,0),(6,25)],1.4),'#d98a1e'),
      (blob([(-12,-25),(0,-30),(12,-25),(5,-19),(0,-22),(-5,-19)]),LEAF),(line([(0,-26),(-1,-36),(5,-44)],5.4),GREEN)]
def salat():
    s=[]
    for r,n,d,x,y,c in((36,9,2.4,0,0,LEAF),(31,8,2.4,-1,3,MID),(25.5,8,2,1,5,'#93b85a'),(19,7,1.8,0,7,LIME),(12,6,1.5,-1,8,PALE)): s.append((wavy(r,n,d,x,y,1.08,r*11),c))
    for a in(-70,-38,38,70): s.append((line([(a*.03,30),(a*.2,4),pol(30,a)],1).intersection(s[0][0]),SAGE))
    return s+[(line([(0,32),(0,10),(0,-28)],1.4),SAGE),]
def radise1():
    s=[]
    for a,l in((-26,30),(24,30),(0,36)): s+=[(line([(0,-14),pol(l,a)],2),SAGE)]+T(leaf(29,14,0,0,0,(GREEN,LEAF)),*pol(l-3,a),a)
    b=sym([(0,-15),(9,-14),(15,-3),(11,10),(3,17),(0,31)]);return s+[(b,HOT),(shade(b,4,1),'#b5344b'),(b.intersection(box(-30,14,30,60)),WHITE)]
def radiser(): return T(radise1(),-15,4,-14)+T(radise1(),17,0,14)
def spinat():
    s=[]
    for a,l,c,d in((-46,50,LEAF,GREEN),(46,50,LEAF,GREEN),(-17,60,GREEN,LEAF),(17,58,GREEN,LEAF)):
        g=mv(sym([(0,-24),(10,-15),(16,2),(12,15),(4,20),(0,20)]),0,-l+20)
        t=[(line([(0,14),(0,-l+42)],3),LIME),(g,c),(line([(0,-l+42),(0,-l+4)],1.5),LIME)]+[(line([(0,-l+y),(q*9,-l+y-7)],1),LIME) for y in(32,22) for q in(-1,1)]
        s+=T(t,0,20,a)
    return s
def groenkaal():
    b=wavy(1,1,0);pts=[]
    for a in range(0,360,2):
        q=radians(a);f=1+.075*sin(q*17)+.03*sin(q*31);pts.append((28*f*sin(q)*(1-.16*cos(q)),-39*f*cos(q)-8))
    b=Polygon(pts).buffer(0);i=AF.scale(b,.72,.76,origin=(0,-4))
    s=[(b,GREEN),(i,'#356a4d'),(line([(0,52),(0,10),(0,-36)],4.2),SAGE)]
    for y,l in((14,17),(0,20),(-14,17),(-26,11)):
        for q in(-1,1): s.append((line([(0,y),(q*l*.6,y-7),(q*l,y-14)],1.7),SAGE))
    return T(s,a=16)
def rosen1():
    b=circ(17);return [(b,MID),(shade(b,5,4),LEAF),(b.intersection(circ(18,-13,-6)),'#8fb35c'),(line([(4,-16),(5,-2),(-3,16)],1.1).intersection(b),PALE),(line([(4,-6),(14,-9)],.9).intersection(b),PALE),(line([(4,3),(13,4)],.9).intersection(b),PALE),(box(-4,14,4,20).buffer(.8),PALE)]
def rosenkaal(): return T(rosen1(),-17,9,-14)+T(rosen1(),18,10,12)+T(rosen1(),1,-18,0)
def roedkaal():
    b=blob([(0,-37),(24,-31),(38,-8),(34,18),(14,33),(-14,33),(-34,18),(-38,-8),(-24,-31)]);s=[(b,DVIO),(b.buffer(-3),WHITE),(b.buffer(-4.6),VIO)]
    for k in(30,23,16.5,10):
        for q in(-1,1):
            s.append((line([(q*2.5,24-k*.12),(q*k*.62,14),(q*k*.95,-3),(q*k*.7,-k*.72-2),(q*k*.1,-k*.86-1)],1.9),'#f3dfee'))
    return s+[(Polygon([(-7,31),(-3,2),(3,2),(7,31)]).buffer(1.4),WHITE)]
def jordskok():
    b=unary_union([line([(-22,8),(0,0),(22,-6)],23),circ(9,-26,-3),circ(8,-7,-13),circ(8.5,13,11),circ(8,27,-15),circ(7,-12,16)]).buffer(-4).buffer(8).buffer(-4)
    s=[(b,'#cfa184'),(shade(b,4,6),'#b5836a')]
    for x,y,r in((-24,3,60),(-9,-7,-10),(2,6,10),(16,-8,70),(25,-2,80),(12,11,0)): s.append((line([(x-3.4*cos(radians(r)),y-3.4*sin(radians(r))),(x,y+.8),(x+3.4*cos(radians(r)),y+3.4*sin(radians(r)))],1.1),'#8d5d49'))
    return s
def roedbede():
    s=[]
    for a,l,c,d in((-27,38,LEAF,GREEN),(27,38,LEAF,GREEN),(0,46,GREEN,LEAF)):
        g=mv(sym([(0,-20),(8,-12),(11,2),(6,13),(0,15)]),0,-l-8);s+=T([(line([(0,-14),(0,-l)],3),HOT),(g,c),(line([(0,-l),(0,-l-20)],1.5),HOT)]+[(line([(0,-l-y),(q*6,-l-y-5)],1),HOT) for y in(1,8) for q in(-1,1)],0,0,a)
    b=sym([(0,-20),(12,-20),(25,-7),(24,9),(11,23),(3,31),(0,46)]);return s+[(b,BEET),(shade(b,7,3),WINE),(line([(-15,3),(-8,6),(0,6)],1),'#b04a6c'),(line([(-8,14),(0,16),(6,14)],1),'#b04a6c')]
VEG=dict(Gulerod=gulerod,Kartoffel=kartoffel,Løg=loeg,Porre=porre,Asparges=asparges,Ærter=aerter,Majs=majs,Broccoli=broccoli,Blomkål=blomkaal,Squash=squash,Aubergine=aubergine,
  Græskar=graeskar,Tomat=tomat,Agurk=agurk,Peberfrugt=peber,Salat=salat,Radiser=radiser,Spinat=spinat,Grønkål=groenkaal,Rosenkål=rosenkaal,Rødkål=roedkaal,Jordskokker=jordskok,Rødbede=roedbede,Pastinak=pastinak)
