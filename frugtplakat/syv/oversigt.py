from PIL import Image
import glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/out')
f=sorted(glob.glob('[1-7]-*.png'));o=Image.new('RGB',(4*600+5*40,2*840+3*40),'#dcdcda')
P=[(0,0),(1,0),(2,0),(3,0),(0,1),None,(3,1)]
for p,q in zip(f,P):
    im=Image.open(p).convert('RGB')
    if q: o.paste(im.resize((600,840),3),(40+q[0]*640,40+q[1]*880))
    else: im=im.resize((1240,709),3);o.paste(im,(680,920+65))
o.save('0-oversigt.png')
