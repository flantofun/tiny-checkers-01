import json,os,urllib.request
F="abcdefgh"
NB=[]
for i in range(32):
 r,f=i//4,(i%4)*2+(i//4)%2
 ns=[]
 for df,dr in((-1,-1),(1,-1),(-1,1),(1,1)):
  f2,r2=f+df,r+dr
  ns.append(r2*4+(f2-r2%2)//2 if 0<=f2<8 and 0<=r2<8 else -1)
 NB.append(ns)
NM=[F[(i%4)*2+(i//4)%2]+str(i//4+1) for i in range(32)]
OWN={'b':('b','B'),'w':('w','W')}
def jumps(bd,sq,p,path,out):
 dirs=(2,3)if p=='b' else(0,1)if p=='w' else(0,1,2,3)
 hit=False
 for d in dirs:
  mid=NB[sq][d]
  if mid<0:continue
  land=NB[mid][d]
  if land<0:continue
  q=bd[mid]
  if q=='.'or q in OWN['b'if p in'bB'else'w']or bd[land]!='.':continue
  bd2=bd[:];bd2[sq]='.';bd2[mid]='.';bd2[land]=p;hit=True
  crowned=p=='b'and land//4==7 or p=='w'and land//4==0
  if crowned:out.append(path+[land])
  else:jumps(bd2,land,p,path+[land],out)
 if not hit and len(path)>1:out.append(path)
def moves(bd,side):
 own=OWN[side];caps=[];quiet=[]
 for sq in range(32):
  p=bd[sq]
  if p not in own:continue
  jumps(bd,sq,p,[sq],caps)
  dirs=(2,3)if p=='b' else(0,1)if p=='w' else(0,1,2,3)
  for d in dirs:
   t=NB[sq][d]
   if t>=0 and bd[t]=='.':quiet.append([sq,t])
 return caps if caps else quiet
def apply(bd,mv,side):
 bd=bd[:];p=bd[mv[0]];bd[mv[0]]='.'
 for a,b in zip(mv,mv[1:]):
  if abs(b//4-a//4)==2:
   for d in range(4):
    m=NB[a][d]
    if m>=0 and NB[m][d]==b:bd[m]='.'
 bd[mv[-1]]=p.upper()if(p=='b'and mv[-1]//4==7)or(p=='w'and mv[-1]//4==0)else p
 return bd
PST='00002000020000200030030000040000'
KING=230
ADV=7
BK=5
def ev(bd,side):
 s=0;m=0;t=0
 for i,p in enumerate(bd):
  if p=='.':continue
  t+=1;r=i//4
  if p=='b':v=100+(r*ADV if r<7 else 0)+int(PST[i])+(BK if r==0 else 0);w=100
  elif p=='B':v=KING;w=KING
  elif p=='w':v=100+((7-r)*ADV if r>0 else 0)+int(PST[31-i])+(BK if r==7 else 0);w=100
  else:v=KING;w=KING
  if p in OWN[side]:s+=v;m+=w
  else:s-=v;m-=w
 s+=m*(24-t)//48
 return s
BUD=24000
INF=10**9
nodes=0
TT={}
KILL={}
def capm(mv):return abs(mv[1]//4-mv[0]//4)==2
def search(bd,side,depth,alpha,beta,ncap,ply):
 global nodes
 nodes+=1
 if nodes>BUD:raise TimeoutError
 if ncap>=40:return 0
 ms=moves(bd,side)
 if not ms:return -100000-depth
 if depth==0 and not capm(ms[0]):return ev(bd,side)
 opp='w'if side=='b'else'b'
 ttmv=None
 if depth>0:
  key=''.join(bd)+side
  ent=TT.get(key)
  if ent:
   ed,evv,ef,emv=ent;ttmv=emv
   if ed>=depth:
    if ef==0:return evv
    if ef==1:
     if evv>alpha:alpha=evv
    elif evv<beta:beta=evv
    if alpha>=beta:return evv
 kl=KILL.get(ply,())
 def okey(mv):
  return (0 if mv==ttmv else 1,-(len(mv)if capm(mv)else 0),0 if mv in kl else 1)
 ms.sort(key=okey)
 best=-INF;bmv=ms[0];a0=alpha
 for mv in ms:
  sc=-search(apply(bd,mv,side),opp,depth-1 if depth>0 else 0,-beta,-alpha,0 if capm(mv)else ncap+1,ply+1)
  if sc>best:best=sc;bmv=mv
  if best>alpha:alpha=best
  if alpha>=beta:
   if not capm(mv):
    k2=KILL.setdefault(ply,[])
    if mv not in k2:
     k2.insert(0,mv);del k2[2:]
   break
 if depth>0:
  TT[key]=(depth,best,0 if a0<best<beta else 1 if best>=beta else 2,bmv)
 return best
def choose(position):
 parts=position.split()
 bd=list(parts[0]);side=parts[1]
 ncap=int(parts[2])
 ms=moves(bd,side)
 if len(ms)==1:return ''.join(NM[s]for s in ms[0])
 global nodes
 nodes=0
 KILL.clear()
 if len(TT)>300000:TT.clear()
 opp='w'if side=='b'else'b'
 best=None
 for depth in range(1,13):
  cur=None;cursc=-INF;alpha=-INF
  try:
   for mv in ms:
    sc=-search(apply(bd,mv,side),opp,depth-1,-INF,-alpha,0 if capm(mv)else ncap+1,1)
    if sc>cursc:cursc=sc;cur=mv
    if cursc>alpha:alpha=cursc
  except TimeoutError:
   break
  best=cur
  if nodes>BUD*2//3:break
 return ''.join(NM[s]for s in(best or ms[0]))
def main():
 U=os.environ["MAKEFUN_ENV_URL"]
 def post(path,body):
  req=urllib.request.Request(U+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
  with urllib.request.urlopen(req)as res:return json.load(res)
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   g=post("/move",{"game":g["game"],"move":choose(g["position"])})
if __name__=="__main__":main()
