from bugs import *
def sol(k,p):
    q=frame(k,p); m=np.zeros((32,34),bool); m[32-q.h:,9+q.dx:25+q.dx]=q.a>0; return m
def ch(a,b): return int(100*(a!=b).sum()/(a|b).sum())
for k in KINDS:
    m1,m2,w,h,t=[sol(k,p) for p in ('move_1','move_2','wind_2','hit_1','tired')]
    print(k,'walk-wind',ch(m1,w),ch(m2,w),'wind-hit',ch(w,h),'walk-hit',min(ch(m1,h),ch(m2,h)),'tough',ch(m1,sol(k.upper(),'move_1')) if k.islower() else '')
