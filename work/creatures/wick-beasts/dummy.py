from lab import *
g=lab(1,60,80); g.put(0,K['straw_dummy'],84,48,160,0); g.step(3); print('spawn',[g.p.memory[0xDD00+i] for i in range(5)])
def run(n):
    o=[]
    for i in range(n):
        g.step(1); o.append((g.p.memory[0xDD02],g.a(0,'dir'),g.a(0,'y'),g.a(0,'hits')))
    c=[]
    for x in o:
        if not c or c[-1][0]!=x[:2]: c.append([x[:2],0])
        c[-1][1]+=1
    print(c, 'top',min(x[2] for x in o),'end',o[-1]); 
wx=g.wax(); gl=g.r('glow')
g.press("b",n=3); run(90); g.w("px",80); g.step(2); g.hold('up'); g.step(2); g.hold('up','b'); g.step(3); g.hold(); run(120); print('wax',g.wax()-wx,'glow',g.r('glow')-gl)
