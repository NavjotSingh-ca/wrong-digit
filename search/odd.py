"""Finds places where the same table was written in two ways that differ by a slip of the hand."""
import json,sys,numpy as np
from collections import defaultdict
seqs=[];meta={};pk=defaultdict(set)
for l in open(sys.argv[1]):
    k,n,v,fs=json.loads(l)
    for x in fs:
        pk[x[1]].add((k,n))
        if len(x)>3: meta[x[1]]=(k,n,v,x[0]); seqs.append((x[1],x[3],x[4]))
tok={};T=[]
def tid(s):
    i=tok.get(s)
    if i is None: i=tok[s]=len(T); T.append(s)
    return i
ks=[];ms=[];sq=[];ps=[]
M=np.uint64(0x9E3779B97F4A7C15)
def h(a,b,c): 
    with np.errstate(over='ignore'): return ((a.astype(np.uint64)*M)^(b.astype(np.uint64)+np.uint64(c)))*np.uint64(0xC2B2AE3D27D4EB4F)
def dec(s):
    if s[0]=='x': return False
    a,e=s.split('e'); return len(a)>=8 and int(e)<len(a)
DEC=[]
def tid2(s):
    i=tid(s)
    if i==len(DEC): DEC.append(dec(s))
    return i
S2=[]
for si,(hh,s,L) in enumerate(seqs):
    q=[i for i in range(len(s)) if dec(s[i])]
    S2.append((hh,[s[i] for i in q],[L[i] for i in q]))
seqs=[x for x in S2 if 3<=len(x[1])<=20000]
for si,(hh,s,L) in enumerate(seqs):
    a=np.array([tid2(x) for x in s],dtype=np.int64); n=len(a)
    if n<3: continue
    p=np.arange(n)
    for key,mid,pos in((h(a[:-2],a[2:],1),a[1:-1],p[1:-1]),(h(a[:-2],a[1:-1],2),a[2:],p[2:]),(h(a[1:-1],a[2:],3),a[:-2],p[:-2])):
        ks.append(key);ms.append(mid);sq.append(np.full(len(key),si));ps.append(pos)
ks=np.concatenate(ks);ms=np.concatenate(ms).astype(np.int32);sq=np.concatenate(sq).astype(np.int32);ps=np.concatenate(ps).astype(np.int32)
o=np.lexsort((ms,ks));ks=ks[o];ms=ms[o];sq=sq[o];ps=ps[o]
diff=np.flatnonzero((ks[1:]==ks[:-1])&(ms[1:]!=ms[:-1]))
# the same file never argues with itself here: keep spots seen in more than one file
starts=np.flatnonzero(np.r_[True,ks[1:]!=ks[:-1]]);g=np.unique(np.searchsorted(starts,diff,'right')-1)
ends=np.r_[starts[1:],len(ks)]
print('files with new numbers',len(seqs),'different numbers',len(T),'places',len(ks)//3,'spots with two readings',len(g),file=sys.stderr)
def osa(a,b,lim=2):
    if abs(len(a)-len(b))>lim: return 9
    p2=None;p=list(range(len(b)+1))
    for i in range(1,len(a)+1):
        c=[i]+[0]*len(b)
        for j in range(1,len(b)+1):
            c[j]=min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]!=b[j-1]))
            if i>1 and j>1 and a[i-1]==b[j-2] and a[i-2]==b[j-1]: c[j]=min(c[j],p2[j-2]+1)
        if min(c)>lim: return 9
        p2,p=p,c
    return p[-1]
def slip(x,y):
    """a slip: the same number but for one or two digits, and not just written with fewer digits"""
    if x[0]=='x' or y[0]=='x':
        if x[0]!=y[0] or min(len(x),len(y))<7: return 0
        return osa(x,y,2) if osa(x,y,2)<3 else 0
    a,ea=x.split('e');b,eb=y.split('e')
    if a==b: return 0 if ea==eb else 5  # only the power of ten differs
    if ea!=eb: return 0
    s,l=(a,b) if len(a)<=len(b) else (b,a)
    n=len(s); k=0
    while k<n and s[k]==l[k]: k+=1
    if k>=n-1: return 0  # shorter or rounded last digit
    if abs(int(s)-int(l[:n]))<=12: return 0  # rounding, also with carry
    m=min(n,17)
    if abs(int(s[:m])-int(l[:m].ljust(m,'0')))<=20 and k>=14: return 0
    if min(k,17)<3: 
        d=osa(s,l[:n] if len(l)-n>2 else l)
        return d if d<=1 and n>=9 else 0
    d=min(osa(s,l),osa(s,l[:n]))
    return d if d<=2 else 0
F={}
for i in g:
    a,b=starts[i],ends[i]
    if b-a>4000: continue
    if sq[a:b].min()==sq[a:b].max() and b-a>2: continue
    r=defaultdict(list)
    for j in range(a,b): r[ms[j]].append(j)
    if len(r)>60: continue
    items=list(r)
    for x in range(len(items)):
        for y in range(x+1,len(items)):
            u,v=T[items[x]],T[items[y]];d=slip(u,v)
            if d:
                key=tuple(sorted((u,v)));e=F.setdefault(key,{u:{},v:{},'d':d,'ctx':0});e['ctx']+=1
                for w,q in((u,items[x]),(v,items[y])):
                    for j in r[q]:
                        S=seqs[sq[j]]; e[w][S[0]]=(S[2][ps[j]],int(ps[j]),len(S[1]))
sid={x[0]:x[1] for x in seqs}
def run(A,i,B,j):
    """how many long decimals around the spot are the same in both"""
    n=0;seen=set()
    for st in(-1,1):
        x,y,miss=i+st,j+st,0
        while 0<=x<len(A) and 0<=y<len(B) and abs(x-i)<40:
            if A[x]==B[y]:
                if A[x] not in seen: n+=1; seen.add(A[x])
            else:
                miss+=1
                if miss>1: break
            x+=st;y+=st
    return n
out=[]
for (u,v),e in F.items():
    best=0;bp=None
    for hu in list(e[u])[:25]:
        for hv in list(e[v])[:25]:
            r=run(sid[hu],e[u][hu][1],sid[hv],e[v][hv][1])
            if r>best: best=r;bp=(hu,hv)
    if best<3: continue
    side=[]
    for w,hb in((u,bp[0]),(v,bp[1])):
        P=set()
        for hh in e[w]: P|=pk[hh]
        side.append((w,len(P),sorted(P)[:12],[(meta[hh][0]+':'+meta[hh][1]+'@'+meta[hh][2],meta[hh][3],*e[w][hh]) for hh in [hb]+[x for x in e[w] if x!=hb][:5]]))
    side.sort(key=lambda s:-s[1]); out.append((best,e['d'],side))
out.sort(key=lambda o:(-o[0],-o[2][0][1]))
json.dump(out,open(sys.argv[2],'w')); print(len(out),'pairs',file=sys.stderr)
