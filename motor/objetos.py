"""Objetos de utilería. Se animan en el guion igual que un personaje: x, y, s, op (opacidad 0..1), rot, frente (1 = delante de los personajes)."""
import math, cairocffi as cairo
from util import *
def _linea(c,pts,col,g):
    c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; fuente(c,col); c.set_line_width(g); c.set_line_cap(1); c.set_line_join(1); c.stroke()
def _forma(c,pts,col):
    c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); fuente(c,col); c.set_line_width(14); c.set_line_join(1); c.stroke_preserve(); c.fill()
def manta(c,t):
    """Mantel de cuadros en el piso (en perspectiva)."""
    P=[(-250,40),(-200,-30),(200,-30),(250,40)]; _forma(c,P,hx('F2705E')); c.save(); c.new_path(); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.clip()
    for i in range(-4,5): 
        if i%2==0: c.new_path(); c.move_to(i*48-22,-30); c.line_to(i*48+22,-30); c.line_to(i*60+28,40); c.line_to(i*60-28,40); c.close_path(); c.set_source_rgba(1,1,1,.45); c.fill()
    c.new_path(); c.rectangle(-260,-10,520,17); c.set_source_rgba(1,1,1,.45); c.fill(); c.restore()
def canasta(c,t):
    c.new_path(); c.move_to(-58,-62); c.curve_to(-50,-165,50,-165,58,-62); fuente(c,hx('A86F3F')); c.set_line_width(13); c.stroke()
    llena(c,-26,-76,26,24,hx('F25C5C')); llena(c,8,-82,24,24,hx('F7B733')); llena(c,34,-74,20,20,hx('8BCB6B')); hoja(c,-26,-98,20,8,-.7,hx('5CB05C'))
    _forma(c,[(-66,-62),(66,-62),(52,0),(-52,0)],hx('C98A4E'))
    for k in(-42,-20): _linea(c,[(-62-k*.1,k),(62+k*.1,k)],hx('A86F3F'),5)
    for k in range(-3,4): _linea(c,[(k*18,-60),(k*15,2)],hx('B57A43'),4)
def lista(c,t):
    """La lista de Pampa."""
    c.rotate(.05*math.sin(t*2)); _forma(c,[(-38,-104),(38,-104),(38,0),(-38,0)],hx('FFFDF3')); _linea(c,[(-20,-104),(20,-104)],hx('9A83CE'),14)
    for i,k in enumerate((-78,-52,-26)): _linea(c,[(-8,k),(26,k)],hx('B9B2C9'),6); _linea(c,[(-28,k),(-23,k+6),(-15,k-7)],hx('5CB05C'),5)
def lista_mojada(c,t):
    c.rotate(.12); _forma(c,[(-36,-92),(34,-98),(40,-8),(20,-2),(4,-10),(-16,0),(-38,-8)],hx('DCE6EC')); _linea(c,[(-20,-94),(20,-97)],hx('9A83CE'),13)
    for k in(-70,-46,-24): c.new_path(); c.move_to(-24,k); c.curve_to(-8,k+9,6,k-6,24,k+7); fuente(c,hx('8FA3C4')); c.set_line_width(7); c.stroke()
    for i in range(3): u=(t*.9+i*.33)%1; llena(c,-22+i*22,4+u*46,5,8,hx('7CC2F2',1-u))
def nube(c,t):
    """Nubarrón. s=1 mide unos 420 de ancho."""
    c.translate(0,6*math.sin(t*1.3))
    for dx,dy,r in((-130,14,62),(-62,-26,86),(30,-40,98),(116,-4,74),(0,24,76),(170,24,44)): llena(c,dx,dy+10,r,r*.82,hx('7A8AA5'))
    for dx,dy,r in((-128,2,52),(-62,-38,74),(28,-54,84),(112,-16,62),(0,8,66)): llena(c,dx,dy,r,r*.8,hx('97A6BE'))
    for l in(-1,1): c.new_path(); c.arc(l*34,-14,11,0,math.pi); fuente(c,hx('4A5670')); c.set_line_width(6); c.set_line_cap(1); c.stroke()
    for l in(-1,1): llena(c,l*66,6,15,9,hx('F4A6B5',.6))
    c.new_path(); c.move_to(-13,14); c.curve_to(-6,24,6,24,13,14); fuente(c,hx('4A5670')); c.set_line_width(6); c.stroke()
def charco(c,t):
    llena(c,0,0,170,30,hx('6FB7DC')); llena(c,-14,-5,140,20,hx('A5DAF0')); 
    for i in range(3): u=(t*.7+i*.37)%1; c.new_path(); elipse(c,-70+i*66,-4+(i%2)*6,8+u*34,(8+u*34)*.24); c.set_source_rgba(1,1,1,.8*(1-u)); c.set_line_width(3); c.stroke()
def carpa(c,t):
    """Carpa de mantas para jugar adentro (va detrás de los personajes)."""
    c.new_path(); c.move_to(-560,20); c.curve_to(-430,-150,-190,-440,0,-500); c.curve_to(190,-440,430,-150,560,20); c.close_path(); g=cairo.LinearGradient(0,-500,0,20); g.add_color_stop_rgb(0,*hx('F6B26B')); g.add_color_stop_rgb(1,*hx('EE8F6A')); c.set_source(g); c.fill()
    c.save(); c.new_path(); c.move_to(-560,20); c.curve_to(-430,-150,-190,-440,0,-500); c.curve_to(190,-440,430,-150,560,20); c.close_path(); c.clip()
    for i in range(-5,6): _linea(c,[(i*14,-500),(i*120,30)],hx('FFE2B0',.45),16)
    c.restore(); c.new_path(); c.move_to(-430,20); c.curve_to(-330,-130,-140,-350,0,-400); c.curve_to(140,-350,330,-130,430,20); c.close_path(); fuente(c,hx('7A4A5E')); c.fill()
    for i in range(9):   # guirnalda
        u=i/8; x=-330+660*u; y=-128-250*(1-abs(2*u-1))+18*math.sin(u*9); llena(c,x,y,11,13,hx(['FFE75A','FF9EC4','7ED2A6','7CC2F2'][i%4])); llena(c,x,y,24,26,(1,.9,.5,.16+.08*math.sin(t*2+i)))
def rana(c,t):
    V,O=hx('7CC65E'),hx('5BA544'); h=1+.05*math.sin(t*3); c.scale(1/h,h)
    llena(c,-46,-14,32,18,O); llena(c,46,-14,32,18,O); llena(c,0,-44,56,46,V); llena(c,0,-30,38,28,hx('DDF2B8'))
    for l in(-1,1): llena(c,l*28,-90,21,21,V); llena(c,l*28,-91,14,14,(1,1,1)); llena(c,l*28,-90,8,9,hx('3B2A3F')); llena(c,l*28-3,-94,3,3,(1,1,1)); llena(c,l*40,-58,9,6,hx('FF9EA8',.7))
    c.new_path(); c.move_to(-24,-60); c.curve_to(-10,-46,10,-46,24,-60); fuente(c,hx('3B5B2A')); c.set_line_width(5); c.set_line_cap(1); c.stroke()
def tambor(c,t):
    llena(c,0,0,62,18,hx('C24E4E')); c.new_path(); c.rectangle(-62,-78,124,78); fuente(c,hx('E8645C')); c.fill()
    for i in range(5): _linea(c,[(-60+i*30,-74),(-45+i*30,0)],hx('FFE2B0'),5); _linea(c,[(-45+i*30,0),(-30+i*30 if i<4 else 60,-74)],hx('FFE2B0'),5)
    llena(c,0,-78,62,18,hx('FFF3DC')); c.new_path(); elipse(c,0,-78,62,18); fuente(c,hx('C24E4E')); c.set_line_width(6); c.stroke()
def semilla(c,t):
    llena(c,0,-14,15,19,hx('A8703F')); llena(c,-4,-19,4,6,(1,1,1,.45))
def brote(c,t):
    v=.08*math.sin(t*2); c.rotate(v); _linea(c,[(0,0),(0,-46)],hx('4E9B57'),9); hoja(c,0,-42,40,15,-.6,hx('6CC46A')); hoja(c,0,-36,34,13,math.pi+.5,hx('8AD977'))
def maceta(c,t):
    _forma(c,[(-46,-58),(46,-58),(34,0),(-34,0)],hx('D9774F')); _linea(c,[(-50,-60),(50,-60)],hx('E88E63'),20); llena(c,0,-68,42,8,hx('6B4632'))
def regadera(c,t):
    c.new_path(); c.arc(-44,-44,30,1.2,5.1); fuente(c,hx('3E8FC4')); c.set_line_width(11); c.stroke(); _linea(c,[(36,-30),(88,-78)],hx('3E8FC4'),15); llena(c,92,-82,17,11,hx('5FB0E0'),-.8); _forma(c,[(-40,-74),(40,-74),(46,0),(-46,0)],hx('5FB0E0'))
def sombra_gigante(c,t):
    """Sombra enorme con orejas en la pared: asusta poco y después se descubre qué era."""
    c.translate(8*math.sin(t*1.1),0); c.set_source_rgba(.10,.07,.25,.50); c.new_path(); c.move_to(-300,10); c.curve_to(-330,-260,-210,-420,-150,-430); c.curve_to(-170,-560,-120,-640,-88,-640); c.curve_to(-50,-640,-46,-540,-52,-452); c.curve_to(-20,-462,20,-462,52,-452); c.curve_to(46,-540,50,-640,88,-640); c.curve_to(120,-640,170,-560,150,-430); c.curve_to(210,-420,330,-260,300,10); c.close_path(); c.fill()
def oso(c,t):
    """Muñeco de tela."""
    B,O=hx('C99A6B'),hx('A97A4E')
    for l in(-1,1): llena(c,l*34,-128,17,17,B); llena(c,l*34,-128,9,9,hx('F1C9A0')); llena(c,l*46,-46,17,26,O,l*.5); llena(c,l*28,-10,24,17,O)
    llena(c,0,-48,46,48,B); llena(c,0,-44,27,30,hx('F1C9A0')); llena(c,0,-102,44,38,B); llena(c,0,-90,20,14,hx('F1C9A0'))
    for l in(-1,1): llena(c,l*16,-108,5,6,hx('3B2A3F'))
    llena(c,0,-95,6,4,hx('3B2A3F'))
def linterna(c,t):
    c.save(); g=cairo.RadialGradient(60,-26,8,60,-26,420); g.add_color_stop_rgba(0,1,.95,.6,.6); g.add_color_stop_rgba(1,1,.9,.5,0); c.set_source(g); c.new_path(); c.move_to(56,-26); c.line_to(440,-210); c.line_to(440,120); c.close_path(); c.fill(); c.restore()
    _forma(c,[(-50,-38),(20,-38),(20,-14),(-50,-14)],hx('5A4E9C')); _forma(c,[(24,-44),(52,-52),(52,0),(24,-8)],hx('FFC94D'))
def _bloque(c,x,y,g,col,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); _forma(c,[(-g/2,-g/2),(g/2,-g/2),(g/2,g/2),(-g/2,g/2)],hx(col)); llena(c,0,0,g*.2,g*.2,(1,1,1,.55)); c.restore()
def torre(c,t):
    for i,k in enumerate(('F2705E','FFC94D','7ED2A6','7CC2F2','FF9EC4')): _bloque(c,(-1)**i*3,-32-i*62,48,k)
def bloques(c,t):
    """La torre caída."""
    for x,y,k,a in((-110,-30,'F2705E',.2),(-40,-32,'FFC94D',-.4),(34,-30,'7ED2A6',.1),(100,-34,'7CC2F2',.6),(-4,-88,'FF9EC4',.35)): _bloque(c,x,y,48,k,a)
def barco(c,t):
    """Barquito de hoja."""
    c.rotate(.06*math.sin(t*2.2)); hoja(c,-70,-12,140,34,0,hx('6CC46A'),hx('4E9B57')); _linea(c,[(0,-16),(0,-92)],hx('8A5A44'),6); hoja(c,4,-34,52,26,-1.35,hx('FFC94D'))
OBJETOS={k:v for k,v in list(globals().items()) if callable(v) and getattr(v,'__module__','')==__name__ and not k.startswith('_')}
PROP=dict(x=0,y=360,s=1,op=1,rot=0,frente=0)
def dibujar(c,n,p,t):
    if p['op']<.01: return
    c.save(); c.translate(p['x'],p['y']); c.scale(p['s'],p['s']); c.rotate(p['rot'])
    if p['op']<.99: c.push_group(); OBJETOS[n](c,t); c.pop_group_to_source(); c.paint_with_alpha(p['op'])
    else: OBJETOS[n](c,t)
    c.restore()
