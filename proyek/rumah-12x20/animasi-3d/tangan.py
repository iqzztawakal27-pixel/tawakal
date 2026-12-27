import cv2,numpy as np
I=cv2.imread('aset/tangan_asli.jpg');k=2519/698
X0,Y0=470,340;C=I[Y0:,X0:];H,W=C.shape[:2]
P=lambda L:np.array([[(x*k-X0),(y*k-Y0)] for x,y in L],np.int32)
s=.5;c=cv2.resize(C,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);h,w=c.shape[:2]
hsv=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(int)
# garis luar kasar (koordinat pratinjau 698 px)
luar=[(140,240),(205,238),(330,240),(400,246),(480,240),(540,212),(505,185),(466,150),(462,115),(490,100),(520,108),(600,165),(640,175),(675,215),(698,250),(698,466),(640,455),(560,440),(440,408),(330,385),(212,345),(205,325),(150,312),(140,290)]
dalam=[(215,258),(330,262),(420,262),(500,235),(555,215),(515,185),(480,150),(480,122),(500,115),(590,175),(630,190),(690,260),(690,440),(560,420),(420,385),(240,338),(240,318),(180,300),(180,285)]
m=np.full((h,w),cv2.GC_BGD,np.uint8);cv2.fillPoly(m,[(P(luar)*s).astype(np.int32)],cv2.GC_PR_FGD);cv2.fillPoly(m,[(P(dalam)*s).astype(np.int32)],cv2.GC_FGD)
cv2.grabCut(c,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(a);a=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
a=cv2.morphologyEx(a,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)));a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(9,9)))
A=cv2.resize(a*255,(W,H),interpolation=cv2.INTER_CUBIC);A=cv2.GaussianBlur(A,(0,0),5);A=np.clip((A.astype(np.float32)-140)/70,0,1)
cv2.imwrite('mask.png',(A*255).astype(np.uint8))
A=cv2.GaussianBlur(A,(0,0),7);A=np.clip((A-.5)/.22,0,1)
L=cv2.cvtColor(C,cv2.COLOR_BGR2LAB)[...,0].astype(np.float32)
bj=np.zeros((H,W),np.uint8);cv2.fillPoly(bj,[np.array([(1190,560),(1520,415),(1530,470),(1420,520),(1300,556)])],1)
g=cv2.GaussianBlur(((L<118)&(bj>0)).astype(np.float32),(0,0),4);A*=1-np.clip(g*2.5,0,1)
q=np.zeros((H,W),np.uint8)
for x,y,a,b in[(346,588,14,24),(393,583,16,34),(176,676,16,28),(224,674,20,32),(380,617,12,12),(1157,747,62,48)]:cv2.ellipse(q,(x,y),(a,b),0,0,360,1,-1)
C2=cv2.inpaint(C,q,9,cv2.INPAINT_TELEA);n=np.random.default_rng(0).normal(0,2.2,C.shape);C2=np.where(q[...,None]>0,np.clip(C2+n,0,255),C2)
f=(C2.astype(np.float32)/255)**1.55
f=f*np.array([.60,.74,.87],np.float32)               # kulit lebih sawo matang, cahaya senja
yy=np.mgrid[:H,:W][0]/H;f*=(1.06-.42*np.clip((yy-.45)/.5,0,1))[...,None]
f+=np.array([.035,.012,.022],np.float32)
gr=f.mean(2,keepdims=True);f=gr+(f-gr)*1.0
# isi warna tepi agar tidak ada halo
e=cv2.erode((A>.97).astype(np.uint8),np.ones((9,9)));w=cv2.GaussianBlur(e.astype(np.float32),(0,0),9);bl=cv2.GaussianBlur(f*e[...,None],(0,0),9)/np.maximum(w,1e-4)[...,None]
f=np.where((e>0)[...,None],f,np.where((w>1e-3)[...,None],bl*.86,f))
cv2.imwrite('aset/tangan.png',np.dstack([np.clip(f*255,0,255),A*255]).astype(np.uint8))
# sambungan lengan bawah di kanan agar tepi foto tidak pernah terlihat
o=cv2.imread('aset/tangan.png',-1).astype(np.float32);E=900;prof=o[:,-70:-6].mean(1);al=prof[:,3]>127;ys=np.where(al)[0];a0,b0=ys[0],ys[-1]
pc=cv2.GaussianBlur(prof[a0+8:b0-8,:3][:,None],(1,31),0)[:,0];ex=np.zeros((H,E,4),np.float32);rg=np.random.default_rng(5)
nz=cv2.GaussianBlur(rg.normal(0,1,(H,E)).astype(np.float32),(0,0),1.3)*5+cv2.GaussianBlur(rg.normal(0,1,(H,E)).astype(np.float32),(0,0),28)*110
for x in range(E):
  u=x/E;top=a0+70*(1-np.exp(-u*5))+u*60;bot=b0+22*(1-np.exp(-u*4))+u*50;y=np.arange(H);v=(y-top)/(bot-top);i=np.clip(v,0,1)*(len(pc)-1)
  c=np.stack([np.interp(i,np.arange(len(pc)),pc[:,k]) for k in range(3)],1);ex[:,x,:3]=c+nz[:,x:x+1];ex[:,x,3]=np.clip(np.minimum(y-top,bot-y)/5+.5,0,1)*255
o=np.hstack([o,ex]);w=30
for x in range(-w,w): 
  k=(x+w)/(2*w);j=W+x;o[:,j,:3]=o[:,j,:3]
cv2.imwrite('aset/tangan.png',np.clip(o,0,255).astype(np.uint8))
