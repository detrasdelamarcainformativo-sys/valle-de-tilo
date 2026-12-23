"""Música y efectos sintetizados desde cero: no hay canciones ni muestras de terceros, así que no hay licencias que pagar."""
import numpy as np, random
SR=48000
def nota(m): return 440*2**((m-69)/12)
def T(d): return np.arange(int(d*SR))/SR
def marimba(m,d=1.1,v=1.):
    t=T(d);f=nota(m); return v*(np.sin(2*np.pi*f*t)*np.exp(-t*5)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*16)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*34))*np.minimum(1,t*400)
def caja(m,d=2.2,v=1.):   # cajita de música
    t=T(d);f=nota(m); return v*(np.sin(2*np.pi*f*t)*np.exp(-t*2.6)+.4*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*6)+.15*np.sin(2*np.pi*f*5.9*t)*np.exp(-t*13))*np.minimum(1,t*300)
def colchon(ms,d,v=1.):
    t=T(d); e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6); return v*e*sum(np.sin(2*np.pi*nota(m)*t*q+m)*(1/k) for m in ms for q,k in((1,1),(1.003,1.4),(2,5)))/len(ms)
def bajo(m,d=.5,v=1.): t=T(d); return v*np.sin(2*np.pi*nota(m)*t+.25*np.sin(4*np.pi*nota(m)*t))*np.exp(-t*4)*np.minimum(1,t*200)
def shaker(v=1.,r=np.random.default_rng(1)): t=T(.07); x=r.standard_normal(len(t)); return v*np.diff(x,prepend=0)*np.exp(-t*60)
def mete(b,x,t,g=1.):
    i=int(t*SR); 
    if i<len(b): n=min(len(x),len(b)-i); b[i:i+n]+=x[:n]*g
# acordes: (bajo, notas)
AC=dict(alegre=[(48,(60,64,67)),(53,(60,65,69)),(55,(59,62,67)),(48,(60,64,67)),(45,(60,64,69)),(53,(60,65,69)),(55,(59,62,67)),(48,(60,64,67))],
        duda=[(45,(60,64,69)),(52,(59,64,67)),(53,(60,65,69)),(55,(59,62,67))], calma=[(53,(60,65,69)),(48,(60,64,67)),(53,(60,65,72)),(55,(59,62,67))],
        magica=[(48,(60,64,67)),(52,(59,64,67)),(53,(60,65,69)),(55,(62,65,71))])
BPM=dict(alegre=112,duda=88,calma=66,magica=84)
ESC=(60,62,64,67,69,72,74,76,79)
def musica(animo,d,semilla):
    R=random.Random(f'{semilla}{animo}'); n=60/BPM[animo]; b=np.zeros(int((d+3)*SR)); ac=AC[animo]; t=0; k=0
    motivo=[(R.choice((0,.5,1)) ,R.randrange(3,8)) for _ in range(4)]; idx=4
    while t<d:
        ba,ch=ac[k%len(ac)]
        if animo in('alegre','duda'):
            for q in(0,2): mete(b,bajo(ba-(12 if q else 0)+ (7 if q else 0)),t+q*n,.42)
            for q in(1,3):
                for m in ch: mete(b,marimba(m,.5),t+q*n,.10)
            if animo=='alegre':
                for q in range(8): mete(b,shaker(),t+q*n/2,.035 if q%2 else .02)
        else:
            mete(b,colchon([ba]+list(ch),4*n+.5),t,.20)
            for q in range(4 if animo=='calma' else 8): mete(b,caja(ch[(q*2+q//3)%3]+12,2.),t+q*n*(1 if animo=='calma' else .5),.055)
        pat=[0,1,2,3] if animo=='alegre' else [0,2] if animo in('duda','calma') else [0,1.5,3]
        if k%4!=3 or animo=='alegre':
            for q in pat:
                idx=max(1,min(8,idx+R.choice((-2,-1,-1,1,1,2)))) if (k%4)!=2 else motivo[int(q)%4][1]
                m=min((x for x in ESC),key=lambda x:abs(x-ESC[idx])+(0 if (x%12) in [c%12 for c in ch] or q%2 else 1.5))
                off=.5*n if R.random()<.25 and animo=='alegre' else 0
                mete(b,(marimba(m+12,1.) if animo in('alegre','duda') else caja(m+12,2.4)),t+q*n+off,.22 if animo!='calma' else .13)
        t+=4*n; k+=1
    b=b[:int(d*SR)]; f=min(len(b)//2,int(.5*SR)); b[:f]*=np.linspace(0,1,f); b[-f:]*=np.linspace(1,0,f); return b
def tema(d=6.):   # sintonía fija de la serie
    n=60/126; b=np.zeros(int(d*SR)); 
    for q,m in((0,67),(.5,69),(1,72),(2,76),(3,74),(3.5,72),(4,69),(5,72),(6,67),(7,79),(8,84)): mete(b,marimba(m,1.2),q*n,.30); mete(b,caja(m+12,2.),q*n,.09)
    for q,ch in((0,(48,60,64,67)),(2,(53,60,65,69)),(4,(53,60,65,69)),(6,(55,59,62,67)),(8,(48,60,64,67))):
        mete(b,bajo(ch[0],.9),q*n,.45)
        for m in ch[1:]: mete(b,marimba(m,.8),(q+1)*n if q<8 else q*n,.12)
    return b
def ruido(d,lo,hi,s=3):
    x=np.random.default_rng(s).standard_normal(int(d*SR)); F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=np.exp(-((np.log(f+1)-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2); x=np.fft.irfft(F,len(x)); return x/np.abs(x).max()
def sfx(n):
    if n=='pop': t=T(.14); return .5*np.sin(2*np.pi*(380*t+2600*t*t))*np.exp(-t*26)
    if n=='brillo':
        b=np.zeros(int(1.8*SR)); [mete(b,caja(m,1.4),i*.07,.16) for i,m in enumerate((84,88,91,96,100,103))]; return b
    if n=='apagar': t=T(.7); return .3*np.sin(2*np.pi*(620*t-330*t*t))*np.exp(-t*3.2)*(1+.3*np.sin(2*np.pi*17*t))
    if n=='boing': t=T(.5); return .35*np.sin(2*np.pi*(190*t)+6*np.sin(2*np.pi*9*t)*np.exp(-t*5))*np.exp(-t*6)
    if n=='fiu': t=T(.5); return ruido(.5,500,3500)*np.sin(np.pi*t/.5)**2*.22
    if n=='inhalar': t=T(3.); return ruido(3.,900,4200)*(t/3)**1.2*np.minimum(1,(3-t)/.25)*.10
    if n=='soplar': t=T(3.6); return ruido(3.6,350,1800,5)*np.minimum(1,t/.25)*(1-t/3.6)**.8*.20
    if n=='giro': 
        b=np.zeros(int(1.6*SR)); [mete(b,marimba(m,.4),i*.11,.18) for i,m in enumerate((72,76,79,84,79,76,72,76,79,84,79,76))]; return b
    if n=='farol':
        b=np.zeros(int(2.4*SR)); [mete(b,caja(m,2.2),i*.05,.2) for i,m in enumerate((72,79,88))]; return b
    if n=='gota':
        t=T(.16); return .34*np.sin(2*np.pi*(900*t+5200*t*t))*np.exp(-t*30)
    if n=='trueno':
        t=T(2.2); return ruido(2.2,45,260,7)*np.exp(-t*2.1)*np.minimum(1,t*40)*.55
    if n=='pisoton':
        t=T(.5); return .75*np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-t*11)+ruido(.5,80,500,9)*np.exp(-t*20)*.3
    if n=='rana':
        b=np.zeros(int(1.3*SR))
        for i in range(2): t=T(.42); mete(b,.3*np.sign(np.sin(2*np.pi*(150+60*t)*t))*np.sin(2*np.pi*620*t)*(np.sin(2*np.pi*34*t)>-.2)*np.sin(np.pi*t/.42)**.6,i*.62)
        return np.convolve(b,np.ones(9)/9,'same')
    if n=='tambor':
        b=np.zeros(int(1.6*SR)); t=T(.4); x=.6*np.sin(2*np.pi*(150*t-50*t*t))*np.exp(-t*13); [mete(b,x,q) for q in(0,.3,.6,.75,.9)]; return b
    if n=='pensar':
        b=np.zeros(int(3.2*SR)); [mete(b,marimba(m,.5),i*.5,.13) for i,m in enumerate((72,76,74,77,76,79))]; return b
    if n=='pasos':
        b=np.zeros(int(1.4*SR)); t=T(.16); x=.4*np.sin(2*np.pi*(120*t-90*t*t))*np.exp(-t*30); [mete(b,x,i*.28) for i in range(5)]; return b
    if n=='lluvia':
        return ruido(4.,1400,9000,21)*.028+ruido(4.,300,1200,22)*.012
    if n=='grillos':
        t=T(4.); return .022*np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*27*t)>0)*(np.sin(2*np.pi*1.1*t)>.25)
    raise KeyError(n)
