import sys;  DS=[int(a) for a in sys.argv[2:]]; NM=sys.argv[1]; sys.argv=['x','0','99999']
exec(open('dodge.py').read().split("for n,side in")[0])
for d in DS:
    g=start(NM,abs(d),1 if d>0 else -1); out=[]; last=None
    for f in range(160):
        g.w('px',110); g.step(1); s=state(g)
        if s[0]!=last or s[0]==2 and f%4==0: out.append(f'{f}:{"CRXtB"[s[0]] if s[0]<5 else s[0]}{s[1]},{s[2]}'); last=s[0]
        if g.r('masks')<4: out.append(f'HIT@{f}'); break
        if s[0]==3: break
    print(d,'hero',g.r('px'),g.r('py'),' '.join(out))
