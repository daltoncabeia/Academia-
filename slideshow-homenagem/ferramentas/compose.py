# Original solemn/ceremonial background score, 88 s, synthesised from scratch.
import numpy as np, wave
SR=44100; DUR=100.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N)
def hz(m): return 440*2**((m-69)/12)
def add(sig,start,pan=0.0,gain=1.0):
    i=int(start*SR); j=min(N,i+len(sig)); s=sig[:j-i]*gain
    L[i:j]+=s*np.sqrt((1-pan)/2); R[i:j]+=s*np.sqrt((1+pan)/2)

def piano(m,dur=3.0,vel=1.0):
    t=np.arange(int(SR*dur))/SR; f=hz(m)
    s=sum(a*np.sin(2*np.pi*f*k*t*(1+0.0004*k*k))*np.exp(-t*(1.6+0.9*k)) for k,a in [(1,1),(2,.45),(3,.22),(4,.12),(5,.06)])
    s*=np.minimum(1,t/0.004); return s*vel
def pad(ms,dur):
    t=np.arange(int(SR*dur))/SR; s=np.zeros_like(t)
    for m in ms:
        for det in (-0.12,0,0.11):
            f=hz(m)*2**(det/12)
            s+=np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t)+0.12*np.sin(2*np.pi*3*f*t)
    env=np.minimum(1,t/1.4)*np.minimum(1,(dur-t)/1.2)
    return s*env*(1+0.08*np.sin(2*np.pi*0.2*t))/len(ms)
def bass(m,dur):
    t=np.arange(int(SR*dur))/SR; f=hz(m)
    env=np.minimum(1,t/0.3)*np.minimum(1,(dur-t)/0.8)
    return (np.sin(2*np.pi*f*t)+0.25*np.sin(2*np.pi*2*f*t))*env
def bell(m,dur=4.0):
    t=np.arange(int(SR*dur))/SR; f=hz(m)
    return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*3)+0.25*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*5))*np.exp(-t*1.2)
def timp(dur=2.5):
    t=np.arange(int(SR*dur))/SR
    return np.sin(2*np.pi*(55+20*np.exp(-t*8))*t)*np.exp(-t*2.2)

# D major, I–V/F#–vi–IV–I–V–IV–V (sus) ; one chord per 4 s, two per slide (8 s)
C={'D':[50,57,62,66,69],'A/C#':[49,57,61,64,69],'Bm':[47,54,59,62,66],'G':[43,55,59,62,67],
   'A':[45,52,57,61,64],'Em':[40,52,55,59,64],'Asus':[45,52,57,62,64]}
prog=['D','A/C#','Bm','G','D','A','G','Asus','Bm','G','D','A','Em','G','Asus','A','Bm','G','Asus','D','A/C#','Bm','G','G','D']
CH=4.0
melody={2:[(0,74),(2,73)],3:[(0,71),(2,74)],5:[(0,73),(2,76)],6:[(0,74),(1.5,71),(2.5,74)],7:[(0,76)],
        9:[(0,74),(2,79)],10:[(0,78),(2,76)],11:[(0,76),(2,73)],12:[(0,71),(2,74)],13:[(0,74),(2,79)],14:[(0,76)],15:[(0,76),(2,73)],
        16:[(0,74),(2,71)],17:[(0,71),(2,74)],18:[(0,76)],20:[(0,73),(2,76)],21:[(0,74),(2,78)],22:[(0,79),(2,78)],23:[(0,74)],24:[(0,74)]}
for k,name in enumerate(prog):
    st=k*CH; notes=C[name]; last=(k==len(prog)-1); dur=CH*(1.5 if last else 1)+0.6
    add(pad(notes[1:],dur),st,0,0.10 if k>0 else 0.07)
    add(bass(notes[0]-12 if notes[0]>45 else notes[0],dur),st,0,0.20)
    if k>=1 and not last:   # gentle arpeggio, eighth notes at 120 bpm
        pat=[notes[0]+12,notes[2]+12,notes[3]+12,notes[4]+12,notes[3]+12,notes[2]+12,notes[1]+12,notes[2]+12]
        for e,m in enumerate(pat): add(piano(m,2.5,0.9 if e%2==0 else 0.65),st+e*0.5,(-.35 if e%2 else .35),0.11)
    for off,m in melody.get(k,[]): add(piano(m,4.0),st+off,0.05,0.20); add(bell(m+12),st+off,0.1,0.035)
    if k in (8,19): add(timp(),st,0,0.35)
add(piano(62,6),prog.__len__()*CH-CH,0,0.22); add(bell(86,6),len(prog)*CH-CH,0,0.05)

# reverb: FFT convolution with decaying stereo noise
def reverb(x,seed):
    rng=np.random.default_rng(seed); n=int(SR*3.2); t=np.arange(n)/SR
    ir=rng.standard_normal(n)*np.exp(-t*2.1); ir[:int(.02*SR)]=0; ir/=np.sqrt((ir**2).sum())
    m=1<<int(np.ceil(np.log2(len(x)+n)))
    return np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(ir,m),m)[:len(x)]
L2=L*0.75+reverb(L,1)*0.55; R2=R*0.75+reverb(R,2)*0.55
t=np.arange(N)/SR; fade=np.minimum(1,t/2.0)*np.minimum(1,(DUR-t)/3.5)
out=np.stack([L2,R2],1)*fade[:,None]; out/=np.abs(out).max()/0.89
with wave.open('musica.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes())
print('ok',len(prog)*CH)
