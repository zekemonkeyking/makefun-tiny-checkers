import json,os,urllib.request,urllib.error
U=os.environ["MAKEFUN_ENV_URL"]
F="abcdefgh"
NM=[F[(i%4)*2+(i//4)%2]+str(i//4+1) for i in range(32)]
NB=[]
for s in range(32):
 r=s//4;f=(s%4)*2+r%2;row=[]
 for dr,df in ((1,-1),(1,1),(-1,-1),(-1,1)):
  a,b,c,d=r+dr,f+df,r+2*dr,f+2*df
  row.append(((a*4+b//2) if 0<=a<8 and 0<=b<8 else -1,(c*4+d//2) if 0<=c<8 and 0<=d<8 else -1))
 NB.append(row)
ADV=[];KPS=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 ADV.append(r*9+(4 if 2<=f<=5 else 0))
 KPS.append(int((3.5-abs(r-3.5))*(3.5-abs(f-3.5))))
BUD=45000
N=[0]
T={}
H={}
class AB(Exception): pass
DS=[0,(0,1),(0,1,2,3),(2,3),(0,1,2,3)]
def cap(b,s,i,path,taken,out):
 v=b[i]
 for d in DS[v]:
  m,l=NB[i][d]
  if m>=0 and l>=0 and b[m] and (b[m]-1)//2!=s and not b[l]:
   q=b[m];b[m]=0;b[i]=0;b[l]=v
   if v%2==1 and (l>=28 if s==0 else l<4):
    b[l]=v+1;out.append((tuple(path+[l]),tuple(taken+[m])))
   else:
    k=len(out);cap(b,s,l,path+[l],taken+[m],out)
    if len(out)==k: out.append((tuple(path+[l]),tuple(taken+[m])))
   b[l]=0;b[m]=q;b[i]=v
def gen(b,s,q=0):
 out=[]
 for i,v in enumerate(b):
  if v and (v-1)//2==s: cap(b,s,i,[i],[],out)
 if out or q: return out
 for i,v in enumerate(b):
  if v and (v-1)//2==s:
   for d in DS[v]:
    n=NB[i][d]
    if n[0]>=0 and not b[n[0]]: out.append(((i,n[0]),()))
 return out
def ev(b,s):
 t=0
 for i,v in enumerate(b):
  if v==1: t+=100+ADV[i]
  elif v==2: t+=170+KPS[i]
  elif v==3: t-=100+ADV[31-i]
  elif v==4: t-=170+KPS[31-i]
 return t+5 if s==0 else -t-5
def apply(b,m,s):
 c=b[:];p=c[m[0][0]];c[m[0][0]]=0
 for x in m[1]: c[x]=0
 l=m[0][-1];c[l]=p+1 if p%2==1 and (l>=28 if s==0 else l<4) else p
 return c
def qs(b,s,al,be,pl):
 N[0]+=1
 if N[0]>BUD: raise AB
 st=ev(b,s)
 if st>=be: return be
 if st>al: al=st
 if pl>10: return al
 cp=gen(b,s,1)
 if not cp: return al
 cp.sort(key=lambda m:-len(m[1]))
 for m in cp:
  v=-qs(apply(b,m,s),1-s,-be,-al,pl+1)
  if v>=be: return be
  if v>al: al=v
 return al
def sr(b,s,d,al,be,pl):
 N[0]+=1
 if N[0]>BUD: raise AB
 if d<=0: return qs(b,s,al,be,pl)
 k=(bytes(b),s,d)
 e=T.get(k)
 if e:
  sc,fl,_=e
  if fl==0: return sc
  if fl==1:
   if sc>al: al=sc
  elif sc<be: be=sc
  if al>=be: return sc
 ms=gen(b,s)
 if not ms: return -99990+pl
 if e and e[2] and e[2] in ms: ms.remove(e[2]);ms.insert(0,e[2])
 ms.sort(key=lambda m:(-len(m[1]),-(m[0][-1]>=28 if s==0 else m[0][-1]<4),-H.get(m,0)))
 bm=None
 for j,m in enumerate(ms):
  if j==0: v=-sr(apply(b,m,s),1-s,d-1,-be,-al,pl+1)
  else:
   rd=d-2 if j>=3 and d>=3 and not m[1] else d-1
   v=-sr(apply(b,m,s),1-s,rd,-al-1,-al,pl+1)
   if al<v<be: v=-sr(apply(b,m,s),1-s,d-1,-be,-al,pl+1)
  if v>=be:
   H[m]=H.get(m,0)+d;T[k]=(v,1,m);return be
  if v>al: al=v;bm=m
 T[k]=(al,0 if be-al>1 else 2,bm)
 return al
def best(b,s):
 ms=gen(b,s)
 if not ms: return None
 if len(ms)==1: return ms[0]
 N[0]=0;T.clear();H.clear();bm=ms[0]
 try:
  for d in (2,4,6,8,10,12):
   ms.sort(key=lambda m:(m!=bm,-len(m[1]),-H.get(m,0)))
   al=-10**9;cur=bm
   for m in ms:
    v=-sr(apply(b,m,s),1-s,d-1,-10**9,-al,1)
    if v>al: al=v;cur=m
   bm=cur
 except AB: pass
 return bm
def post(p,body):
 r=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x: return json.load(x)
 except urllib.error.HTTPError as e:
  return {"error":e.code}
def parse(pos):
 f=pos.split();b=[0]*32
 for i,c in enumerate(f[0]): b[i]={"b":1,"B":2,"w":3,"W":4}.get(c,0)
 return b,0 if f[1]=="b" else 1
while True:
 g=post("/game",{})
 if g.get("status")=="done": break
 while g.get("status")=="your_move":
  b,s=parse(g["position"])
  mv=best(b,s)
  mvstr="".join(NM[x] for x in mv[0]) if mv else g["legal_moves"][0]
  if mvstr not in g["legal_moves"]:
   mvstr=g["legal_moves"][0]
  h=post("/move",{"game":g["game"],"move":mvstr})
  if "error" in h:
   h=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
   if "error" in h: raise SystemExit("move failed")
  g=h
