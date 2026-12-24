"""Famous numbers with a slip in the middle: the digits before AND after the slip are right."""
import json,sys
from mpmath import mp,mpf,pi,e,sqrt,log,euler,phi,catalan,zeta,exp,gamma,polyroots,legendre,diff,findroot,cos,erfinv
mp.dps=60
K={}
def add(n,v):
    v=abs(mpf(v)); s=mp.nstr(v,45,min_fixed=-mp.inf,max_fixed=mp.inf).replace('.',''); 
    s=s.lstrip('0')[:40]
    if len(s.rstrip('0'))>=7: K.setdefault(s,n)
for n,v in {'pi':pi,'2 pi':2*pi,'pi/2':pi/2,'pi/4':pi/4,'pi/3':pi/3,'1/pi':1/pi,'2/pi':2/pi,'pi/180':pi/180,'180/pi':180/pi,'pi^2':pi**2,'sqrt(pi)':sqrt(pi),'1/sqrt(pi)':1/sqrt(pi),'2/sqrt(pi)':2/sqrt(pi),'sqrt(2 pi)':sqrt(2*pi),'1/sqrt(2 pi)':1/sqrt(2*pi),'ln(2 pi)':log(2*pi),'ln(2 pi)/2':log(2*pi)/2,'ln(pi)':log(pi),'ln(pi)/2':log(pi)/2,'e':e,'1/e':1/e,'sqrt(2)':sqrt(2),'1/sqrt(2)':1/sqrt(2),'sqrt(3)':sqrt(3),'1/sqrt(3)':1/sqrt(3),'sqrt(3)/2':sqrt(3)/2,'sqrt(5)':sqrt(5),'golden ratio':phi,'1/golden ratio':1/phi,'ln 2':log(2),'1/ln 2':1/log(2),'ln 10':log(10),'1/ln 10':1/log(10),'log10 2':log(2)/log(10),'log2 10':log(10)/log(2),'Euler gamma':euler,'Catalan':catalan,'zeta(3)':zeta(3),'sqrt(10)':sqrt(10),'golden angle':pi*(3-sqrt(5)),'cube root 2':mpf(2)**(mpf(1)/3),'cube root 3':mpf(3)**(mpf(1)/3),'2^(1/12)':mpf(2)**(mpf(1)/12),'sqrt(e)':sqrt(e),'sqrt(ln 2)':sqrt(log(2)),'2 sqrt(2 ln 2)':2*sqrt(2*log(2)),'sqrt(2/pi)':sqrt(2/pi),'pi/sqrt(3)':pi/sqrt(3),'normal quantile .975':sqrt(2)*erfinv(mpf('.95')),'normal quantile .995':sqrt(2)*erfinv(mpf('.99')),'normal quantile .95':sqrt(2)*erfinv(mpf('.9')),'normal quantile .75':sqrt(2)*erfinv(mpf('.5')),'1.4826':1/(sqrt(2)*erfinv(mpf('.5')))}.items(): add(n,v)
for n,v in {'speed of light':'299792458','Planck h':'662607015','hbar':mpf('6.62607015')/(2*pi),'Boltzmann':'1380649','Avogadro':'602214076','electron charge':'1602176634','gas constant':mpf('1.380649')*mpf('6.02214076'),'Stefan-Boltzmann':2*pi**5*mpf('1.380649')**4/(15*mpf('6.62607015')**3*mpf('2.99792458')**2),'Faraday':mpf('1.602176634')*mpf('6.02214076'),'WGS84 1/f':'298257223563','WGS84 b':mpf(6378137)*(1-1/mpf('298.257223563')),'WGS84 e2':(2-1/mpf('298.257223563'))/mpf('298.257223563'),'GRS80 1/f':'298257222101','astronomical unit':'149597870700','parsec m':mpf(149597870700)*648000/pi,'pound':'45359237','ounce':'28349523125','mile':'1609344','nautical':'1852','US gallon':'3785411784','UK gallon':'454609','fl oz US':'295735295625','fl oz UK':'284130625','acre':'40468564224','atm':'101325','psi':mpf('4.4482216152605')/mpf('0.00064516'),'mmHg':'133322387415','inHg':'3386389','lbf':'44482216152605','slug':mpf('4.4482216152605')/mpf('.3048'),'BTU':'105505585262','horsepower':'74569987158227022','troy ounce':'311034768','knot':mpf(1852)/3600,'WGS84 GM':'3986004418','earth rotation':'72921151467','solar mass GM':'132712440018','US survey foot':mpf(1200)/3937,'cubic foot':'28316846592','cubic inch':'16387064'}.items(): add(n,mpf(v))
import functools
def gl(n):
    out=[]
    for i in range(1,n//2+1):
        x=cos(pi*(mpf(i)-mpf(1)/4)/(n+mpf(1)/2))
        for _ in range(8):
            p0,p1=mpf(1),x
            for k in range(2,n+1): p0,p1=p1,((2*k-1)*x*p1-(k-1)*p0)/k
            d=n*(x*p1-p0)/(x*x-1); x-=p1/d
        out.append((x,2/((1-x*x)*d*d)))
    return out
for n in list(range(3,33))+[40,48,64]:
    for i,(x,w) in enumerate(gl(n)): add(f'Gauss-Legendre n={n} node {i+1}',x); add(f'Gauss-Legendre n={n} weight {i+1}',w)
print(len(K),'known numbers',file=sys.stderr)
P={}
for s,n in K.items():
    P.setdefault(s[:4],[]).append((s,n))
def near(d):
    """(name, right digits, place of the slip) if d is one slip away from a known number"""
    for s,n in P.get(d[:4],()):
        k=0; m=min(len(d),len(s))
        while k<m and d[k]==s[k]: k+=1
        if k>=len(d)-3 or k>15 or k<4: continue
        for kind,a,b in(('digit changed',d[k+1:],s[k+1:]),('digits swapped',d[k+2:],s[k+2:]) if d[k:k+2]==s[k:k+2][::-1] else ('',' ','x'),('digit left out',d[k:],s[k+1:]),('digit added',d[k+1:],s[k:]),('two digits changed',d[k+2:],s[k+2:])):
            L=min(len(a),len(b)); a2=a[:L]
            if L<3: continue
            r=0
            while r<L and a2[r]==b[r]: r+=1
            if r>=max(3,L-1) or r>=6: 
                need=4 if k<7 else 3
                if r>=need: return n,s,k,kind
F={};N=0
for l in open(sys.argv[1]):
    k,p,v,fs=json.loads(l)
    for x in fs:
        if len(x)<4: continue
        for i,t in enumerate(x[3]):
            if t[0]=='x': continue
            d=t.split('e')[0]
            if len(d)<9: continue
            N+=1
            r=near(d)
            if r: F.setdefault((d,r[0],r[1][:max(len(d)+1,12)],r[2],r[3]),[]).append(f'{k}:{p}@{v} {x[0]}:{x[4][i]}')
print(N,'numbers read',len(F),'slips',file=sys.stderr)
for (d,n,s,k,kind),w in sorted(F.items(),key=lambda z:(z[0][1],-len(z[1]))):
    print(n,'|',d,'|',s,'|',kind,'at',k+1,'| ×',len(w),'|',w[0][:150])
