# Tiny checkers: alpha-beta/PVS/TT + capture quiescence,
# fixed node budget (never a clock), so replays match.
import json,os,urllib.request as U
E=os.environ.get("MAKEFUN_ENV_URL","")
XY=[];ST=[];JU=[]
for i in range(32):
 y=i//4;x=(i%4)*2+y%2;XY.append((x,y))
ID={p:i for i,p in enumerate(XY)}
for x,y in XY:
 ST.append(tuple((d,ID[(x+dx,y+d)]) for d in(-1,1) for dx in(-1,1)
  if (x+dx,y+d) in ID))
 JU.append(tuple((d,ID[(x+dx,y+d)],ID[(x+2*dx,y+2*d)])
  for d in(-1,1) for dx in(-1,1) if (x+2*dx,y+2*d) in ID))
MR=[ID[(7-x,7-y)] for x,y in XY]
ADV=(0,2,4,7,11,17,28,0)
MP=[100+ADV[y]+(6 if 2<=x<=5 else -3 if x in(0,7) else 0)
 +(4 if y==0 else 0) for x,y in XY]
KP=[142+(8 if 2<=x<=5 and 2<=y<=5 else 0) for x,y in XY]
MPW=[MP[MR[i]] for i in range(32)]
TT={};N=0;BUD=14000
class Out(Exception):pass
def dfs(bd,s,p,k,at,path,cp,caps):
 found=0
 for d,m,l in JU[at]:
  if (k or d==s) and bd[m]*s<0 and not bd[l]:
   found=1;nb=bd[:];nb[at]=0;nb[m]=0;nb[l]=p
   if not k and XY[l][1]==(7 if s>0 else 0):
    caps.append((path+(l,),cp+(m,),1))
   elif not dfs(nb,s,p,k,l,path+(l,),cp+(m,),caps):
    caps.append((path+(l,),cp+(m,),0))
 return found
def gen(b,s):
 caps=[];steps=[]
 for i,p in enumerate(b):
  if p*s<=0:continue
  k=p*p==4
  for d,j in ST[i]:
   if (k or d==s) and not b[j]:steps.append(((i,j),(),0))
  for d,m,l in JU[i]:
   if (k or d==s) and b[m]*s<0 and not b[l]:
    dfs(b,s,p,k,i,(i,),(),caps);break
 return caps or steps
def ev(b):
 t=0;cnt=0
 for i,p in enumerate(b):
  if not p:continue
  cnt+=1;s=1 if p>0 else -1;k=p*p==4;j=i if s>0 else MR[i]
  mob=0;guard=0
  for d,q in ST[i]:
   if not b[q]:
    if k or d==s:mob+=1
   elif b[q]*s>0 and d==-s:guard=1
  t+=s*((KP[j] if k else MP[j])+3*mob+4*guard)
 if cnt<=10:t=t*9//8
 return t
def app(b,m):
 nb=b[:];p=nb[m[0][0]];nb[m[0][0]]=0
 for c in m[1]:nb[c]=0
 nb[m[0][-1]]=(2 if p>0 else -2) if m[2] else p
 return nb
def search(b,s,d,a,be,nc,ply):
 global N;N+=1
 if N>BUD:raise Out
 if nc>=40:return 0
 ms=gen(b,s)
 if not ms:return -90000+ply
 if d<=0 and not ms[0][1]:return s*ev(b)
 if d<=-8:return s*ev(b)
 key=None;tm=None
 if d>1:
  key=(tuple(b),s,nc if nc>24 else 0)
  h=TT.get(key)
  if h:
   tm=h[3]
   if h[0]>=d:
    if h[2]==0:return h[1]
    if h[2]<0:a=max(a,h[1])
    else:be=min(be,h[1])
    if a>=be:return h[1]
 P=MP if s>0 else MPW
 ms.sort(key=lambda m:(m[0]==tm)*100000+len(m[1])*130+m[2]*90
  +P[m[0][-1]]-P[m[0][0]],reverse=True)
 a0=a;best=-10**9;bm=ms[0][0]
 for n,m in enumerate(ms):
  nb=app(b,m);nn=0 if m[1] else nc+1
  if n==0:
   v=-search(nb,-s,d-1,-be,-a,nn,ply+1)
  else:
   v=-search(nb,-s,d-1,-a-1,-a,nn,ply+1)
   if v>a:v=-search(nb,-s,d-1,-be,-a,nn,ply+1)
  if v>best:best,bm=v,m[0]
  if v>a:a=v
  if a>=be:break
 if key is not None and len(TT)<400000:
  TT[key]=(d,best,0 if a0<best<be else -1 if best>=be else 1,bm)
 return best
def sq(path):
 return "".join(chr(97+XY[i][0])+str(XY[i][1]+1) for i in path)
def choose(pos,legal):
 f=pos.split();mp={".":0,"b":1,"B":2,"w":-1,"W":-2}
 b=[mp[c] for c in f[0]];s=1 if f[1]=="b" else -1
 nc=int(f[2]) if len(f)>2 else 0
 ms=gen(b,s)
 if len(ms)==1:return sq(ms[0][0])
 global N,BUD;N=0
 if len(TT)>350000:TT.clear()
 pc=sum(1 for p in b if p)
 BUD=13000 if pc>18 else 18000 if pc>12 else 26000 if pc>7 else 38000
 if nc>=16:BUD//=2
 ms.sort(key=lambda m:sum(100 for c in m[1])+m[2]*90,reverse=True)
 best=ms[0]
 try:
  for d in range(1,25):
   a=-10**9;bs=-10**9;cur=best
   ms.sort(key=lambda m:m==best,reverse=True)
   for m in ms:
    v=-search(app(b,m),-s,d-1,-10**9,-a,
     0 if m[1] else nc+1,1)
    if v>bs:bs,cur=v,m
    if v>a:a=v
   best=cur
   if bs>80000:break
 except Out:pass
 return sq(best[0])
def post(p,body):
 r=U.Request(E+p,data=json.dumps(body).encode(),
  headers={"content-type":"application/json"})
 with U.urlopen(r) as z:return json.load(z)
while E:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  mv=choose(g["position"],g["legal_moves"])
  if mv not in g["legal_moves"]:mv=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":mv})
