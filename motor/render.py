"""Convierte un guion .yaml en video terminado: voces, música, animación, subtítulos y miniatura.
Uso: python3 motor/render.py episodios/ep01.yaml [--cuadros 3,20,45]  (con --cuadros solo saca fotos de prueba)"""
import sys, os, math, json, subprocess, random, argparse, multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, yaml, soundfile as sf, cairocffi as cairo
import voz, sonido, fondos
from util import *; from personajes import *; import objetos; from objetos import OBJETOS, PROP
SR=48000; FPS=30; RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
MUNDO=dict(cx=0,cy=0,z=1,luces=0,guia=0,aire=0,modo=0,lluvia=0,arcoiris=0,sacude=0)

class Pista:
    """Propiedades de un personaje a lo largo del tiempo, con transición suave."""
    def __init__(s,ini): s.k={a:[(-9.,.01,float(v))] for a,v in ini.items()}
    def pon(yo,t,dur,/,**kw):
        for a,v in kw.items(): yo.k.setdefault(a,[(-9.,.01,0.)]).append((t,max(dur,.01),float(v)))
    def en(s,t):
        r={}
        for a,l in s.k.items():
            v=l[0][2]
            for t0,d,x in l[1:]:
                if t<t0: break
                v=x if d<=.0101 else v+(x-v)*suave((t-t0)/d)
            r[a]=v
        return r
def abre(d):
    d=dict(d); o={}
    if 'cara' in d: o.update(CARAS[d.pop('cara')])
    if 'gesto' in d: o.update(GESTOS[d.pop('gesto')])
    o.update(d); return o

def construir(ep,cache):
    """Pasa del guion a una línea de tiempo exacta, medida sobre las voces reales."""
    esc=[]; T0=0.; voces=[]; efectos=[]; subs=[]
    for e in ep['escenas']:
        if 'episodio' in e: continue   # los compilados insertan episodios ya hechos (ver compilar.py)
        E=dict(fondo=e['fondo'],hora=e['hora'],tipo=e.get('tipo'),t0=T0,texto=e.get('texto'),habla=[],semillas=[],brillos=[],numeros=[],adivina=[],musica=e.get('musica'),ambiente=e.get('ambiente')); t=.35; P={}
        def hablar(q,txt,t,vel=1.):
            x=voz.decir(q,txt,cache,vel*ep.get('vel_base',1.)); d=len(x)/SR; voces.append((T0+t,x)); subs.append((T0+t,T0+t+d,txt)); n=int(SR/FPS)
            env=np.array([np.sqrt(np.mean(x[i:i+n]**2)) for i in range(0,len(x),n)]); env=np.convolve(env,[.25,.5,.25],'same'); env=np.clip((env/(np.percentile(env,92)+1e-6)-.12)/.8,0,1)
            vo=[{'a':1.,'e':.9,'i':.95,'o':.15,'u':0.}.get(c,None) for c in txt.lower().translate(str.maketrans('áéíóú','aeiou'))]; vo=[v for v in vo if v is not None] or [.5]
            E['habla'].append((t,d,q,env.tolist(),vo)); return d
        if e.get('tipo')=='titulo':
            E['dur']=6.6; P={'tilo':Pista({**NUM,**CARAS['feliz'],**GESTOS['saludar'],'x':-520,'y':900}),'pampa':Pista({**NUM,**CARAS['feliz'],**GESTOS['reposo'],'x':520,'y':900}),'chispa':Pista({**NUM,**CARAS['risa'],**GESTOS['festejo'],'x':-1300,'y':-150}),'mundo':Pista(MUNDO)}
            P['tilo'].pon(.7,.5,y=400); P['pampa'].pon(1.1,.5,y=400); P['chispa'].pon(1.4,1.6,x=620,y=-130); efectos+=[(T0+.7,'pop'),(T0+1.1,'pop'),(T0+1.4,'fiu'),(T0+3.2,'brillo')]
        elif e.get('tipo')=='final':
            P={'tilo':Pista({**NUM,**CARAS['risa'],**GESTOS['saludar'],'x':-430,'y':380}),'pampa':Pista({**NUM,**CARAS['risa'],**GESTOS['saludar'],'x':430,'y':380}),'chispa':Pista({**NUM,**CARAS['risa'],**GESTOS['saludar'],'x':0,'y':300}),'mundo':Pista({**MUNDO,'luces':7,'cy':0})}
            ds=[hablar(q,e['texto'],.5+k*.05) for k,q in enumerate(('tilo','pampa','chispa'))]; del subs[-2:]; E['dur']=.5+max(ds)+4.2; efectos.append((T0+.5+max(ds),'brillo'))
        else:
            ini=e['inicio']; P={'mundo':Pista({**MUNDO,**ini.get('mundo',{})})}
            for q in DIBUJO:
                if q in ini: P[q]=Pista({**NUM,'vueltas':0,'mareo':0,**CARAS['normal'],**GESTOS['reposo'],**abre(ini[q])})
            for q in OBJETOS:
                if q in ini: P[q]=Pista({**PROP,**ini[q]})
            for s in e['pasos']:
                t+=s.get('antes',0)
                for q,d in s.get('set',{}).items():
                    d=dict(d); du=d.pop('dur',.4)
                    if 'vueltas' in d: d['vueltas']+=round(P[q].k['vueltas'][-1][2])
                    P[q].pon(t,du,**abre(d))
                if 'sfx' in s: efectos.append((T0+t,s['sfx']))
                if 'brillos' in s: E['brillos'].append((t,s['brillos']))
                if 'numero' in s: E['numeros'].append((t,str(s['numero'])))
                if 'adivina' in s:   # pausa verdadera para que el niño conteste
                    E['adivina'].append((t,float(s['adivina']))); efectos.append((T0+t,'pensar')); t+=float(s['adivina']); continue
                if s.get('respirar'):
                    qs=[s['solo']] if s.get('solo') else [q for q in P if q in DIBUJO]; di=s.get('solo') or 'pampa'
                    P['mundo'].pon(t,.4,guia=1,modo=0,aire=0); 
                    if 'camara' in s: P['mundo'].pon(t,.9,**s['camara'])
                    for q in qs: P[q].pon(t,.4,**CARAS['calma'],**GESTOS['flor'],temblor=0)
                    t+=hablar(di,s['inhala'],t+.1,.92)+.2; efectos.append((T0+t,'inhalar'))
                    P['mundo'].pon(t,3.,aire=1); [P[q].pon(t,3.,pecho=1) for q in qs]; t+=3.2
                    P['mundo'].pon(t,.35,modo=1); [P[q].pon(t,.35,**{**CARAS['calma'],'boca':.1},**GESTOS['diente']) for q in qs]
                    t+=hablar(di,s['exhala'],t+.05,.92)+.15; efectos.append((T0+t,'soplar')); E['semillas'].append((t,qs))
                    P['mundo'].pon(t,3.4,aire=0); [P[q].pon(t,3.4,pecho=0) for q in qs]
                    if 'luz' in s and 'chispa' in P: P['chispa'].pon(t,3.,luz=s['luz'])
                    t+=3.7; P['mundo'].pon(t,.4,guia=0); continue
                if 'di' in s: t+=hablar(s['de'],s['di'],t+.08,s.get('vel',1.))+.08+s.get('pausa',ep.get('pausa_base',.32))
                else: t+=s['espera']
            E['dur']=t+.45
        E['dur']=round(E['dur']*FPS)/FPS; E['P']=P; T0+=E['dur']; esc.append(E)
    return esc,voces,efectos,subs,T0

def mezclar(ep,esc,voces,efectos,total,sal):
    n=int(total*SR); v=np.zeros(n); m=np.zeros(n); f=np.zeros(n)
    for t,x in voces: sonido.mete(v,x,t)
    for t,k in efectos: sonido.mete(f,sonido.sfx(k),t,.8)
    for i,e in enumerate(esc):
        if e['tipo']: sonido.mete(m,sonido.tema(e['dur']),e['t0']+(.3 if e['tipo']=='titulo' else 1.6),1.25)
        elif e['musica']: sonido.mete(m,sonido.musica(e['musica'],e['dur'],ep['semilla']),e['t0'])
        if e['ambiente']:
            g=sonido.sfx(e['ambiente']); t=0
            while t<e['dur']: sonido.mete(f,g,e['t0']+t,.6); t+=4
    # la música baja sola cuando alguien habla
    b=2400; env=np.array([np.abs(v[i:i+b]).max() for i in range(0,n,b)]); act=np.convolve((env>.02).astype(float),np.ones(9)/9,'same'); g=np.interp(np.arange(n),np.arange(len(act))*b,1-.62*np.clip(act*1.6,0,1))
    x=v+m*.42*g*ep.get('volumen_musica',1.)+f*.75; x=np.tanh(x*1.05)
    d=int(.017*SR); L=x+.10*np.roll(m*g,d); R=x+.10*np.roll(m*g,int(d*1.6)); sf.write(sal+'.tmp.wav',np.stack([L,R],1).astype(np.float32)*.8,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i',sal+'.tmp.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=9','-ar','48000',sal],check=True); os.remove(sal+'.tmp.wav')

def texto(c,s,x,y,tam,col,borde='FFFFFF',gb=.22,letra=None,fam='Baloo 2 ExtraBold',giro=0):
    """Texto centrado con borde. letra=(t) hace entrar las letras de a una con rebote."""
    c.select_font_face(fam); c.set_font_size(tam); an=c.text_extents(s)[4]; px=x-an/2; pal=['FF8F66','FFC94D','7ED2A6','4FA3E3','B39BE0','FF9EC4']; caps=[]
    for i,ch in enumerate(s):
        ad=c.text_extents(ch)[4]; k=1. if letra is None else rebote((letra-i*.055)/.45)
        if ch!=' ' and k>.01: caps.append((ch,px+ad/2,k,ad,i))
        px+=ad
    for paso in(0,1):
        for ch,cx,k,ad,i in caps:
            c.save(); c.translate(cx,y); c.scale(k,k); c.rotate(giro*math.sin(i*1.9)); c.new_path(); c.move_to(-ad/2,0); c.text_path(ch)
            if paso==0: c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(tam*gb); fuente(c,hx(borde)); c.stroke()
            else: fuente(c,hx(pal[i%6]) if col=='arco' else hx(col)); c.fill()
            c.restore()

class Escena:
    def __init__(s,E,W,H,num):
        s.E,s.W,s.H,s.num=E,W,H,num; s.m=H/1080; s.bg=fondos.hacer(E['fondo'],E['hora'],min(s.m,1.5)); s.mb=min(s.m,1.5); s.buf=np.zeros((H,W,4),np.uint8)
        s.sup=cairo.ImageSurface.create_for_data(memoryview(s.buf).cast('B'),cairo.FORMAT_ARGB32,W,H,W*4)
    def cuadro(s,t):
        E=s.E; w=E['P']['mundo'].en(t); W,H=s.W,s.H; k=s.m*w['z']; hw=W/2/k; hh=H/2/k
        cx=clamp(w['cx'],-fondos.W/2+hw+4,fondos.W/2-hw-4); cy=clamp(w['cy']+w['sacude']*9*math.sin(t*52),-fondos.H/2+hh+4,fondos.H/2-hh-4); q=k/s.mb
        M=np.array([[q,0,W/2-(cx+fondos.W/2)*k],[0,q,H/2-(cy+fondos.H/2)*k]],np.float32); s.sup.flush(); cv2.warpAffine(s.bg,M,(W,H),dst=s.buf,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); s.sup.mark_dirty()
        c=cairo.Context(s.sup); c.save(); c.translate(W/2,H/2); c.scale(k,k); c.translate(-cx,-cy)
        fondos.vivo_atras(c,E['fondo'],E['hora'],t,w['luces'],w['lluvia'],w['arcoiris'])
        ob={q:E['P'][q].en(t) for q in OBJETOS if q in E['P']}
        ob=dict(sorted(ob.items(),key=lambda u:u[1]['capa']))
        for q,p in ob.items():
            if p['frente']<.5: objetos.dibujar(c,q,p,t)
        st={q:E['P'][q].en(t) for q in DIBUJO if q in E['P']}; hab={}; ult=None
        for t0,d,q,env,vo in E['habla']:
            if t0-.15<=t<=t0+d+.5: ult=q
            if t0<=t<t0+d: hab[q]=(env[min(int((t-t0)*FPS),len(env)-1)],vo[min(int((t-t0)/d*len(vo)),len(vo)-1)])
        for i,(q,p) in enumerate(st.items()):   # sombras
            g=.6 if q in VUELA else 1.; llena(c,p['x'],362+(p['y']-360 if q not in VUELA else 0),128*p['s']*g,17*p['s']*g,(0,0,.1,.17))
        for i,(q,p) in enumerate(sorted(st.items(),key=lambda u:u[1]['y'] if u[0] not in VUELA else 9999)):
            ab,vo=hab.get(q,(0,.5)); ph=i*2.1+len(q)
            # mirada: hacia quien habla; quien habla mira a cámara
            if ult in st and ult!=q: dx=st[ult]['x']-p['x']; p['mx']=clamp(dx/260,-1,1); p['my']=clamp((st[ult]['y']-p['y'])/400,-.7,.7)
            else: p['mx']=.25*math.sin(t*.7+ph); p['my']=0
            if p.get('mareo',0)>.5: p['mx'],p['my']=math.cos(t*8),math.sin(t*8)
            # parpadeo irregular pero repetible
            b=(t+ph*1.3)%3.4; parp=1-abs(b-.09)/.09 if b<.18 else 0
            if q in hab and p['pecho']>.3: ab*=.8
            if E['semillas'] and p['pecho']>.05 and w['modo']>.5 and not hab.get(q): ab=max(ab,.24); vo=0
            y=p['y']-abs(math.sin(t*7.2+ph))*34*p['salto']+(math.sin(t*2.6+ph)*13 if q in VUELA else 0); x=p['x']+math.sin(t*46)*3.2*p['temblor']
            c.save(); c.translate(x,y); c.scale(p['s'],p['s'])
            v=p.get('vueltas',0); fr=v-math.floor(v)
            if .001<fr<.999: c.scale(math.cos(2*math.pi*v) or .01,1)
            c.rotate(p['rot']+(.035*math.sin(t*7.2) if q in hab else .012*math.sin(t*1.7+ph))); DIBUJO[q](c,p,t+ph,ab,vo,parp); c.restore()
        # semillas de diente de león que vuelan al soplar
        for t0,qs in E['semillas']:
            u=t-t0
            if 0<u<4.6:
                for q in qs:
                    p=st[q]; R=random.Random(q+str(t0)); ox=p['x']+(95 if q!='chispa' else 45)*p['s']; oy=p['y']-(180 if q!='chispa' else 135)*p['s']
                    for i in range(15):
                        r0=R.random()*2.2; a=u-r0; vx=R.uniform(70,210); vy=R.uniform(-130,-35); f=R.random()*6
                        if a<=0 or a>2.6: continue
                        x=ox+vx*a; y=oy+vy*a+14*math.sin(a*3+f); al=clamp(a*5)*clamp((2.6-a)); c.new_path(); c.move_to(x,y+15); c.line_to(x,y); c.set_source_rgba(1,1,1,.8*al); c.set_line_width(2.5); c.stroke()
                        for z in range(5): an=-math.pi/2+(z-2)*.42; c.new_path(); c.move_to(x,y); c.line_to(x+math.cos(an)*13,y+math.sin(an)*13); c.stroke()
        for t0,q in E['brillos']:
            u=t-t0
            if 0<u<1.5:
                ox,oy=(fondos.FAROLES[0] if q=='farol' else (st.get(q,ob.get(q))['x'],st.get(q,ob.get(q))['y']-(170 if q in st else 60)*st.get(q,ob.get(q))['s'])); R=random.Random(str(t0))
                for i in range(18):
                    a=i*.349+R.random()*.3; r=(90+R.random()*190)*(1-(1-u/1.5)**3); z=16*(1-u/1.5)*(.6+R.random()); x,y=ox+math.cos(a)*r,oy+math.sin(a)*r; c.new_path()
                    for j in range(8): b=j*math.pi/4+u*2; rr=z if j%2==0 else z*.36; c.line_to(x+math.cos(b)*rr,y+math.sin(b)*rr)
                    c.close_path(); fuente(c,hx(['FFE75A','FFFFFF','FFB3D1'][i%3])); c.fill()
        for q,p in ob.items():
            if p['frente']>=.5: objetos.dibujar(c,q,p,t)
        fondos.vivo_adelante(c,E['fondo'],E['hora'],t,w['lluvia']); c.restore()
        # --- capa fija de pantalla
        c.save(); c.translate(W/2,H/2); u=min(W/1920,H/1080) if W>H else W/1080*1.15; c.scale(u,u); alto=H/2/u
        if w['guia']>.01:
            G=w['guia']; a=w['aire']; y=-alto+(205 if W>H else 330); c.push_group(); r=88+66*a
            llena(c,0,y,r+14,r+14,(1,1,1,.22)); llena(c,0,y,r,r,hx('FFF7EA',.94))
            for z in range(40):
                if z/40<a: an=-math.pi/2+z*math.pi/20; llena(c,math.cos(an)*(r-11),y+math.sin(an)*(r-11),5.5,5.5,hx('FF9EC4' if w['modo']<.5 else '7CC2F2'))
            if w['modo']<.5: flor(c,0,y-14,44+30*a,.62+.5*a)
            else: 
                c.save(); c.translate(0,y-14); llena(c,0,0,52+26*a,52+26*a,hx('BFE3C6',.8)); diente(c,0,0,46+26*a,.15+.85*a); c.restore()
            c.pop_group_to_source(); c.paint_with_alpha(G)
        for t0,n in E.get('numeros',[]):
            u=t-t0
            if 0<u<1.15: k=rebote(u/.3)*(1-suave((u-.95)/.2)); c.save(); c.translate(0,-alto+(215 if W>H else 340)); c.scale(max(k,.01),max(k,.01)); texto(c,n,0,80,250,['FF8F66','4FA3E3','5CB05C','9A83CE','F25C8A'][(int(n) if n.isdigit() else 0)%5],'FFFFFF',.2); c.restore()
        for t0,d in E.get('adivina',[]):
            u=t-t0
            if 0<u<d:
                k=max(rebote(u/.35)*(1-suave((u-d+.25)/.25)),.01); y=-alto+(200 if W>H else 330); c.save(); c.translate(0,y); c.scale(k,k); llena(c,0,0,118,118,(1,1,1,.3)); llena(c,0,0,102,102,hx('FFF7EA'))
                for z in range(36):
                    if z/36<u/d: an=-math.pi/2+z*math.pi/18; llena(c,math.cos(an)*90,math.sin(an)*90,6,6,hx('FFB347'))
                c.rotate(.08*math.sin(t*4)); texto(c,'?',0,46,140,'9A83CE','FFFFFF',.1); c.restore()
        if E['tipo']=='titulo':
            k=rebote((t-.2)/.5); y=-250+8*math.sin(t*1.5); texto(c,'El Valle de',0,y-70,120*max(k,.01),'FFFFFF','C2557A',.2); texto(c,'TILO',0,y+190,330,'arco','FFFFFF',.17,letra=t-.75,giro=.05)
            if t>3.1:
                k=rebote((t-3.1)/.45); c.save(); c.translate(0,300); c.scale(k,k); c.new_path(); c.set_line_join(1); c.rectangle(-360,-58,720,96); fuente(c,hx('5A4E9C')); c.set_line_width(46); c.stroke_preserve(); c.fill(); texto(c,s.num,0,16,84,'FFFFFF','5A4E9C',.01); c.restore()
        if E['tipo']=='final': texto(c,E['texto'],0,-260,150,'arco','FFFFFF',.2,letra=t-.6,giro=.04)
        c.restore()
        # apertura y cierre en iris
        r=min(t/.42,(E['dur']-t)/.42)
        if r<1:
            R=math.hypot(W,H)/2*suave(r); c.new_path(); c.rectangle(0,0,W,H); c.new_sub_path(); c.arc(W/2,H*.55,max(R,.1),0,2*math.pi); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); fuente(c,hx('2B2350')); c.fill()
        s.sup.flush(); return s.buf

def tramo(a):
    E,W,H,num,i0,i1,out=a
    if os.path.exists(out): return out
    S=Escena(E,W,H,num); tmp=out[:-4]+'.parcial.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',tmp],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(S.cuadro(i/FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError('ffmpeg falló en '+out)
    os.replace(tmp,out); return out

def miniatura(ep,sal):
    """Miniatura 1280x720 con pocas palabras y caras grandes."""
    m=ep.get('miniatura',{}); f=m.get('fondo','arbol'); P={'mundo':Pista({**MUNDO,'cx':0,'cy':20,'z':1.08,'luces':m.get('luces',7)})}
    for q,d in m.get('objetos',{}).items(): P[q]=Pista({**PROP,**d})
    P['mundo'].pon(-8,.01,**{k:v for k,v in m.items() if k in MUNDO})
    for q,d in m.get('personajes',{}).items(): P[q]=Pista({**NUM,**CARAS['feliz'],**GESTOS['reposo'],**abre(d)})
    E=dict(fondo=f,hora=m.get('hora','noche'),tipo=None,P=P,habla=[],semillas=[],brillos=[],dur=99); S=Escena(E,1920,1080,''); S.cuadro(3.); c=cairo.Context(S.sup); y=m.get('ty',210)
    c.translate(m.get('tx',960),y); c.rotate(-.04)
    for i,l in enumerate(m.get('texto',ep['titulo']).split('|')): texto(c,l,0,i*175,200,['FFE75A','FFFFFF'][i%2],'2B2350',.24)
    S.sup.flush(); cv2.imwrite(sal,cv2.resize(S.buf[...,:3],(1280,720),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,93])

def main():
    A=argparse.ArgumentParser(); A.add_argument('guion'); A.add_argument('--cuadros'); A.add_argument('--salida',default=os.path.join(RAIZ,'salida')); a=A.parse_args()
    os.makedirs(os.path.expanduser('~/.fonts'),exist_ok=True); subprocess.run(f'cp -n "{RAIZ}"/assets/*.ttf ~/.fonts/ 2>/dev/null; fc-cache -f',shell=True)
    ep=yaml.safe_load(open(a.guion,encoding='utf8')); W,H=(1080,1920) if ep.get('vertical') else (1920,1080); D=f"{a.salida}/{ep['id']}"; os.makedirs(D+'/tramos',exist_ok=True)
    esc,voces,ef,subs,total=construir(ep,D+'/voces'); print(f"Duración: {int(total//60)}:{total%60:04.1f} · {len(esc)} escenas"); [print(f"  {e['t0']:6.1f}s {e['fondo']}/{e['hora']} {e['dur']:.1f}s") for e in esc]
    if a.cuadros:
        for x in a.cuadros.split(','):
            x=float(x); e=[e for e in esc if e['t0']<=x][-1]; cv2.imwrite(f'{D}/cuadro_{x:06.1f}.jpg',Escena(e,W,H,ep['titulo']).cuadro(x-e['t0'])[...,:3])
        if ep.get('miniatura'): miniatura(ep,f"{D}/{ep['id']}_miniatura.jpg")
        return
    mezclar(ep,esc,voces,ef,total,D+'/audio.wav'); tr=[]
    for i,e in enumerate(esc):
        n=round(e['dur']*FPS); m=max(1,round(n/360))
        for j in range(m): tr.append((e,W,H,ep['titulo'],n*j//m,n*(j+1)//m,f'{D}/tramos/{i:02d}_{j:02d}.mp4'))
    with mp.get_context('fork').Pool(os.cpu_count()) as p:
        for k,_ in enumerate(p.imap(tramo,tr,chunksize=1)): print(f'  tramo {k+1}/{len(tr)}',flush=True)
    open(D+'/lista.txt','w').write(''.join(f"file 'tramos/{os.path.basename(x[-1])}'\n" for x in tr)); F=f"{D}/{ep['id']}.mp4"
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/lista.txt','-i',D+'/audio.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',F],check=True)
    h=lambda t:f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(t%1*1000):03d}'
    open(f"{D}/{ep['id']}_subtitulos_es.srt",'w',encoding='utf8').write('\n'.join(f'{i+1}\n{h(x)} --> {h(y+.25)}\n{s}\n' for i,(x,y,s) in enumerate(subs)))
    if ep.get('miniatura'): miniatura(ep,f"{D}/{ep['id']}_miniatura.jpg")
    print('Listo:',F)
if __name__=='__main__': main()
