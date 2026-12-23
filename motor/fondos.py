"""Escenarios: cada lugar se dibuja una vez por escena en 3 horas (dia, atardecer, noche)."""
import math, random, numpy as np, cairocffi as cairo
from util import *
W,H=2700,1420            # mundo visible para la cámara, centrado en 0,0
SUELO=360
TINTE=dict(dia=(hx('FFFFFF'),0.),atardecer=(hx('C2557A'),.19),noche=(hx('14206E'),.58),gris=(hx('66789A'),.30))
CIELO=dict(dia=['66BDEE','A9E0F5','FFF6DC'],atardecer=['5A4E9C','E0718A','FFC98A'],noche=['0E1340','232B72','4A4FA0'],gris=['7488A6','A3B5C8','D3DBE0'])
VENTANA=(-430,-150,250,190)   # centro y medio tamaño de la ventana de la casa
FAROLES=[(-470,-235),(-330,-140),(-170,-255),(0,-165),(175,-250),(335,-140),(475,-230)]
FCOL=['FF7A6B','FFC94D','7ED2A6','FF9EC4','7CC2F2','FFB347','B39BE0']

def _caja(c,x,y,w,h,r,col):
    c.new_path(); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.arc(x+w-r,y+r,r,1.5*math.pi,0); c.arc(x+w-r,y+h-r,r,0,.5*math.pi); c.arc(x+r,y+h-r,r,.5*math.pi,math.pi); c.close_path(); fuente(c,col); c.fill()
def _casa(c,q,R):
    """Interior de la casa de Pampa."""
    fuente(c,q('FBE3C4')); c.paint()
    for i in range(-14,15):
        for j in range(8): llena(c,i*104+(j%2)*52,-660+j*112,9,9,q('F3CFA5'))
    c.new_path(); c.rectangle(-1400,190,2800,26); fuente(c,q('C98F63')); c.fill()
    g=cairo.LinearGradient(0,214,0,700); g.add_color_stop_rgb(0,*q('D9A06E')); g.add_color_stop_rgb(1,*q('B97B4E')); c.new_path(); c.rectangle(-1400,214,2800,600); c.set_source(g); c.fill()
    for k in(262,326,410,520,650): c.new_path(); c.move_to(-1400,k); c.line_to(1400,k); fuente(c,q('A86C42')+(.55,)); c.set_line_width(4); c.stroke()
    for _ in range(40): x=R.uniform(-1350,1350); k=R.choice((262,326,410,520)); c.new_path(); c.move_to(x,k); c.line_to(x*1.04,k*1.24); c.stroke()
    llena(c,0,440,760,118,q('7E66B8')); llena(c,0,436,690,100,q('B39BE0')); llena(c,0,434,560,76,q('D5C6F2')); llena(c,0,432,420,54,q('B39BE0'))
    X,Y,A,B=VENTANA; _caja(c,X-A-30,Y-B-30,2*A+60,2*B+60,40,q('B9784C'))
    for l in(-1,1):   # cortinas
        c.new_path(); c.move_to(X+l*(A+90),Y-B-60); c.line_to(X+l*(A-70),Y-B-60); c.curve_to(X+l*(A-60),Y,X+l*(A+10),Y+60,X+l*(A+60),Y+90); c.curve_to(X+l*(A+40),Y+160,X+l*(A+60),Y+220,X+l*(A+100),Y+B+60); c.close_path(); fuente(c,q('F2705E')); c.fill()
    _caja(c,X-A-130,Y-B-84,2*A+260,28,14,q('8A5A44'))
    # estante con libros y planta
    for yy in(-250,-60): _caja(c,250,yy,470,22,10,q('A86C42'))
    x=272
    for i in range(13):
        w=R.randrange(20,34); h=R.randrange(76,128); _caja(c,x,-250-h,w,h,5,q(R.choice(['F2705E','7ED2A6','7CC2F2','FFC94D','B39BE0','FF9EC4']))); x+=w+3
        if x>560: break
    llena(c,650,-268,34,20,q('D9774F')); [hoja(c,650,-280,78,22,-1.57+k*.5,q('6CC46A' if k%2 else '8AD977')) for k in(-2,-1,0,1,2)]
    x=300
    for i in range(5): h=R.randrange(66,104); _caja(c,x,-60-h,30,h,5,q(['9A83CE','FFC94D','7ED2A6','F2705E','7CC2F2'][i])); x+=33
    llena(c,560,-92,40,32,q('7CC2F2')); llena(c,560,-92,24,19,q('BDE6F7')); llena(c,664,-84,24,24,q('FF9EC4'))
    # puerta y cuadro
    c.new_path(); c.arc(985,-90,130,math.pi,0); c.line_to(1115,216); c.line_to(855,216); c.close_path(); fuente(c,q('8A5A44')); c.fill(); c.new_path(); c.arc(985,-90,104,math.pi,0); c.line_to(1089,216); c.line_to(881,216); c.close_path(); fuente(c,q('C98A4E')); c.fill(); llena(c,1060,60,12,12,q('FFD34D')); llena(c,985,-90,46,46,q('9FD3EA'))
    _caja(c,-70,-330,200,150,16,q('B9784C')); _caja(c,-54,-314,168,118,8,q('CDEBF5')); llena(c,30,-196,80,40,q('8FD07A')); llena(c,-6,-250,22,24,q('FF8F66')); hoja(c,-6,-272,18,7,-.8,q('5CB05C')); llena(c,58,-240,24,22,q('9A83CE')); llena(c,30,-284,13,13,q('4FA3E3'))
def hacer(lugar,hora,m=1.):
    sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(W*m),int(H*m)); c=cairo.Context(sf); c.scale(m,m); c.translate(W/2,H/2)
    R=random.Random(lugar); ti,am=TINTE[hora]
    if lugar=='casa' and hora=='gris': ti,am=hx('B07A5A'),.10   # adentro, la lluvia se siente cálida
    q=lambda h,luz=0: mez(mez(hx(h),(1,1,1),luz) if luz>=0 else mez(hx(h),(0,0,0),-luz),ti,am)
    g=cairo.LinearGradient(0,-H/2,0,200)
    for i,k in enumerate(CIELO[hora]): g.add_color_stop_rgb((0,.55,1)[i],*hx(k))
    c.set_source(g); c.paint()
    if lugar=='casa': _casa(c,q,R); return _arr(sf)
    # sol / luna
    sx,sy,col,r={'dia':(-620,-420,'FFF3B0',70),'atardecer':(-560,-20,'FFE2A0',110),'noche':(640,-400,'FFF6D8',62),'gris':(-620,-900,'FFFFFF',10)}[hora]
    g=cairo.RadialGradient(sx,sy,r*.8,sx,sy,r*5); g.add_color_stop_rgba(0,*hx(col),.5); g.add_color_stop_rgba(1,*hx(col),0); c.set_source(g); c.paint()
    llena(c,sx,sy,r,r,hx(col))
    if hora=='noche':
        for k in((-15,-12,15),(18,14,10),(-8,24,7)): llena(c,sx+k[0],sy+k[1],k[2],k[2],hx('E6D9B0',.6))
    def loma(y,amp,fr,fa,col,osc,dabs=90,tam=1):
        pts=[(x,y+amp*math.sin(x*fr+fa)+amp*.45*math.sin(x*fr*2.3+fa*1.7)) for x in range(-1400,1401,20)]
        c.new_path(); c.move_to(-1400,900)
        for u in pts: c.line_to(*u)
        c.line_to(1400,900); c.close_path(); g=cairo.LinearGradient(0,y-amp,0,y+420); g.add_color_stop_rgb(0,*q(col,.12)); g.add_color_stop_rgb(1,*q(osc)); c.set_source(g); c.fill_preserve(); c.save(); c.clip()
        for _ in range(dabs):
            x=R.uniform(-1350,1350); yy=y+R.uniform(0,380); llena(c,x,yy,R.uniform(40,120)*tam,R.uniform(5,14)*tam,q(col,.28)+(R.uniform(.10,.28),))
        c.restore(); return lambda x: y+amp*math.sin(x*fr+fa)+amp*.45*math.sin(x*fr*2.3+fa*1.7)
    def arbol(x,y,s,col='5FB56A',tr='8A5A44'):
        c.save(); c.translate(x,y); c.scale(s,s); c.new_path(); c.move_to(-14,10); c.curve_to(-8,-60,-8,-90,-10,-130); c.line_to(12,-130); c.curve_to(8,-90,10,-60,18,10); c.close_path(); fuente(c,q(tr)); c.fill()
        for dx,dy,r in((-46,-140,48),(46,-140,48),(0,-190,62),(-30,-200,44),(34,-196,44),(0,-140,56)): llena(c,dx,dy,r,r*.94,q(col,-.10))
        for dx,dy,r in((-50,-154,34),(-14,-214,44),(34,-168,30)): llena(c,dx,dy,r,r*.9,q(col,.13))
        for _ in range(9): llena(c,R.uniform(-70,60),R.uniform(-235,-120),5,4,q(col,.4)+(.7,))
        c.restore()
    def arbusto(x,y,s,col):
        for dx,dy,r in((-60,0,46),(0,-22,62),(62,0,48)): llena(c,x+dx*s,y+dy*s,r*s,r*s*.85,q(col,-.06))
        for dx,dy,r in((-62,-14,26),(-8,-42,36),(56,-14,26)): llena(c,x+dx*s,y+dy*s,r*s,r*s*.7,q(col,.16))
    def pasto(n,y0,y1,col):
        for _ in range(n):
            x,y=R.uniform(-1350,1350),R.uniform(y0,y1); s=.6+(y-y0)/(y1-y0+1)
            for k in(-1,0,1): c.new_path(); c.move_to(x+k*6*s,y); c.curve_to(x+k*8*s,y-12*s,x+k*13*s,y-20*s,x+k*17*s,y-27*s); fuente(c,q(col)); c.set_line_width(5*s); c.set_line_cap(1); c.stroke()
    def flores(n,y0,y1):
        for _ in range(n):
            x,y=R.uniform(-1350,1350),R.uniform(y0,y1); s=.55+.6*(y-y0)/(y1-y0+1); k=R.choice(['FFFFFF','FFD34D','FF9EC4','B9A6F0','FF8F66'])
            c.new_path(); c.move_to(x,y); c.line_to(x,y+22*s); fuente(c,q('4E9B57')); c.set_line_width(4*s); c.stroke()
            for i in range(5): a=i*1.2566; llena(c,x+math.cos(a)*9*s,y+math.sin(a)*9*s,7*s,7*s,q(k))
            llena(c,x,y,5*s,5*s,q('FFC23A'))
    loma(60,60,.0021,.6,'A9CBE6','8DB5D8',40,1.4); h2=loma(140,46,.0032,2.2,'93CFA0','74B98A',70)
    for x in sorted(R.uniform(-1300,1300) for _ in range(16)): arbol(x,h2(x)+14,R.uniform(.5,.75),R.choice(['7CC08A','6FB98F','8CCB86']))
    if lugar=='pradera':
        h3=loma(215,30,.0027,4.,'8FD07A','66B566',110)
        for x,s in((-1180,1.25),(-880,1.0),(830,1.15),(1130,1.35)): arbol(x,h3(x)+20,s,R.choice(['5FB56A','74C26B']))
        # casita-farol a lo lejos
        x=430; y=h3(x)+10; c.new_path(); c.rectangle(x-46,y-70,92,74); fuente(c,q('FFE2B8')); c.fill(); llena(c,x,y-72,66,44,q('F2705E')); llena(c,x-22,y-84,9,7,q('FFFFFF')); llena(c,x+18,y-92,11,8,q('FFFFFF')); llena(c,x,y-16,16,24,q('9A6248'))
        for dx in(-28,28): llena(c,x+dx,y-34,9,10,hx('FFE58A') if hora!='dia' else q('9FD3EA'))
        g0=loma(300,14,.004,1.,'9BDB7D','5FAE5B',150)
        c.new_path(); c.move_to(400,300); c.curve_to(330,380,-60,380,-240,720); c.line_to(260,720); c.curve_to(300,480,440,400,430,298); fuente(c,q('F1DDAE')+(.75,)); c.fill()
        for x in(-1050,-720,760,1040): arbusto(x,335,.9,'5DAF62')
    elif lugar=='arbol':
        h3=loma(210,26,.0025,1.,'82C97C','5CAB66',110)
        for x,s in((-1250,1.4),(-1010,1.1),(1010,1.15),(1260,1.45)): arbol(x,h3(x)+20,s,'5AAE70')
        # gran árbol de los faroles
        c.new_path(); c.move_to(-150,350); c.curve_to(-70,300,-88,100,-110,-60); c.curve_to(-130,-220,-250,-330,-420,-440); c.line_to(430,-440); c.curve_to(260,-330,130,-220,108,-60); c.curve_to(88,100,72,300,165,350); c.curve_to(60,330,-50,330,-150,350); fuente(c,q('8F5F48')); c.fill()
        for i in range(7): x=-60+i*20; c.new_path(); c.move_to(x,300); c.curve_to(x-8,150,x+10,40,x*1.3,-120); fuente(c,q('74492F')+(.45,)); c.set_line_width(6); c.stroke()
        for k,(cc,lu) in enumerate((('4FA665',-.12),('5BB56C',0),('7FCB78',.05))):
            for i in range(34-6*k): 
                a=R.uniform(0,1); x=-760+1520*a; y=-470-60*k+R.uniform(-70,60)+110*abs(a-.5)*2; r=R.uniform(80,135)-22*k; llena(c,x,y,r,r*.8,q(cc,lu))
        for _ in range(150): hoja(c,R.uniform(-780,780),R.uniform(-640,-385),24,9,R.uniform(0,6),q('A9E38E')+(.6,))
        g0=loma(302,10,.004,3.,'93D47C','559F5C',150)
        for x in(-1130,-800,820,1150): arbusto(x,338,.95,'57A864')
    elif lugar=='rio':
        h3=loma(190,24,.003,5.,'8CCE80','62B06A',110)
        for x,s in((-1200,1.3),(-930,1.),(-650,.8),(700,.95),(980,1.2),(1230,1.45)): arbol(x,h3(x)+18,s,R.choice(['68BC78','5AAE70']))
        g=cairo.LinearGradient(0,215,0,330); g.add_color_stop_rgb(0,*q('BDEBF5')); g.add_color_stop_rgb(1,*q('63BFE0')); c.new_path(); c.move_to(-1400,232); c.curve_to(-600,206,500,250,1400,214); c.line_to(1400,322); c.curve_to(500,346,-500,300,-1400,330); c.close_path(); c.set_source(g); c.fill()
        for x in(-1000,-560,-140,520,900): llena(c,x,322,R.uniform(34,60),20,q('B8B3C6')); llena(c,x-8,316,24,9,q('DAD6E4'))
        g0=loma(338,8,.004,2.,'A2DD84','5FAE5B',150)
        for x in(-820,-790,-765,800,828,850): c.new_path(); c.move_to(x,360); c.curve_to(x,300,x+6,260,x+10,210); fuente(c,q('4E9B57')); c.set_line_width(6); c.stroke(); llena(c,x+10,206,9,28,q('8A5A44'))
    pasto(130,SUELO-20,700,'4F9E55'); flores(46,SUELO+45,690)
    return _arr(sf)

def _arr(sf):
    a=np.frombuffer(sf.get_data(),np.uint8).reshape(sf.get_height(),sf.get_stride()//4,4).copy(); a[...,3]=255
    return a

_E=[(random.Random(i).uniform(-1300,1300),random.Random(i+999).uniform(-690,-60),random.Random(i+5).uniform(1.6,4.2),i*1.7) for i in range(110)]
def gotas(c,t,x0,y0,x1,y1,n,al):
    c.set_line_cap(1); c.set_source_rgba(.86,.94,1,.75*al); c.set_line_width(4); w,h=x1-x0,y1-y0; c.new_path()
    for i in range(n):
        v=900+(i*37)%300; u=((i*0.618)%1*h+t*v)%h; x=x0+((i*137.5)%w+u*-.12)%w; c.move_to(x,y0+u); c.line_to(x-4,y0+u+34)
    c.stroke()
def arcoiris(c,al):
    for i,k in enumerate(('F2705E','FFB347','FFE75A','7ED2A6','7CC2F2','B39BE0')): c.new_path(); c.arc(60,330,760-i*32,math.pi,0); fuente(c,hx(k,.62*al)); c.set_line_width(33); c.stroke()
def _ventana(c,hora,t,lluvia,arco):
    X,Y,A,B=VENTANA; c.save(); c.new_path(); c.rectangle(X-A,Y-B,2*A,2*B); c.clip(); g=cairo.LinearGradient(0,Y-B,0,Y+B)
    for i,k in enumerate(CIELO[hora]): g.add_color_stop_rgb(i/2,*hx(k))
    c.set_source(g); c.paint(); ti,am=TINTE[hora]
    if hora=='noche': 
        llena(c,X+120,Y-90,38,38,hx('FFF6D8')); [llena(c,X-200+i*47,Y-150+(i*61)%170,3,3,(1,1,.9,.4+.5*math.sin(t*1.5+i)**2)) for i in range(10)]
    if arco>.01: c.save(); c.translate(X-10,Y+70); c.scale(.33,.33); c.translate(-60,-330); arcoiris(c,arco); c.restore()
    llena(c,X-120,Y+B+40,300,120,mez(hx('8FD07A'),ti,am)); llena(c,X+190,Y+B+40,260,96,mez(hx('6FBF6A'),ti,am))
    if lluvia>.01: gotas(c,t,X-A,Y-B-40,X+A,Y+B,46,lluvia)
    c.restore(); c.new_path(); c.move_to(X,Y-B); c.line_to(X,Y+B); c.move_to(X-A,Y); c.line_to(X+A,Y); fuente(c,mez(hx('B9784C'),ti,am)); c.set_line_width(16); c.stroke()
def vivo_atras(c,lugar,hora,t,luces,lluvia=0,arco=0):
    """Elementos que se mueven detrás de los personajes."""
    if lugar=="casa": return _ventana(c,hora,t,lluvia,arco)
    if arco>.01: arcoiris(c,arco)
    if hora=='noche':
        for x,y,r,f in _E: 
            if lugar=='arbol' and abs(x)<800 and y<-330: continue
            llena(c,x,y,r,r,(1,1,.92,.35+.45*math.sin(t*1.6+f)**2))
    else:
        for i,(x,y,s) in enumerate(((-900,-430,1.),(-100,-500,.8),(620,-400,1.15),(1250,-470,.9))):
            if lugar=='arbol': continue
            x=(x+t*9+1500)%3000-1500; al={'dia':.85,'gris':.55}.get(hora,.42)
            c.push_group()
            for dx,dy,r in((-70,8,38),(-22,-12,54),(36,-6,46),(82,12,30)): llena(c,x+dx*s,y+dy*s,r*s,r*s*.72,(1,.96,.95) if hora in('dia','gris') else hx('FFD9C9'))
            c.pop_group_to_source(); c.paint_with_alpha(al)
    if lugar=='rio':
        for i in range(16):
            x=((i*211+t*26)%2700)-1350; y=246+(i*37)%66; c.new_path(); c.move_to(x,y); c.curve_to(x+18,y-7,x+36,y-7,x+54,y); c.set_source_rgba(1,1,1,.5*abs(math.sin(t*.9+i))); c.set_line_width(4); c.set_line_cap(1); c.stroke()
    if lugar=='arbol':
        for i,(x,y) in enumerate(FAROLES):
            L=clamp(luces-i); a=math.sin(t*1.2+i*1.3)*.05; c.save(); c.translate(x,y-120); c.rotate(a); c.new_path(); c.move_to(0,-90); c.line_to(0,80); fuente(c,hx('5B4636')); c.set_line_width(4); c.stroke(); c.translate(0,120)
            if L>0:
                g=cairo.RadialGradient(0,0,10,0,0,190); g.add_color_stop_rgba(0,1,.85,.45,.7*L); g.add_color_stop_rgba(1,1,.75,.35,0); c.set_source(g); c.new_path(); elipse(c,0,0,190,190); c.fill()
            ap=hx(FCOL[i]); ap=mez(mez(ap,TINTE[hora][0],TINTE[hora][1]*.9),mez(ap,(1,1,.8),.35),L); s=1+.12*math.sin(clamp(L)*math.pi)
            c.scale(s,s); llena(c,0,0,42,46,ap); 
            for k in(20,): c.new_path(); elipse(c,0,0,k,46); c.set_source_rgba(0,0,0,.13); c.set_line_width(4); c.stroke()
            for yy in(-44,44): c.new_path(); c.rectangle(-20,yy-6,40,12); fuente(c,hx('5B4636')); c.fill()
            if L>0: llena(c,0,4,13*L,19*L,(1,1,.86,.9))
            c.restore()
def vivo_adelante(c,lugar,hora,t,lluvia=0):
    if lugar=='casa': return
    if lluvia>.01: gotas(c,t,-1350,-720,1350,640,210,lluvia)
    ti,am=TINTE[hora]; q=lambda h:mez(hx(h),ti,am)
    for i in range(20):   # pasto alto que se mece, delante
        x=-1300+i*137+(i*53)%60; y=575+(i*31)%50
        for k in(-2,-1,0,1,2):
            v=math.sin(t*1.5+i+k*.3)*10; c.new_path(); c.move_to(x+k*13-6,y+40); c.curve_to(x+k*15,y-20,x+k*20+v*.5,y-50,x+k*26+v,y-84+abs(k)*14); c.curve_to(x+k*20+v*.5+8,y-40,x+k*15+10,y-10,x+k*13+8,y+40); fuente(c,q('3F8F4F' if (i+k)%2 else '56A85A')); c.fill()
    if hora in('atardecer','noche'):
        for i in range(14):
            x=(i*197)%2300-1150+60*math.sin(t*.5+i*2); y=60+(i*83)%330+34*math.sin(t*.8+i); b=.5+.5*math.sin(t*2.2+i*1.9); b*=.9 if hora=='noche' else .5
            llena(c,x,y,13,13,(1,.95,.5,.16*b)); llena(c,x,y,4.5,4.5,(1,.97,.65,.9*b))
