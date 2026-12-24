"""Reads packages, keeps only long numbers in the order they are written. Nothing from a package is ever run."""
import io,json,re,sys,tarfile,zipfile,zlib,hashlib,threading,queue,time,os
import urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'number-table study (github.com/NavjotSingh-ca)'}
EXT=('.js','.mjs','.cjs','.ts','.py','.pyx','.pxd','.c','.h','.cc','.cpp','.cxx','.hpp','.hh','.f','.f90','.f77','.for','.f95','.rs','.go','.java','.r','.jl','.cu','.cl','.glsl','.m','.pxi','.inc')
NUM=re.compile(r'(?<![\w.$])(?:(?:\d[\d_]*\.\d*|\.\d+)(?:[eEdD][+-]?\d+)?|\d+[eEdD][+-]?\d+)(?![\d.])')
def norm(t):
    t=t.replace('_','')
    if t[:2] in('0x','0X'): return 'x'+t[2:].lower().lstrip('0')
    m=re.match(r'(\d*)\.?(\d*)(?:[eEdD]([+-]?\d+))?$',t)
    if not m: return None
    a,b,e=m.group(1),m.group(2),int(m.group(3) or 0)
    d=(a+b); lead=len(d)-len(d.lstrip('0')); s=d.strip('0')
    if len(s)<3: return None
    return s+'e%d'%(len(a)-lead+e)
def get(u,lim=25_000_000):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60) as r:
                b=r.read(lim+1); return None if len(b)>lim else b
        except urllib.error.HTTPError as e:
            if e.code in(404,403,410): return None
            time.sleep(3*(k+1))
        except Exception: time.sleep(2*(k+1))
def files(b):
    if b[:2]==b'PK':
        z=zipfile.ZipFile(io.BytesIO(b))
        for i in z.infolist():
            if i.filename.lower().endswith(EXT) and i.file_size<3_000_000: yield i.filename,z.read(i)
    else:
        t=tarfile.open(fileobj=io.BytesIO(b),mode='r|*')
        for i in t:
            if i.isfile() and i.name.lower().endswith(EXT) and i.size<3_000_000: yield i.name,t.extractfile(i).read()
def npm(n):
    j=get('https://registry.npmjs.org/'+urllib.parse.quote(n,safe='@')+'/latest',5_000_000)
    if not j: return
    j=json.loads(j); return j['version'],j['dist']['tarball']
def pypi(n):
    j=get(f'https://pypi.org/pypi/{n}/json',30_000_000)
    if not j: return
    j=json.loads(j); u=[x for x in j['urls'] if x['packagetype']=='sdist'] or [x for x in j['urls'] if x['packagetype']=='bdist_wheel']
    return (j['info']['version'],u[0]['url']) if u else None
def crate(n):
    p={1:'1/',2:'2/',3:'3/'+n[0]+'/'}.get(len(n),n[:2]+'/'+n[2:4]+'/')
    j=get('https://index.crates.io/'+p+n.lower())
    if not j: return
    v=[json.loads(l) for l in j.decode().splitlines()]; v=[x for x in v if not x['yanked']]
    return (v[-1]['vers'],f"https://static.crates.io/crates/{n}/{n}-{v[-1]['vers']}.crate") if v else None
seen=set(); lock=threading.Lock(); st={'ok':0,'none':0,'files':0,'err':0}
def one(a):
    k,n=a
    try:
        r={'npm':npm,'pypi':pypi,'crate':crate}[k](n)
        b=r and get(r[1])
        if not b: st['none']+=1; return
        out=[]
        for f,c in files(b):
            c=c.decode('latin1'); s=[];L=[]
            line=1;pos=0
            for m in NUM.finditer(c):
                if m.end()-m.start()<4: continue
                v=norm(m.group())
                if v:
                    line+=c.count('\n',pos,m.start()); pos=m.start(); s.append(v); L.append(line)
                    if len(s)>=60000: break
            if len(s)<8: continue
            h=hashlib.md5(' '.join(s).encode()).hexdigest()
            with lock:
                dup=h in seen; seen.add(h)
            out.append([f,h,L[0]] if dup else [f,h,L[0],s,L])
        with lock:
            W.write(json.dumps([k,n,r[0],out])+'\n'); st['ok']+=1; st['files']+=len(out)
    except Exception as e: st['err']+=1
    if (st['ok']+st['none']+st['err'])%250==0: print(st,flush=True)
if __name__=='__main__':
    todo=[tuple(l.rstrip('\n').split('\t')) for l in open(sys.argv[1])]; W=open(sys.argv[2],'a')
    done=set()
    if os.path.getsize(sys.argv[2]):
        for l in open(sys.argv[2]): j=json.loads(l); done.add((j[0],j[1])); seen.update(x[1] for x in j[3])
    with ThreadPoolExecutor(12) as p: list(p.map(one,[t for t in todo if t not in done]))
    W.close(); print('END',st)
