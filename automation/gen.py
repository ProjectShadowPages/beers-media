import numpy as np, subprocess, sys
SR=44100
def note(f): return 440*2**((f-69)/12)
def env(n,a,r):
    e=np.ones(n); a=int(a*SR); r=int(r*SR)
    if a: e[:a]=np.linspace(0,1,a)
    if r: e[-r:]*=np.linspace(1,0,r)
    return e
def pad(freqs,dur):
    t=np.arange(int(dur*SR))/SR; s=np.zeros_like(t)
    for f in freqs:
        for d in (-0.15,0,0.15):
            s+=np.sin(2*np.pi*f*(1+d/100)*t)+0.3*np.sin(2*np.pi*2*f*(1+d/100)*t)
    return s/len(freqs)/4*env(len(t),0.6,0.8)
def pluck(f,dur,bright=1.0):
    n=int(dur*SR); t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+k*2/bright))/k for k in range(1,6))
    return s*env(n,0.005,0.05)
def kick(dur=0.35):
    n=int(dur*SR); t=np.arange(n)/SR
    f=50+80*np.exp(-t*30); ph=2*np.cumsum(np.pi*f)/SR
    return np.sin(ph)*np.exp(-t*9)
def hat(dur=0.08):
    n=int(dur*SR); return np.random.default_rng(1).normal(0,1,n)*np.exp(-np.arange(n)/SR*60)*0.15
def add(out,t,x,g):
    s=int(t*SR)
    if s>=len(out): return
    n=min(len(x),len(out)-s); out[s:s+n]+=g*x[:n]
def track(name,bpm,prog,arp,length=52,drums=True,bright=1.0):
    beat=60/bpm; bar=4*beat; out=np.zeros(int((length+2)*SR))
    i=0; t0=0.0
    while t0<length:
        ch=prog[i%len(prog)]
        add(out,t0,pad([note(m) for m in ch],bar+0.8),0.5)
        for k in range(8):
            m=ch[arp[k%len(arp)]]+12; tt=t0+k*beat/2
            add(out,tt,pluck(note(m),beat*0.9,bright),0.22)
        add(out,t0,pluck(note(ch[0]-12),bar*0.9,0.5),0.35)
        if drums and i>=1:
            for k in range(4):
                add(out,t0+k*beat,kick(),0.55)
                add(out,t0+k*beat+beat/2,hat(),1.0)
        t0+=bar; i+=1
    out=out[:int(length*SR)]
    out*=env(len(out),1.0,2.5); out/=np.max(np.abs(out))*1.12
    st=np.stack([out,np.roll(out,int(0.012*SR))],1)
    raw=(st*32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-af','aecho=0.6:0.5:60|120:0.25|0.15,loudnorm=I=-16','-b:a','192k',name],input=raw,check=True)
# A: warm, mid-tempo (C - G - Am - F)
track('own-01-warm.mp3',100,[[60,64,67],[55,59,62],[57,60,64],[53,57,60]],[0,1,2,1,0,2,1,2])
# B: upbeat, brighter (D - A - Bm - G)
track('own-02-bright.mp3',118,[[62,66,69],[57,61,64],[59,62,66],[55,59,62]],[0,2,1,2,0,1,2,1],bright=1.6)
# C: calm, story-like, no drums (Am - F - C - G)
track('own-03-calm.mp3',84,[[57,60,64],[53,57,60],[48,52,55],[55,59,62]],[0,1,2,1],drums=False)
