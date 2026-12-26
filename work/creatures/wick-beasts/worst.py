w={}
for l in open('cost.txt'):
    a=l.split()
    if len(a)>2 and a[1].isdigit():
        if int(a[1])>w.get(a[0],(0,))[0]: w[a[0]]=(int(a[1]),l.strip())
    else: print(l,end='')
for k in w: print(w[k][1])
