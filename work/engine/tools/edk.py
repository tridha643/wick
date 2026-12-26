import re
class Ed:
    def __init__(s,path): s.path=path; s.t=open(path).read()
    def r(s,old,new,n=1):
        c=s.t.count(old)
        assert c==n, f'{c} of {n}: {old[:90]!r}'
        s.t=s.t.replace(old,new); return s
    def fn(s,name):
        m=re.search(r'^(?:pub |priv )?fn '+re.escape(name)+r'\(',s.t,re.M); assert m, name
        e=s.t.index('\n}\n',m.start())+3; return m.start(),e
    def within(s,name,old,new,n=1):
        a,b=s.fn(name); body=s.t[a:b]; c=body.count(old)
        assert c==n, f'{name}: {c} of {n}: {old[:90]!r}'
        s.t=s.t[:a]+body.replace(old,new)+s.t[b:]; return s
    def swap(s,name,new):
        a,b=s.fn(name); s.t=s.t[:a]+new.strip('\n')+'\n'+s.t[b:]; return s
    def save(s): open(s.path,'w').write(s.t)
