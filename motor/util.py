"""Utilidades comunes: colores, curvas y formas para cairo."""
import math, colorsys
def hx(c, a=None):
    c=c.lstrip('#'); r=tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
    return r if a is None else r+(a,)
def mez(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def suave(t): t=clamp(t); return t*t*(3-2*t)
def rebote(t):
    """Entrada con rebote (0->1 pasando un poco de largo)."""
    t=clamp(t); s=1.9; t-=1; return t*t*((s+1)*t+s)+1
def fuente(c,col):
    c.set_source_rgba(*(col if len(col)==4 else col+(1,)))
def elipse(c,x,y,rx,ry,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(max(rx,.01),max(ry,.01)); c.new_sub_path(); c.arc(0,0,1,0,2*math.pi); c.restore()
def llena(c,x,y,rx,ry,col,rot=0):
    c.new_path(); elipse(c,x,y,rx,ry,rot); fuente(c,col); c.fill()
def hoja(c,x,y,largo,ancho,rot,col,vena=None):
    c.save(); c.translate(x,y); c.rotate(rot); c.new_path(); c.move_to(0,0)
    c.curve_to(largo*.25,-ancho,largo*.8,-ancho*.8,largo,0); c.curve_to(largo*.8,ancho*.6,largo*.25,ancho*.7,0,0)
    fuente(c,col); c.fill()
    if vena: c.move_to(largo*.12,0); c.line_to(largo*.78,-ancho*.04); fuente(c,vena); c.set_line_width(3); c.set_line_cap(1); c.stroke()
    c.restore()
