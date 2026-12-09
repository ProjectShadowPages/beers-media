import numpy as np, subprocess
SR=44100; rng=np.random.default_rng(7)
def note(m): return 440*2**((m-69)/12)
def add(out,t,x,g):
    s=int(t*SR)
    if s>=len(out) or s<0: return
    n=min(len(x),len(out)-s); out[s:s+n]+=g*x[:n]
def piano(f,dur):
    n=int(dur*SR); t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*k*(1+0.0004*k*k)*t)*np.exp(-t*(1.2+0.9*k))/k**1.3 for k in range(1,8))
    a=int(0.004*SR); s[:a]*=np.linspace(0,1,a); return s
def keys(f,dur):  # electric-piano/lofi
    n=int(dur*SR); t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t+1.2*np.sin(2*np.pi*f*t)*np.exp(-t*4))*np.exp(-t*1.5)
    s*=1+0.15*np.sin(2*np.pi*5*t); a=int(0.01*SR); s[:a]*=np.linspace(0,1,a); return s
def bass(f,dur):
    n=int(dur*SR); t=np.arange(n)/SR
    s=np.tanh(2*np.sin(2*np.pi*f*t))*np.exp(-t*2.5); a=int(0.005*SR); s[:a]*=np.linspace(0,1,a); return s
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR; f=45+90*np.exp(-t*28); return np.sin(2*np.cumsum(np.pi*f)/SR)*np.exp(-t*8)
def snare():
    n=int(0.2*SR); t=np.arange(n)/SR; return (rng.normal(0,1,n)*0.6+np.sin(2*np.pi*190*t))*np.exp(-t*18)
def clap():
    n=int(0.15*SR); t=np.arange(n)/SR; x=rng.normal(0,1,n)*np.exp(-t*25)
    return x+0.6*np.roll(x,int(0.01*SR))
def hat(): n=int(0.05*SR); return rng.normal(0,1,n)*np.exp(-np.arange(n)/SR*80)*0.3
def finish(out,name,length,noise=0):
    out=out[:int(length*SR)]
    if noise: out+=rng.normal(0,noise,len(out))*np.abs(np.sin(np.arange(len(out))/SR*37))**8+rng.normal(0,noise/6,len(out))
    e=np.ones(len(out)); a=int(1.0*SR); r=int(2.5*SR); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r); out*=e
    out/=np.max(np.abs(out))*1.1
    st=np.stack([out,np.roll(out,int(0.01*SR))],1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-16','-b:a','192k',name],input=(st*32767).astype('<i2').tobytes(),check=True)
L=52
# A: Lo-fi, swung, warm keys, vinyl crackle (Dm7 G7 Cmaj7 Am7)
out=np.zeros(int((L+3)*SR)); bpm=78; b=60/bpm; t0=0; i=0
prog=[[50,53,57,60],[55,59,62,65],[48,52,55,59],[45,48,52,55]]
while t0<L:
    ch=prog[i%4]
    for m in ch[1:]: add(out,t0+0.02*rng.random(),keys(note(m+12),4*b),0.18)
    add(out,t0+2.6*b,keys(note(ch[2]+12),1.4*b),0.12)
    add(out,t0,bass(note(ch[0]-12),1.8*b),0.4); add(out,t0+2.5*b,bass(note(ch[0]-12),1.2*b),0.3)
    for k in range(4):
        add(out,t0+k*b,kick() if k in(0,2) else snare(),0.5 if k in(0,2) else 0.25)
        add(out,t0+k*b+b*0.66,hat(),0.6)
    t0+=4*b; i+=1
finish(out,'own-04-lofi.mp3',L,noise=0.02)
# B: Upbeat, punchy, minor key, claps (Am F C G), 124 bpm
out=np.zeros(int((L+3)*SR)); bpm=124; b=60/bpm; t0=0; i=0
prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
while t0<L:
    ch=prog[i%4]
    for k in range(8):
        add(out,t0+k*b/2,bass(note(ch[0]-24),b/2*0.9),0.45)
    for k,(m) in enumerate([0,1,2,1,2,1,0,2]):
        add(out,t0+k*b/2,piano(note(ch[m]+12),b),0.16)
    for k in range(4):
        add(out,t0+k*b,kick(),0.6)
        if k in(1,3): add(out,t0+k*b,clap(),0.22)
        add(out,t0+k*b+b/2,hat(),0.8)
    t0+=4*b; i+=1
finish(out,'own-05-upbeat.mp3',L)
# C: Solo piano, story-like, no drums (C Em/B Am F G), 70 bpm, broken chords
out=np.zeros(int((L+3)*SR)); bpm=70; b=60/bpm; t0=0; i=0
prog=[[48,55,64],[47,55,64],[45,52,60],[41,48,57],[43,50,59]]
mel=[76,74,72,71,72,74,76,79]
while t0<L:
    ch=prog[i%5]
    for k,m in enumerate([ch[0],ch[1],ch[2],ch[1]]*2):
        add(out,t0+k*b/2,piano(note(m),2.5),0.22)
    add(out,t0,piano(note(mel[i%8]),3.5),0.3)
    t0+=4*b; i+=1
finish(out,'own-06-piano.mp3',L)
