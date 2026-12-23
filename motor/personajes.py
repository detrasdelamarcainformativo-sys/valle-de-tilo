"""Personajes de El Valle de Tilo, dibujados por código.
Siempre salen de estas mismas funciones: por eso son idénticos en todos los episodios.
Origen = centro de los pies; y negativa = hacia arriba. Tilo mide ~430 unidades."""
import math, cairocffi as cairo
from util import *

# --- Expresiones: ceja (ángulo, + = preocupada), cejay, ojo (apertura), feliz (ojos en arco), boca (-1 triste..1 sonrisa), rubor
CARAS={
 'normal':  dict(ceja=0,cejay=0,ojo=1,feliz=0,boca=.55,rubor=.55),
 'feliz':   dict(ceja=0,cejay=-8,ojo=1.05,feliz=0,boca=1,rubor=.8),
 'risa':    dict(ceja=0,cejay=-10,ojo=1,feliz=1,boca=1,rubor=1),
 'sorpresa':dict(ceja=.05,cejay=-22,ojo=1.18,feliz=0,boca=.1,rubor=.5),
 'triste':  dict(ceja=.38,cejay=-2,ojo=.82,feliz=0,boca=-.75,rubor=.3),
 'nervios': dict(ceja=.30,cejay=-10,ojo=1.08,feliz=0,boca=-.4,rubor=.7),
 'pensar':  dict(ceja=-.12,cejay=-6,ojo=.8,feliz=0,boca=.05,rubor=.5),
 'calma':   dict(ceja=.05,cejay=-4,ojo=1,feliz=1,boca=.6,rubor=.7),
 'mareo':   dict(ceja=.2,cejay=-6,ojo=.6,feliz=0,boca=-.3,rubor=.3),
}
# --- Gestos: posición de manos relativa a cada hombro (izq. y der. de la pantalla), saludo, objetos
GESTOS={
 'reposo':  dict(lx=-28,ly=88,rx=28,ry=88,wav=0,flor=0,diente=0),
 'saludar': dict(lx=-28,ly=88,rx=82,ry=-70,wav=1,flor=0,diente=0),
 'festejo': dict(lx=-72,ly=-95,rx=72,ry=-95,wav=.6,flor=0,diente=0),
 'pensar':  dict(lx=-20,ly=84,rx=-52,ry=8,wav=0,flor=0,diente=0),
 'panza':   dict(lx=42,ly=82,rx=-42,ry=82,wav=0,flor=0,diente=0),
 'explicar':dict(lx=-70,ly=22,rx=70,ry=22,wav=.25,flor=0,diente=0),
 'senalar': dict(lx=-28,ly=88,rx=105,ry=-22,wav=.1,flor=0,diente=0),
 'senalar_izq':dict(lx=-105,ly=-22,rx=28,ry=88,wav=.1,flor=0,diente=0),
 'flor':    dict(lx=-28,ly=80,rx=-34,ry=6,wav=0,flor=1,diente=0),
 'diente':  dict(lx=-28,ly=80,rx=-22,ry=16,wav=0,flor=0,diente=1),
}
NUM=dict(x=0,y=0,s=1,luz=1,bola=0,pecho=0,rot=0,temblor=0,mx=0,my=0,salto=0)

OSC=hx('3B2A3F')

def ojo(c,x,y,rx,ry,p,mx,my,parp,iris):
    ab=p['ojo']*(1-parp)
    if p['feliz']>.5 or ab<.12:
        c.new_path(); s=1 if p['feliz']>.5 else -.5
        c.move_to(x-rx*.85,y+ry*.15*s); c.curve_to(x-rx*.5,y-ry*.75*s,x+rx*.5,y-ry*.75*s,x+rx*.85,y+ry*.15*s)
        fuente(c,OSC); c.set_line_width(rx*.27); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); return
    c.save(); c.new_path(); elipse(c,x,y,rx,ry*min(ab,1.18)); c.set_source_rgb(1,1,1); c.fill_preserve(); c.clip()
    ix,iy=x+mx*rx*.30,y+my*ry*.28
    llena(c,ix,iy,rx*.70,rx*.80,iris); llena(c,ix,iy+2,rx*.46,rx*.54,OSC)
    llena(c,ix-rx*.22,iy-rx*.30,rx*.24,rx*.26,(1,1,1)); llena(c,ix+rx*.26,iy+rx*.30,rx*.11,rx*.12,(1,1,1,.85))
    c.restore()

def ceja(c,x,y,an,lado,p,col,g=9):
    c.save(); c.translate(x,y+p['cejay']); c.rotate(lado*p['ceja']); c.new_path()
    c.move_to(-an,3); c.curve_to(-an*.4,-6,an*.4,-6,an,3); fuente(c,col); c.set_line_width(g); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()

def boca(c,x,y,an,p,ab,vo):
    """ab = apertura 0..1 (sale del volumen de la voz), vo = ancho según la vocal"""
    b=p['boca']; w=an*(.8+.2*vo)
    c.save(); c.translate(x,y)
    if ab<.10:
        c.new_path(); k=an*.62*b; c.move_to(-w*.8,-k*.35); c.curve_to(-w*.4,k*.75,w*.4,k*.75,w*.8,-k*.35)
        fuente(c,OSC); c.set_line_width(max(5,an*.17)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    else:
        w*=.60+.28*vo; h=an*(.30+1.05*ab); t=-an*.18; cu=an*.16*b
        c.new_path(); c.move_to(-w,t); c.curve_to(-w*.5,t+cu,w*.5,t+cu,w,t)
        c.curve_to(w*1.02,t+h*.9,w*.5,t+h*1.08,0,t+h*1.08); c.curve_to(-w*.5,t+h*1.08,-w*1.02,t+h*.9,-w,t); c.close_path()
        fuente(c,hx('7A2338')); c.fill_preserve(); c.save(); c.clip()
        llena(c,0,t+h*1.12,w*.72,h*.46,hx('F27C8D')); 
        c.new_path(); c.rectangle(-w*.62,t-6,w*1.24,h*.2+6+cu*.6); c.set_source_rgb(1,1,1); c.fill()
        c.restore()
    c.restore()

def brazo(c,x,y,hx_,hy,col,g,lado,mano):
    ex=x+hx_*.5+lado*20*(1 if hy>-20 else .6); ey=y+hy*.5+14
    c.new_path(); c.move_to(x,y); c.curve_to(ex,ey,ex,ey,x+hx_,y+hy); fuente(c,col); c.set_line_width(g); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    llena(c,x+hx_,y+hy,g*.62,g*.62,mano)

def flor(c,x,y,r,ab=1,col='FF9EC4'):
    c.new_path(); c.move_to(x,y); c.curve_to(x+4,y+r*1.1,x-4,y+r*1.8,x+3,y+r*2.7); fuente(c,hx('4E9B57')); c.set_line_width(r*.2); c.set_line_cap(1); c.stroke()
    for i in range(6):
        a=i*math.pi/3-math.pi/2; llena(c,x+math.cos(a)*r*.62*ab,y+math.sin(a)*r*.62*ab,r*.5*ab,r*.34*ab,hx(col),a)
    llena(c,x,y,r*.36,r*.36,hx('FFD34D'))

def diente(c,x,y,r,lleno=1,tallo=True):
    if tallo:
        c.new_path(); c.move_to(x,y); c.curve_to(x+4,y+r,x-3,y+r*1.8,x+2,y+r*2.8); fuente(c,hx('6DA65B')); c.set_line_width(r*.16); c.set_line_cap(1); c.stroke()
    n=26; c.set_line_cap(1)
    for i in range(int(n*lleno)):
        a=i*2.39996; q=r*(.55+.45*((i*7)%5)/4); px,py=x+math.cos(a)*q,y+math.sin(a)*q
        c.new_path(); c.move_to(x,y); c.line_to(px,py); c.set_source_rgba(1,1,1,.55); c.set_line_width(2); c.stroke(); llena(c,px,py,r*.13,r*.13,(1,1,1,.92))
    llena(c,x,y,r*.18,r*.18,hx('A7A06B'))

def manos(p,t,fase):
    w=p['wav']; o=math.sin(t*11+fase)*26*w
    return p['lx']-abs(o)*.3*(p['ly']<0),p['ly']-o*.35*(p['ly']<30),p['rx']+o,p['ry']+abs(o)*.3

# ---------------------------------------------------------------- TILO
def tilo(c,p,t,ab,vo,parp):
    CO,OS,PA=hx('FF8F66'),hx('EE7350'),hx('FFE6C7'); br=1+.012*math.sin(t*2.4)+.07*p['pecho']; sq=1+.035*ab
    llena(c,-54,-10,48,23,OS); llena(c,54,-10,48,23,OS)
    c.save(); c.scale(br,sq*(1+.02*p['pecho']))
    for l in(-1,1):   # orejas caídas con vaivén
        a=l*(.32+.05*math.sin(t*2.1+l)); llena(c,l*122,-262,34,74,OS,-a); llena(c,l*124,-252,18,48,hx('FFB59A'),-a)
    c.new_path(); c.move_to(0,-372); c.curve_to(104,-372,130,-300,128,-238); c.curve_to(128,-190,152,-150,148,-92); c.curve_to(144,-22,84,-8,0,-8)
    c.curve_to(-84,-8,-144,-22,-148,-92); c.curve_to(-152,-150,-128,-190,-128,-238); c.curve_to(-130,-300,-104,-372,0,-372); c.close_path()
    g=cairo.RadialGradient(-40,-300,30,0,-170,260); g.add_color_stop_rgb(0,*hx('FFA67F')); g.add_color_stop_rgb(.6,*CO); g.add_color_stop_rgb(1,*OS); c.set_source(g); c.fill()
    llena(c,0,-86,92,76,PA)
    # brote de la cabeza
    v=math.sin(t*1.9)*.10+math.sin(t*3.7)*.04
    c.save(); c.translate(0,-366); c.rotate(v); c.new_path(); c.move_to(0,6); c.curve_to(-4,-14,4,-26,0,-42); fuente(c,hx('4E9B57')); c.set_line_width(11); c.set_line_cap(1); c.stroke()
    hoja(c,0,-40,84,30,-.55+v,hx('6CC46A'),hx('4E9B57')); hoja(c,0,-40,70,26,math.pi+.50+v,hx('8AD977'),hx('5CB05C')); c.restore()
    # cara
    for l in(-1,1): llena(c,l*88,-222,24,16,hx('FF5F6D',.45*p['rubor']))
    for l in(-1,1): ojo(c,l*46,-262,31,37,p,p['mx'],p['my'],parp,hx('4B7F52')); ceja(c,l*46,-316,20,l,p,hx('B9472F'))
    llena(c,0,-233,9,6.5,hx('B9472F')); boca(c,0,-206,30,p,ab,vo)
    # bufanda
    c.new_path(); c.move_to(-130,-176); c.curve_to(-60,-138,60,-138,130,-176); c.curve_to(136,-160,136,-150,132,-140); c.curve_to(62,-104,-62,-104,-132,-140); c.curve_to(-136,-150,-136,-160,-130,-176); fuente(c,hx('FFC94D')); c.fill()
    c.save(); c.translate(66,-134); c.rotate(-.12+.07*math.sin(t*2.6)); c.new_path(); c.move_to(-20,0); c.line_to(20,-6); c.line_to(26,70); c.line_to(-16,74); c.close_path(); fuente(c,hx('F5B52E')); c.fill()
    for k in(22,46): c.move_to(-18,k); c.line_to(23,k-4); fuente(c,hx('FFE08A')); c.set_line_width(7); c.stroke()
    c.restore(); c.restore()
    a,b,d,e=manos(p,t,0); brazo(c,-128*br,-150,a,b,OS,34,-1,CO); brazo(c,128*br,-150,d,e,OS,34,1,CO)
    if p['flor']>.4: flor(c,128*br+d-4,-150+e-26,26)
    if p['diente']>.4: diente(c,128*br+d-4,-150+e-26,26)

# ---------------------------------------------------------------- PAMPA (mulita)
def caparazon(c,x,y,rx,ry,t):
    c.save(); c.new_path(); elipse(c,x,y,rx,ry); g=cairo.RadialGradient(x-rx*.3,y-ry*.5,10,x,y,rx*1.15); g.add_color_stop_rgb(0,*hx('B39BE0')); g.add_color_stop_rgb(1,*hx('7E66B8')); c.set_source(g); c.fill_preserve(); c.clip()
    for i in range(6):
        q=y-ry*.75+i*ry*.32; c.new_path(); c.move_to(x-rx,q+ry*.12); c.curve_to(x-rx*.5,q-ry*.14,x+rx*.5,q-ry*.14,x+rx,q+ry*.12); c.set_source_rgba(*hx('634C9C'),.55); c.set_line_width(7); c.stroke()
        for k in range(-4,5): llena(c,x+k*rx*.23,q+ry*.13-(1-abs(k)/4.5)*ry*.13,5,5,hx('D5C6F2',.7))
    c.restore()
def pampa(c,p,t,ab,vo,parp):
    PI,OS=hx('F6CDB3'),hx('E3A98B'); bo=p['bola']
    if bo>.5:
        k=(bo-.5)*2; r=138-18*(1-k); c.save(); c.translate(0,-r+4); c.rotate(.05*math.sin(t*9)*k); caparazon(c,0,0,r,r,t)
        for l in(-1,1): llena(c,l*40,-r-6,15,30,OS,l*.3)
        c.new_path(); elipse(c,0,18,74,34); fuente(c,hx('4A3778')); c.fill()
        if parp<.5:
            for l in(-1,1): llena(c,l*28,18,16,18,(1,1,1)); llena(c,l*28+p['mx']*5,20,9,11,OSC)
        c.restore(); return
    ap=1-bo*1.2; br=1+.012*math.sin(t*2.1+1)+.07*p['pecho']
    c.save(); c.scale(1+bo*.25,ap)
    c.new_path(); c.move_to(120,-40); c.curve_to(190,-30,206,-60,214,-96); fuente(c,hx('9A83CE')); c.set_line_width(24); c.set_line_cap(1); c.stroke()
    llena(c,-48,-10,42,21,OS); llena(c,48,-10,42,21,OS)
    c.save(); c.scale(br,1); caparazon(c,0,-140,150,134,t); c.new_path(); elipse(c,0,-112,104,104); fuente(c,PI); c.fill(); llena(c,0,-98,70,76,hx('FFEBDC')); c.restore()
    a,b,d,e=manos(p,t,1); 
    for l in(-1,1):
        q=l*(.20+.04*math.sin(t*2.7+l*2)); llena(c,l*66,-368,27,64,OS,q); llena(c,l*66,-362,15,46,hx('F9A8A8'),q)
    c.save(); c.scale(1,1+.03*ab)
    c.new_path(); elipse(c,0,-258,126,102); fuente(c,PI); c.fill()
    c.save(); c.new_path(); elipse(c,0,-258,126,102); c.clip(); c.new_path(); elipse(c,0,-352,132,58); fuente(c,hx('9A83CE')); c.fill()
    for k in(0,16): c.new_path(); elipse(c,0,-352-k,118,46); c.set_source_rgba(*hx('6F58A8'),.5); c.set_line_width(5); c.stroke()
    c.restore()
    for l in(-1,1): llena(c,l*98,-226,22,15,hx('FF6F7D',.45*p['rubor']))
    for l in(-1,1):
        ojo(c,l*52,-268,27,31,p,p['mx'],p['my'],parp,hx('7A5234')); ceja(c,l*52,-316,17,l,p,hx('6F58A8'),8)
        c.new_path(); elipse(c,l*52,-268,39,41); c.set_source_rgba(1,1,1,.16); c.fill_preserve(); fuente(c,hx('3E7CB1')); c.set_line_width(7); c.stroke()
    c.new_path(); c.move_to(-13,-272); c.curve_to(-6,-280,6,-280,13,-272); c.stroke()
    llena(c,0,-214,50,36,hx('FFE2D0')); llena(c,0,-236,17,12,hx('A8505E')); llena(c,-5,-240,5,3,(1,1,1,.7))
    boca(c,0,-204,23,p,ab,vo); c.restore()
    brazo(c,-96*br,-160,a,b,OS,30,-1,PI); brazo(c,96*br,-160,d,e,OS,30,1,PI)
    if p['flor']>.4: flor(c,96*br+d-2,-160+e-24,25)
    if p['diente']>.4: diente(c,96*br+d-2,-160+e-24,26)
    c.restore()

# ---------------------------------------------------------------- CHISPA (luciérnaga; vuela)
def chispa(c,p,t,ab,vo,parp):
    AZ,OS=hx('4FA3E3'),hx('2F78BE'); L=p['luz']; br=1+.07*p['pecho']; am=mez(hx('8F8AA6'),hx('FFE75A'),L)
    for l in(-1,1):   # alas
        q=math.sin(t*38)*.22
        for k,(an,la) in enumerate(((.55,128),(1.05,96))):
            c.save(); c.translate(l*24,-112); c.scale(l,1); c.rotate(-an+q*(1-.4*k)+k*.9); c.new_path(); elipse(c,la*.58,0,la*.56,33-6*k); c.set_source_rgba(.88,.97,1,.62); c.fill_preserve(); c.set_source_rgba(1,1,1,.85); c.set_line_width(3); c.stroke(); c.restore()
    if L>.03:
        g=cairo.RadialGradient(0,-38,10,0,-38,210); g.add_color_stop_rgba(0,1,.93,.45,.75*L); g.add_color_stop_rgba(.35,1,.88,.4,.30*L); g.add_color_stop_rgba(1,1,.85,.3,0); c.set_source(g); c.new_path(); elipse(c,0,-38,210,210); c.fill()
    c.save(); c.scale(br,1); c.new_path(); elipse(c,0,-40,50,60); g=cairo.RadialGradient(-10,-55,4,0,-40,62); g.add_color_stop_rgb(0,*mez(am,(1,1,1),.55*L+.1)); g.add_color_stop_rgb(1,*am); c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    for k in(-48,-20,8): c.new_path(); c.move_to(-60,k-4); c.curve_to(-20,k+12,20,k+12,60,k-4); c.set_source_rgba(*mez(hx('6B667F'),hx('F2A93B'),L),.75); c.set_line_width(7); c.stroke()
    c.restore(); llena(c,0,-100,42,34,OS); c.restore()
    a,b,d,e=manos(p,t,2); a*=.62+.8*clamp(-b/70); d*=.62+.8*clamp(-e/70); a/=.62; d/=.62; brazo(c,-34,-104,a*.62,b*.55,OS,17,-1,AZ); brazo(c,34,-104,d*.62,e*.55,OS,17,1,AZ)
    for l in(-1,1):
        v=math.sin(t*4+l)*.08; c.save(); c.translate(l*34,-252); c.rotate(l*.35+v); c.new_path(); c.move_to(0,8); c.curve_to(0,-20,l*4,-34,l*12,-50); fuente(c,OS); c.set_line_width(8); c.set_line_cap(1); c.stroke(); llena(c,l*12,-54,14,14,am); c.restore()
    c.new_path(); elipse(c,0,-184,94,84*(1+.03*ab)); g=cairo.RadialGradient(-30,-220,10,0,-184,100); g.add_color_stop_rgb(0,*hx('7CC2F2')); g.add_color_stop_rgb(1,*AZ); c.set_source(g); c.fill()
    for l in(-1,1): llena(c,l*68,-160,17,11,hx('FF7FA0',.6*p['rubor']))
    for l in(-1,1): ojo(c,l*37,-194,27,33,p,p['mx'],p['my'],parp,hx('8A4FBF')); ceja(c,l*37,-240,15,l,p,hx('1F578F'),7)
    boca(c,0,-148,23,p,ab,vo)
    if p['flor']>.4: flor(c,34+d*.62-2,-104+e*.55-20,20)
    if p['diente']>.4: diente(c,34+d*.62-2,-104+e*.55-20,21)

DIBUJO=dict(tilo=tilo,pampa=pampa,chispa=chispa)
ALTO=dict(tilo=430,pampa=420,chispa=300)
VUELA={'chispa'}
