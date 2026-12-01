import json,os,urllib.request as R
A=os.getenv("MAKEFUN_ENV_URL")
F="abcdefgh"
ST=[];V=[[0]*32 for _ in range(7)]
for q in range(32):
 r=q>>2;f=(q&3)*2+(r&1);s=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  a=r+dr;b=f+df;s.append(a*4+(b>>1) if 0<=a<8 and 0<=b<8 else -1)
 ST.append(tuple(s))
 a=5*r+3*(1<f<6)+4*(not r);k=8-abs(f-3.5)-abs(r-3.5)
 V[1][q]=100+a;V[2][q]=175+k;V[5][31-q]=-100-a;V[6][31-q]=-175-k
M=100000;NB=20000;NN=0;TT={}
KL=[[0,0]for _ in range(13)]
X=Exception
RG=lambda p:range(2 if p==5 else 0,4 if p!=1 else 2)
def CR(p,t):return p==1 and t>27 or p==5 and t<4
def E(b):return sum(V[p][q]for q,p in enumerate(b)if p)
def W(q,p,pa,ca,ou,b):
 n=0
 for d in RG(p):
  m=ST[q][d]
  if m<0:continue
  t=ST[m][d]
  if t<0 or b[t]:continue
  v=b[m]
  if not v or v>>2==p>>2:continue
  n=1;b[m]=0
  if CR(p,t):ou.append((pa+(t,),ca+(m,),1))
  else:W(t,p,pa+(t,),ca+(m,),ou,b)
  b[m]=v
 if not n and ca:ou.append((pa,ca,0))
def G(b,s):
 c=[]
 for q,p in enumerate(b):
  if p and p>>2==s:
   b[q]=0;W(q,p,(q,),(),c,b);b[q]=p
 if c:return c
 v=[]
 for q,p in enumerate(b):
  if p and p>>2==s:
   for d in RG(p):
    t=ST[q][d]
    if t>=0 and not b[t]:v.append(((q,t),(),CR(p,t)))
 return v
def D(b,mo):
 pa,ca,cr=mo;f=pa[0];t=pa[-1];p=b[f];b[f]=0;tk=[]
 for c in ca:tk.append(b[c]);b[c]=0
 b[t]=p+1 if cr else p
 return(f,t,p,tk)
def U(b,mo,un):
 f,t,p,tk=un;pa,ca,cr=mo;b[t]=0
 for c,v in zip(ca,tk):b[c]=v
 b[f]=p
def osc(b,mo):
 pa,ca,cr=mo;v=0
 for c in ca:v+=100 if b[c] in(1,5)else 175
 return v+(60 if cr else 0)
def qs(b,s,a,be,pl,q):
 global NN
 NN+=1
 if NN>NB:raise X
 if q>=40 or pl>=400:return 0
 st=E(b)
 if s:st=-st
 if st>=be:return be
 if st>a:a=st
 mv=G(b,s)
 if not mv:return -M+pl
 if not mv[0][1]:return a
 mv.sort(key=lambda mo:-osc(b,mo))
 for mo in mv:
  un=D(b,mo);v=-qs(b,1-s,-be,-a,pl+1,0);U(b,mo,un)
  if v>=be:return be
  if v>a:a=v
 return a
def sr(b,s,d,a,be,pl,q):
 global NN
 NN+=1
 if NN>NB:raise X
 if q>=40 or pl>=400:return 0
 if len(TT)>150000:TT.clear()
 mv=G(b,s)
 if not mv:return -M+pl
 if d<=0:return qs(b,s,a,be,pl,q)
 k=(tuple(b),s,q);e=TT.get(k);bm=None
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
  bm=e[3]
 ao=a
 mv.sort(key=lambda mo:(-(mo==bm),-(mo in KL[d]),-osc(b,mo)))
 for mo in mv:
  un=D(b,mo);v=-sr(b,1-s,d-1,-be,-a,pl+1,0 if mo[1] else q+1);U(b,mo,un)
  if v>=be:
   if not mo[1] and KL[d][0]!=mo:KL[d][1]=KL[d][0];KL[d][0]=mo
   TT[k]=(d,v,1,mo);return be
  if v>a:a=v;bm=mo
 TT[k]=(d,a,0 if a>ao else 2,bm)
 return a
def best(b,s,q0,p0):
 mv=G(b,s)
 if len(mv)<2:return mv[0]
 global NN
 NN=0;bm=mv[0];snap=list(b)
 try:
  for d in range(2,13):
   om=sorted(mv,key=lambda mo:-osc(b,mo));a=-M;nb=bm
   for mo in om:
    un=D(b,mo);v=-sr(b,1-s,d-1,-M,-a,p0+1,0 if mo[1] else q0+1);U(b,mo,un)
    if v>a:a=v;nb=mo
   bm=nb
 except X:
  b[:]=snap
 return bm
def txt(mo):
 return"".join(F[(q&3)*2+((q>>2)&1)]+str((q>>2)+1)for q in mo[0])
def parse(pos):
 f=pos.split();b=[".bB..wW".index(c)for c in f[0]]
 return b,0 if f[1]=="b" else 1,int(f[2])
def choose(g):
 pos=g["position"];legal=g["legal_moves"]
 if len(legal)==1:return legal[0]
 b,s,q=parse(pos);pl=g["plies"]
 return txt(best(b,s,q,pl))
def post(p,body):
 return json.load(R.urlopen(R.Request(A+p,data=json.dumps(body).encode())))
while 1:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  mv=choose(g)
  try:g=post("/move",{"game":g["game"],"move":mv})
  except Exception:g=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
 print("game",g["game"],g.get("outcome"),g.get("reason"))
print("done:",g.get("wins"),"won,",g.get("draws"),"drawn,",g.get("losses"),"lost")
