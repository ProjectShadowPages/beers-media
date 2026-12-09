import numpy as np, subprocess
exec(open('gen2.py').read().split('L=46')[0])
def saw(f,n):
    t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,12))
def guitar(root,dur,palm=False,drive=6):
    n=int(dur*SR); t=np.arange(n)/SR
    s=saw(note(root),n)+saw(note(root+7),n)*0.8+saw(note(root+12),n)*0.5
    s+=0.6*(saw(note(root)*1.004,n)+saw(note(root+7)*0.996,n))
    s=np.tanh(drive*s/4)
    s*=np.exp(-t*(14 if palm else 0.6)); a=int(0.004*SR); s[:a]*=np.linspace(0,1,a)
    # simple low-pass
    k=np.ones(6)/6; return np.convolve(s,k,'same')
def crash():
    n=int(1.2*SR); return rng.normal(0,1,n)*np.exp(-np.arange(n)/SR*3)*0.5
def rock(name,bpm,riff,L=52,drive=6):
    out=np.zeros(int((L+3)*SR)); b=60/bpm; t0=0; i=0
    while t0<L:
        root,pattern=riff[i%len(riff)]
        if i%4==0: add(out,t0,crash(),0.35)
        for k,step in enumerate(pattern):   # 8 eighth notes
            tt=t0+k*b/2
            if step=='P': add(out,tt,guitar(root,b/2,True,drive),0.22)
            elif step=='O': add(out,tt,guitar(root,b*1.9,False,drive),0.2)
            add(out,tt,bass(note(root-12),b/2*0.95),0.35)
            add(out,tt,hat(),0.9)
        for k in range(4):
            add(out,t0+k*b,kick(),0.65)
            if k in(1,3): add(out,t0+k*b,snare(),0.5)
        add(out,t0+3.5*b,kick(),0.5)
        t0+=4*b; i+=1
    finish(out,name,L)
# Rock 1: driving, E A D B (classic rock)
rock('own-07-rock.mp3',132,[(40,'PPPPOPPP'),(45,'PPPPOPPP'),(38,'PPPPOPPP'),(47,'OPPPOPPP')])
# Rock 2: heavier, slower, minor riffs (E G A C) more drive
rock('own-08-hardrock.mp3',112,[(40,'OPPOPPOP'),(43,'OPPOPPOP'),(45,'OPPOPPOP'),(36,'OPPOOPPP')],drive=10)
