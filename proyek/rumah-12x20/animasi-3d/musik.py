import numpy as np,wave
from scipy.signal import butter,sosfilt
S=48000;D=22.6;N=int(S*D);rng=np.random.default_rng(1);o=np.zeros((N+S*4,2))
BT=60/124.5;b0=1.31;bar=4*BT
def add(t,x,g=1,p=0):
  i=int(t*S)
  if i<0:x=x[-i:];i=0
  x=x[:len(o)-i];o[i:i+len(x),0]+=x*g*(1-max(0,p));o[i:i+len(x),1]+=x*g*(1+min(0,p))
T=lambda d:np.arange(int(S*d))/S
def F(x,a,b=None,k='lowpass'):return sosfilt(butter(2,[a,b] if b else a,k if not b else 'bandpass',fs=S,output='sos'),x)
def kick():t=T(.32);return np.sin(2*np.pi*(48*t+ (150/28)*(1-np.exp(-28*t))))*np.exp(-9*t)
def clap():t=T(.2);return F(rng.normal(size=len(t)),900,4500)*np.exp(-22*t)
def hat(d=.05):t=T(d);return F(rng.normal(size=len(t)),7500,None,'highpass')*np.exp(-t/d*4)
def nada(f,d,h=6,a=.01,r=4):t=T(d);return sum(np.sin(2*np.pi*f*k*t+k)/k**1.5 for k in range(1,h))*np.minimum(t/a,1)*np.exp(-r*t/d)
hz=lambda m:440*2**((m-69)/12)
ch=[[57,60,64,67],[53,57,60,64],[48,55,60,64],[55,59,62,67]]
for b in range(-1,11):
  t0=b0+b*bar;c=ch[(b+1)%4]
  for m in c:
    for det in(-.06,.06): add(t0,F(nada(hz(m+det),bar*1.1,8,.25,1.2),1400),.035,det*8)
  if b>=0 and b!=3:
    for k in range(4): add(t0+k*BT,kick(),.55); add(t0+(k+.5)*BT,hat(),.09,.3)
    if b>=1:
      add(t0+BT,clap(),.2);add(t0+3*BT,clap(),.2)
    for k in range(8): add(t0+k*BT/2,F(nada(hz(c[0]-24),BT*.45,5,.005,3),420),.26 if k%2 else .1)
  if b>=0:
    for k in range(8): add(t0+k*BT/2,nada(hz(c[[0,2,1,3,2,1,3,2][k]]+12),.5,4,.004,6),.05,(k%3-1)*.4)
def des(d,a,b):t=T(d);x=rng.normal(size=len(t));y=F(x,a,b);return y*np.sin(np.pi*t/d)**2
add(3.6,des(.6,500,3500),.3);t=T(.18);add(4.55,(np.sin(2*np.pi*95*t)+.5*F(rng.normal(size=len(t)),700))*np.exp(-28*t),.5);add(2.9,des(.7,500,4000),.35);add(7.55,des(.62,400,5000),.7);add(7.95,des(1.1,250,1800),.28)
IM=b0+4*bar; t=T(2.2)
add(IM,np.sin(2*np.pi*(34*t+(90/9)*(1-np.exp(-9*t))))*np.exp(-2.4*t),.95);add(IM,F(rng.normal(size=len(t)),1800)*np.exp(-4*t),.8);add(IM+.05,F(rng.normal(size=len(t)),3000,9000)*np.exp(-6*t),.12)
import json
W=lambda k:IM+(k-.456)*3*bar/(8-.456) # waktu klip K3 -> waktu video
def tik(x,g,f=1):
  t=T(.09);add(x,(F(rng.normal(size=len(t)),1500,5000)+.35*np.sin(2*np.pi*rng.uniform(400,1300)*f*t))*np.exp(-45*t),g,rng.uniform(-.6,.6))
for i in range(38): tik(IM+.55+rng.random()**.7*1.0,.05+.1*rng.random()) # serpihan jatuh
add(W(1.55),des(1.0,2500,8000),.12)
for i in range(4): add(W(1.6+.12*i),nada(hz(76+[0,3,7,12][i]),.6,3,.004,5),.04)
for k,g in((2.34,.35),(2.97,.6),(3.30,.4),(3.60,.65),(4.02,.4),(4.23,.5),(4.60,.3),(4.86,.5)): # bagian rumah mendarat
  t=T(.35);add(W(k),np.sin(2*np.pi*(55*t+(50/22)*(1-np.exp(-22*t))))*np.exp(-13*t)+.6*F(rng.normal(size=len(t)),1300)*np.exp(-26*t),g);add(W(k)-.28,des(.3,500,3000),.14)
for i in range(24): tik(W(2.95+.62*i/24),.12)
for i in range(10): tik(W(4.26+.045*i),.15,.6)
t=T(1.0);R=b0+6*bar;add(R,np.sin(2*np.pi*(42*t+(70/14)*(1-np.exp(-14*t))))*np.exp(-5*t),.75);add(R,F(rng.normal(size=len(t)),1500)*np.exp(-11*t),.5)
K4=b0+6.5*bar;sk=4.5*bar/8;add(K4,des(2.4,300,2500),.22)
for x in(2.95,3.3,3.65,3.95,4.15,4.4,4.7,5.0,5.15):
  t=T(.03);add(K4+x*sk,F(rng.normal(size=len(t)),2000,7000)*np.exp(-160*t),.5);add(K4+x*sk,nada(hz(84+int(x*2)%5),.7,3,.003,6),.045)
o=o[:N];e=np.ones(N);e[-S:]=np.linspace(1,0,S)**1.3;o*=e[:,None];o=np.tanh(o*1.1);o/=abs(o).max()*1.06
w=wave.open('musik.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(S);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
