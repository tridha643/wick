import re,sys
from PIL import Image,ImageDraw
t=open('rom/knight_creatures.blood').read()
C={m[1]:[ [int(c) if c!='.' else 0 for c in l.strip()] for l in m[2].strip().splitlines()] for m in re.finditer(r'const (\w+): str = """\n(.*?)"""',t,re.S)}
P=[(255,255,255),(230,150,60),(140,80,40),(20,20,30)]
names=[]
for n in C:
    b=re.sub(r'_(MOVE|WIND|ATTACK|TIRED|OPEN|HIT|DEAD|SPECIAL|[A-Z]+)?_?\d*$','',n)
    if b not in names:names.append(b)
rows={}
for n in C:
    b=next(x for x in sorted(names,key=len,reverse=True) if n.startswith(x)); rows.setdefault(b,[]).append(n)
print({k:[x[len(k):] for x in v] for k,v in rows.items()})
sel=sys.argv[2:] or list(rows)
z=3; im=Image.new('RGB',(13*18*z+90,len(sel)*36*z),(120,160,120)); d=ImageDraw.Draw(im)
for r,k in enumerate(sel):
    d.text((2,r*36*z+20),k,fill=(0,0,0))
    for c,n in enumerate(rows[k][:13]):
        g=C[n]
        for y,l in enumerate(g):
            for x,v in enumerate(l):
                if v:
                    X=90+c*18*z+x*z; Y=r*36*z+(33-len(g)+y)*z
                    d.rectangle((X,Y,X+z-1,Y+z-1),fill=P[v])
im.save(sys.argv[1])
