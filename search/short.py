"""Same table, one number different. A spot counts when three numbers before and three after are the same in two different packages."""
import json,sys,numpy as np
from collections import defaultdict
def pack(t):
    a,e=t.split('e'); e=max(-250,min(250,int(e)))+250
    return int(a[:16])*512+e
def un(v):
    v=int(v); a=str(v//512); return a.rstrip('0') or '0',v%512-250
files=[];pk=[];ids={};A=[];off=[0];off_l=[]
own=defaultdict(set)
for l in open(sys.argv[1]):
    k,n,ver,fs=json.loads(l); p=ids.setdefault((k,n,ver),len(ids))
    for x in fs:
        own[x[1]].add(p)
        if len(x)>3 and 8<=len(x[3])<=30000:
            files.append((p,x[0],x[1],len(off)-1)); A.append(np.array([pack(t) for t in x[3]],dtype=np.int64)); off_l.append(np.array(x[4],dtype=np.int32)); off.append(off[-1]+len(x[3]))
names={v:k for k,v in ids.items()}
a=np.concatenate(A); del A; ln=np.concatenate(off_l); off=np.array(off); print(len(files),'files',len(a),'numbers',file=sys.stderr)
P=[np.uint64(x) for x in(0x9E3779B97F4A7C15,0xC2B2AE3D27D4EB4F,0x165667B19E3779F9,0x27D4EB2F165667C5,0x85EBCA77C2B2AE63,0xFF51AFD7ED558CCD)]
u=a.astype(np.uint64); n=len(a); key=np.zeros(n,dtype=np.uint64)
fid=np.repeat(np.arange(len(files)),np.diff(off)).astype(np.int32)
ok=np.ones(n,bool); ok[:3]=False; ok[-3:]=False
with np.errstate(over='ignore'):
    for q,s in zip(P,(-3,-2,-1,1,2,3)):
        r=np.roll(u,-s); key=(key^(r*q))*np.uint64(0x9FB21C651E98DF25); key^=key>>np.uint64(29)
        ok&=np.roll(fid,-s)==fid
# neighbours have to be different numbers
d1=(a!=np.roll(a,1)); ok&=(np.roll(a,1)!=np.roll(a,2))&(np.roll(a,-1)!=np.roll(a,-2))&(np.roll(a,1)!=np.roll(a,-1))&(np.roll(a,2)!=np.roll(a,3))&(np.roll(a,-2)!=np.roll(a,-3))
i=np.flatnonzero(ok); o=np.lexsort((a[i],key[i])); i=i[o]; k=key[i]; m=a[i]
df=np.flatnonzero((k[1:]==k[:-1])&(m[1:]!=m[:-1])); st=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]); en=np.r_[st[1:],len(k)]
g=np.unique(np.searchsorted(st,df,'right')-1); print('spots with two readings',len(g),file=sys.stderr)
def kind(x,y):
    (s,e),(t,f)=x,y
    if s==t: return 'power of ten' if len(s)>=3 else ''
    if len(s)>len(t): s,t,e,f=t,s,f,e
    if len(s)<4: return ''
    w=0
    while w<len(s) and s[w]==t[w]: w+=1
    if e==f:
        if w>=len(s)-1 and len(t)>len(s) : return ''           # shorter or rounded
        if len(t)>len(s) and abs(int(s)-int(t[:len(s)]))<=1: return ''
        if len(s)==len(t) and abs(int(s)-int(t))<=1: return ''
        if len(s)==len(t):
            df=[j for j in range(len(s)) if s[j]!=t[j]]
            if len(df)==1: return 'digit changed'
            if len(df)==2 and df[1]==df[0]+1 and s[df[0]]==t[df[1]] and s[df[1]]==t[df[0]]: return 'digits swapped'
    if len(t)-len(s)==1 and len(s)>=4 and s[w:]==t[w+1:] and w<len(s): return 'digit left out or added'
    return ''
out=defaultdict(list)
for q in g:
    s,e=st[q],en[q]
    if e-s>3000: continue
    r=defaultdict(list)
    for j in i[s:e]: r[int(a[j])].append(int(j))
    if len(r)>12: continue
    L=sorted(r,key=lambda v:-len({files[fid[j]][2] for j in r[v]}))
    for x in range(len(L)):
        for y in range(x+1,len(L)):
            kd=kind(un(L[x]),un(L[y]))
            if kd: out[(L[x],L[y],kd)].append((r[L[x]][:6],r[L[y]][:6]))
res=[]
def side(js):
    pp=set(); 
    for j in js: pp|=own[files[fid[j]][2]]
    return pp
for (x,y,kd),ps in out.items():
    X=set();Y=set()
    for p in ps: X|=side(p[0]);Y|=side(p[1])
    if X==Y or not(Y-X) and not(X-Y): continue
    best=0
    for p in ps:
        for ja in p[0][:3]:
            for jb in p[1][:3]:
                c=0
                for sg in(-1,1):
                    z=1;miss=0
                    while z<60 and 0<=ja+sg*z<n and 0<=jb+sg*z<n:
                        if a[ja+sg*z]!=a[jb+sg*z]:
                            miss+=1
                            if miss>1: break
                        else: c+=1
                        z+=1
                if c>best: best=c;bp=(ja,jb)
    f=lambda j:(':'.join(names[files[fid[j]][0]][:2])+'@'+names[files[fid[j]][0]][2],files[fid[j]][1],int(ln[j]))
    fx,fy=un(x),un(y); vx,vy=[float('0.'+s+'e'+str(e)) for s,e in(fx,fy)]
    res.append((best,kd,abs(vx-vy)/max(abs(vx),abs(vy),1e-300),vx,vy,len(X),len(Y),f(bp[0]),f(bp[1]),sorted(names[z][1] for z in X)[:8],sorted(names[z][1] for z in Y)[:8]))
res.sort(key=lambda r:(-min(r[5],5),-r[0])); json.dump(res,open(sys.argv[2],'w')); print(len(res),'disagreements between packages',file=sys.stderr)
