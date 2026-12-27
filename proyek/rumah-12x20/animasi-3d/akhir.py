import cv2,sys,numpy as np
cv2.setNumThreads(1);J=int(sys.argv[1])
W,H=1080,1920
I=lambda p:cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
def taj(a): return np.clip(a*1.45-cv2.GaussianBlur(a,(0,0),1.6)*.45,0,1)
A=I('f/K3_0239.jpg');B=taj(I('aset/G1_mati.png'));C=taj(I('/home/user/tawakal/proyek/rumah-12x20/gambar/G1.png'))
yy,xx=np.mgrid[:H,:W].astype(np.float32);ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(3);n=cv2.resize(rng.random((48,27),np.float32),(W,H),interpolation=cv2.INTER_CUBIC)-.5
jar=np.hypot((xx-540)/1.0,(yy-1290)*.62)+n*130; jm=jar.max()
Z=[(2.95,[(100,1040),(560,1040),(560,1290),(100,1290)]),(3.3,[(560,1040),(720,1060),(720,1290),(560,1290)]),(3.65,[(210,780),(580,780),(580,1010),(210,1010)]),(3.95,[(765,770),(890,770),(890,1000),(765,1000)]),(4.15,[(765,1030),(890,1030),(890,1230),(765,1230)]),(4.4,[(645,650),(800,650),(800,960),(645,960)]),(4.7,[(270,550),(680,550),(680,740),(270,740)]),(5.0,[(60,1090),(240,1090),(240,1330),(60,1330)]),(5.15,[(720,1150),(1075,1150),(1075,1370),(720,1370)])]
M=[]
for t,p in Z:
  m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.array(p)],1);M.append((t,cv2.GaussianBlur(m,(0,0),26)[...,None]))
sis=(5.2,np.ones((H,W,1),np.float32))
def nyala(x): return 0 if x<0 else(.75 if x<.05 else .2 if x<.11 else .85 if x<.17 else .5 if x<.22 else 1)
for i in range(J,240,4):
  t=i/30;u=ss(0.1,2.7,t)*1.08*jm;m=ss(-40,40,u-jar)[...,None];f=A*(1-m)+B*m
  gar=np.exp(-((u-jar)/16)**2)[...,None]*(1 if .1<t<2.7 else 0)*np.clip((2.7-t)*2,0,1);f=f+gar*np.array([.18,.5,.95],np.float32)*.8
  w=np.zeros((H,W,1),np.float32)
  for tt,mk in M: w=np.maximum(w,mk*nyala(t-tt))
  w=np.maximum(w,ss(4.6,6.0,t)); f=f*(1-w)+C*w
  gl=.10*ss(5,6.2,t); 
  if gl>0: b=cv2.GaussianBlur(np.clip(cv2.resize(C,(270,480))-.72,0,1),(0,0),9);f=f+cv2.resize(b,(W,H))*gl*2.2
  z=1+.075*ss(0,8.6,t);f=cv2.warpAffine(np.clip(f,0,1),np.float32([[z,0,540*(1-z)],[0,z,1000*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC)
  cv2.imwrite(f'f/K4_{i:04d}.jpg',np.clip(f*255,0,255).astype(np.uint8),[1,95])
