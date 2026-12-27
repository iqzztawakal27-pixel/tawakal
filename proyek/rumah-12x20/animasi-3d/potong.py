import cv2,numpy as np,json
G=cv2.imread('/home/user/tawakal/proyek/rumah-12x20/gambar/G1.png');H,W=G.shape[:2]
rng=np.random.default_rng(7)
# komponen: nama, poligon (piksel G1), jumlah pecahan, urutan rakit, maju(z), tebal
K=[
('lantai',[(40,906),(90,888),(140,856),(160,846),(492,846),(492,882),(470,890),(466,906)],5,0,0,14),
('kiri',[(50,686),(162,700),(164,848),(140,858),(90,888),(66,888),(50,850)],1,1,10,26),
('dalam',[(160,700),(376,706),(376,840),(164,850)],1,1,-40,12),
('pintu',[(376,706),(478,700),(478,848),(376,848)],1,2,-6,14),
('kananbawah',[(514,690),(607,690),(607,850),(514,850)],1,2,0,22),
('batu',[(374,638),(507,633),(515,648),(515,850),(477,850),(477,700),(461,682),(374,684)],24,3,14,30),
('dalam2',[(146,668),(146,585),(160,560),(200,536),(250,529),(300,534),(345,548),(374,570),(382,592),(382,638),(374,638),(374,664)],1,3,-30,12),
('fasad2',[(120,513),(411,486),(426,516),(426,640),(374,638),(374,684),(120,694)],1,4,20,30),
('kanopi',[(64,688),(461,681),(479,700),(479,722),(376,712),(160,716),(64,702)],1,5,34,18),
('jendela',[(514,526),(590,524),(590,661),(514,661)],1,6,-4,10),
('bilah',[(440,637),(440,485),(446,464),(462,448),(484,442),(506,447),(522,462),(530,485),(530,506),(515,508),(515,637)],10,7,-8,12),
('menara',[(400,426),(553,408),(560,404),(590,470),(608,424),(608,690),(514,690),(507,633),(426,640),(426,516),(411,486),(400,470)],3,6,4,26),
('dalam3',[(222,440),(404,425),(404,490),(222,506)],1,8,-24,12),
('kaca3',[(133,486),(402,458),(421,484),(421,500),(411,488),(133,516)],4,9,24,6),
('atapkanan',[(449,404),(570,389),(574,394),(579,411),(598,410),(599,425),(608,425),(608,440),(590,476),(560,410),(553,410),(449,424)],1,10,18,20),
('atap',[(179,412),(438,378),(452,412),(447,421),(402,430),(360,440),(224,468),(186,432)],1,11,36,16),
]
prio=['lantai','dalam','pintu','kiri','kananbawah','menara','atapkanan','dalam3','fasad2','dalam2','batu','kanopi','bilah','jendela','kaca3','atap']
D={k[0]:k for k in K};lab=np.zeros((H,W),int)-1
for i,n in enumerate(prio):
  m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(D[n][1],np.int32)],1);lab[m>0]=i
# tanaman di atap/balkon tampak di luar siluet: biarkan ikut taman
def grab(poly):
  m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(poly,np.int32)],1);return m
rumah=(lab>=0).astype(np.uint8)
hsv=cv2.cvtColor(G,cv2.COLOR_BGR2HSV)
hijau=((hsv[...,0]>22)&(hsv[...,0]<95)&(hsv[...,1]>70)&(hsv[...,2]<150)).astype(np.uint8)
def tan(poly): 
  m=grab(poly)&hijau; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); return cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
taman=tan([(70,770),(156,770),(156,856),(70,856)])|tan([(354,820),(402,820),(402,880),(352,880)])|tan([(476,730),(580,730),(610,850),(476,856)])|tan([(552,610),(690,610),(690,850),(552,850)])
hj2=((hsv[...,0]>14)&(hsv[...,0]<95)&(hsv[...,1]>55)&(hsv[...,2]<215)).astype(np.uint8)
pohon=grab([(552,690),(556,650),(590,612),(640,608),(674,640),(692,680),(676,715),(640,745),(628,850),(612,850),(616,740),(575,712)])&hj2
pohon=cv2.morphologyEx(cv2.morphologyEx(pohon,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
batas=grab([(490,845),(560,842),(580,800),(612,785),(640,782),(672,795),(694,845),(694,878),(716,884),(716,911),(466,911),(470,888),(492,882)])|grab([(612,742),(640,742),(630,800),(622,800)])
taman=tan([(70,770),(156,770),(156,856),(70,856)])|tan([(354,820),(402,820),(402,880),(352,880)])|tan([(476,730),(580,730),(610,850),(476,856)])|pohon|batas
G2=cv2.inpaint(G,cv2.dilate(taman&rumah,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA)
out=[]
atl=[]
yy,xx=np.mgrid[:H,:W]
pid=0
for i,n in enumerate(prio):
  _,_,nc,od,z,t=D[n];m=lab==i
  ys,xs=np.where(m); pts=np.c_[xs,ys].astype(np.float32)
  if nc>1:
    asp=np.array({'bilah':[1,.02],'kaca3':[1,.05],'lantai':[.05,1],'menara':[.02,1]}.get(n,[1,1.5]))
    _,_,c=cv2.kmeans((pts*asp).astype(np.float32),nc,None,(3,40,.5),2,cv2.KMEANS_PP_CENTERS)
    c=c+(rng.normal(0,3,c.shape) if n=='batu' else 0); l=np.argmin((((pts*asp)[:,None]-c[None])**2).sum(-1),1)
  else: l=np.zeros(len(pts),int)
  for k in range(nc):
    q=np.zeros((H,W),np.uint8);q[ys[l==k],xs[l==k]]=1
    # +1px agar sambungan rapat
    q=cv2.dilate(q,np.ones((4,4),np.uint8))&rumah
    cs,hi=cv2.findContours(q,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for ci,c in enumerate(cs):
      if hi[0][ci][3]>=0: continue
      lb=[cv2.approxPolyDP(cs[j],.7,True)[:,0,:].tolist() for j in range(len(cs)) if hi[0][j][3]==ci and cv2.contourArea(cs[j])>150]
      if cv2.contourArea(c)<60: continue
      a=cv2.approxPolyDP(c,.7,True)[:,0,:].tolist()
      if len(a)<3: continue
      mm=np.zeros((H,W),np.uint8);cv2.fillPoly(mm,[np.array(a)],1)
      col=[float(v) for v in cv2.mean(G2,mm)[:3]][::-1]
      M=cv2.moments(np.array(a));cx,cy=M['m10']/M['m00'],M['m01']/M['m00']
      out.append(dict(n=n,p=a,h=[x for x in lb if len(x)>2],c=[cx,cy],o=od,z=z,t=t,w=col,a=M['m00']))
json.dump(out,open('aset/keping.json','w'));print(len(out),'keping')
cs,_=cv2.findContours(cv2.morphologyEx(rumah,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
json.dump(cv2.approxPolyDP(max(cs,key=cv2.contourArea),1,True)[:,0,:].tolist(),open('aset/siluet.json','w'))
cv2.imwrite('aset/rumah.png',G2)
# versi lampu mati: redam cahaya hangat, geser ke biru
f=G.astype(np.float32)/255
def mati(f):
  Y=f@np.array([.114,.587,.299],np.float32); hangat=np.clip((f[...,2]-f[...,0])*1.8,0,1)
  hangat=cv2.GaussianBlur(hangat,(0,0),3)
  Yn=Y*(1-.55*hangat)*1.12
  g=np.dstack([Yn*1.12,Yn*1.0,Yn*.93]); k=(.5*(1-hangat))[...,None]
  return np.clip(g*(1-k)+f*.92*k,0,1)
cv2.imwrite('aset/rumah_mati.png',(mati(G2.astype(np.float32)/255)*255).astype(np.uint8))
cv2.imwrite('aset/G1_mati.png',(mati(f)*255).astype(np.uint8))
cv2.imwrite('aset/taman.png',taman*255)
# latar perspektif dari HDRI
P=cv2.imread('hdri/bryanston_park_sunrise.jpg');ph,pw=P.shape[:2]
def persp(yaw,w,h,fpx,cx,cy):
  y,x=np.mgrid[:h,:w].astype(np.float32);X=(x-cx)/fpx;Y=(cy-y)/fpx
  lon=np.arctan2(X,1)+np.radians(yaw);la=np.arctan2(Y,np.sqrt(1+X*X))
  return cv2.remap(P,((lon/(2*np.pi)+.5)%1*pw).astype(np.float32),((.5-la/np.pi)*ph).astype(np.float32),cv2.INTER_AREA if fpx<800 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
for y in(-20,20,60,100): cv2.imwrite(f'lat{y}.jpg',cv2.resize(persp(y,1080,1920,1650,540,1155),(360,640)))
L=persp(58,2000,2600,1650,1000,1400).astype(np.float32)/255
yy2=np.mgrid[:2600,:2000][0].astype(np.float32);lg=np.clip((1430-yy2)/160,0,1)[...,None]
L=np.clip(L**(1.05+.95*lg)*(1.25-.38*lg),0,1);gr=L.mean(2,keepdims=True);L=np.clip(gr+(L-gr)*1.45,0,1)*255
cv2.imwrite('aset/lahan.jpg',L.astype(np.uint8));cv2.imwrite('aset/lahan_blur.jpg',cv2.GaussianBlur(L,(0,0),12).astype(np.uint8))
warna=np.zeros_like(G)
for k in out: cv2.fillPoly(warna,[np.array(k['p'])],rng.integers(60,255,3).tolist())
s=np.hstack([cv2.resize(x,(480,853)) for x in(cv2.addWeighted(G,.45,warna,.55,0),G2,cv2.imread('aset/G1_mati.png'))])
cv2.imwrite('cek1.jpg',s);cv2.imwrite('cek2.jpg',np.hstack([cv2.imread(f'lat{y}.jpg') for y in(-20,20,60,100)]))
for n in('rumah','rumah_mati'):
  im=cv2.resize(cv2.imread(f'aset/{n}.png'),(1440,2560),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(im,(0,0),2);cv2.imwrite(f'aset/{n}2.jpg',cv2.addWeighted(im,1.5,b,-.5,0),[1,95])
im=cv2.resize(G,(1440,2560),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(im,(0,0),2);cv2.imwrite('aset/asli2.jpg',cv2.addWeighted(im,1.5,b,-.5,0),[1,95])
a=cv2.GaussianBlur(cv2.resize(taman*255,(1440,2560)),(0,0),1.2);m2=cv2.resize(cv2.imread('aset/G1_mati.png'),(1440,2560),interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite('aset/taman2.png',np.dstack([m2,a]))

ar=cv2.GaussianBlur(cv2.resize(cv2.erode(rumah,np.ones((2,2),np.uint8))*255,(1440,2560)),(0,0),1)
cv2.imwrite('aset/utuh.png',np.dstack([cv2.imread('aset/rumah_mati2.jpg'),ar]))
