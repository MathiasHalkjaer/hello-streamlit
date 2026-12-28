"""Checks the vegetable layout: seasons against the source poster, nothing overlapping, everything inside its field."""
import sys;sys.argv=['x','groent']
from build import *
SRC={'W':'Ananas Appelsin Citron Grapefrugt Kiwi Lime Mandarin Pære Æble Grønkål Gulerod Jordskokker Kartoffel Løg Pastinak Porre Rosenkål Rødbede Rødkål',
'F':'Appelsin Citron Grapefrugt Lime Mango Passionsfrugt Rabarber Æble Agurk Asparges Gulerod Salat Kartoffel Løg Pastinak Peberfrugt Porre Radiser Rødbede Spinat Tomat',
'S':'Abrikos Blomme Blåbær Brombær Fersken Hindbær Hyben Jordbær Kirsebær Rabarber Ribs Solbær Stikkelsbær Tyttebær Vandmelon Vindrue Æble Agurk Asparges Aubergine Blomkål Broccoli Gulerod Salat Kartoffel Løg Majs Peberfrugt Porre Radiser Spinat Squash Tomat Ærter',
'E':'Blomme Blåbær Brombær Hyben Hyldebær Pære Tranebær Tyttebær Vandmelon Vindrue Æble Agurk Aubergine Blomkål Broccoli Salat Grønkål Gulerod Græskar Jordskokker Kartoffel Løg Majs Pastinak Peberfrugt Porre Radiser Rosenkål Rødbede Rødkål Spinat Squash Tomat'}
P=layout();bad=0
for q,l in SRC.items():
    v=sorted([o[0] for z in Y.TRI[q] for o in P[z]]+[o[0] for o in P['HUB']]);ok=v==sorted(l.split());bad+=not ok;print(q,len(v),'seasons match source, each once:',ok)
def tb(n,x,y,z): w=shape(n,'U4',z)[1]/2;return box(x-w,y-z*.75,x+w,y+z*.22)
for z,o in P.items():
    zz=4.2 if z=='HUB' else LZ;I=[AF.translate(unary_union([g.buffer(0) for g,_ in q[4]]),q[1],q[2]) for q in o];X=[tb(q[0],q[1],q[2]+q[6],zz) for q in o]
    reg=disc(CAP-2) if z=='HUB' else window(SEC[z]).intersection(sector(50,191.5,SEC[z]-22.5,SEC[z]+22.5))
    a=min(I[i].distance(I[j]) for i in range(len(o)) for j in range(i));b=min(X[i].distance(g) for i in range(len(o)) for j in range(len(o)) if i!=j for g in(X[j],I[j]))
    inside=all(reg.contains(g) for g in I+X);bad+=not inside or a<.8 or b<.8
    print(z,len(o),'art gap %.1f, label gap %.1f, inside field: %s, smallest %.0f mm'%(a,b,inside,min(max(g.bounds[2]-g.bounds[0],g.bounds[3]-g.bounds[1]) for g in I)))
print('PROBLEMS' if bad else 'ALL OK')
