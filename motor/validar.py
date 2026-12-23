"""Revisa un guion antes de renderizar: nombres, gestos, caras, duración estimada y repetición con otros episodios."""
import sys,os,glob,yaml; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from personajes import CARAS,GESTOS,DIBUJO; from sonido import AC,sfx; from fondos import CIELO; from objetos import OBJETOS
p=sys.argv[1]; ep=yaml.safe_load(open(p,encoding='utf8')); er=[]; pal=0; lin=[]
def props(q,d,donde):
    if q in OBJETOS: return
    if q not in DIBUJO and q!='mundo': er.append(f'{donde}: personaje desconocido "{q}"')
    if d.get('cara','normal') not in CARAS: er.append(f'{donde}: cara "{d["cara"]}"')
    if d.get('gesto','reposo') not in GESTOS: er.append(f'{donde}: gesto "{d["gesto"]}"')
for i,e in enumerate(ep['escenas']):
    if 'episodio' in e: continue
    if e['fondo'] not in('pradera','arbol','rio','casa') or e['hora'] not in CIELO: er.append(f'escena {i}: fondo u hora')
    if e.get('musica','calma') not in AC: er.append(f'escena {i}: música "{e["musica"]}"')
    for q,d in e.get('inicio',{}).items(): props(q,d,f'escena {i} inicio')
    for j,s in enumerate(e.get('pasos',[])):
        w=f'escena {i} paso {j}'
        for q,d in s.get('set',{}).items():
            props(q,d,w)
            if q!='mundo' and q not in e['inicio']: er.append(f'{w}: "{q}" no está en inicio')
        if 'sfx' in s:
            try: sfx(s['sfx'])
            except KeyError: er.append(f'{w}: efecto "{s["sfx"]}"')
        if 'di' in s:
            pal+=len(s['di'].split()); lin.append(s['di'])
            if s['de']!='narrador' and s['de'] not in e['inicio']: er.append(f'{w}: habla "{s["de"]}" sin estar en escena')
        elif not s.get('respirar') and 'espera' not in s and 'adivina' not in s: er.append(f'{w}: falta di, espera, adivina o respirar')
otras=set()
for f in glob.glob(os.path.dirname(os.path.abspath(p))+'/*.yaml'):
    if os.path.abspath(f)!=os.path.abspath(p): otras|={s['di'] for e in yaml.safe_load(open(f,encoding='utf8'))['escenas'] if 'episodio' not in e for s in e.get('pasos',[]) if 'di' in s}
rep=[l for l in lin if l in otras and len(l.split())>3]
if not ep.get('vertical') and lin and len(rep)/len(lin)>.15: er.append(f'demasiadas líneas repetidas de otros episodios: {rep}')
if len(ep.get('youtube',{}).get('titulo',''))>100: er.append('título de YouTube de más de 100 caracteres')
print('\n'.join('✗ '+x for x in er) if er else f'✓ Guion válido · {len(lin)} líneas · {pal} palabras'); sys.exit(bool(er))
