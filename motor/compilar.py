"""Arma un compilado: escenas de unión nuevas + episodios ya renderizados (sin su título ni su despedida), sin volver a codificar.
Uso: python3 motor/compilar.py episodios/comp01.yaml   (antes: motor/render.py del compilado y de cada episodio incluido)"""
import sys,os,glob,subprocess,yaml; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
from render import construir, RAIZ, SR, FPS
def cuadros(f): return int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
def piezas(id,todas):
    """(tramos, audio, subtítulos) de cada escena de un video ya renderizado."""
    ep=yaml.safe_load(open(f'{RAIZ}/episodios/{id}.yaml',encoding='utf8')); D=f'{RAIZ}/salida/{id}'; esc,_,_,subs,_=construir(ep,D+'/voces'); a,_=sf.read(D+'/audio.wav',dtype='float32'); r=[]
    for i,e in enumerate(esc):
        T=sorted(glob.glob(f'{D}/tramos/{i:02d}_*.mp4')); T=[x for x in T if 'parcial' not in x]; n=sum(map(cuadros,T)); assert n==round(e['dur']*FPS),f'{id} escena {i}: el guion cambió después del render ({n} cuadros, se esperaban {round(e["dur"]*FPS)})'
        if e['tipo'] and not todas: continue
        x=a[int(e['t0']*SR):int((e['t0']+e['dur'])*SR)].copy(); k=480; g=np.linspace(0,1,k)[:,None]; x[:k]*=g; x[-k:]*=g[::-1]
        r.append((T,x,[(p-e['t0'],q-e['t0'],s) for p,q,s in subs if e['t0']<=p<e['t0']+e['dur']],e['dur']))
    return r
def main():
    ep=yaml.safe_load(open(sys.argv[1],encoding='utf8')); D=f"{RAIZ}/salida/{ep['id']}"; nex=piezas(ep['id'],True); P=[]; caps=[]; t=0; j=0
    for e in ep['escenas']:
        if 'episodio' in e: q=piezas(e['episodio'],False); caps.append((t,yaml.safe_load(open(f"{RAIZ}/episodios/{e['episodio']}.yaml",encoding='utf8'))['titulo']))
        else: q=[nex[j]]; j+=1
        P+=q; t+=sum(x[3] for x in q)
    open(D+'/lista_final.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for p in P for f in p[0])); au=[]; subs=[]; t=0
    for T,x,s,d in P:
        n=round(d*SR); x=x[:n]; x=np.vstack([x,np.zeros((n-len(x),2),np.float32)]) if len(x)<n else x; au.append(x); subs+=[(t+a,t+b,c) for a,b,c in s]; t+=d
    sf.write(D+'/audio_final.wav',np.concatenate(au),SR); F=f"{D}/{ep['id']}_final.mp4"
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/lista_final.txt','-i',D+'/audio_final.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',F],check=True)
    h=lambda t:f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(t%1*1000):03d}'
    open(f"{D}/{ep['id']}_subtitulos_es.srt",'w',encoding='utf8').write('\n'.join(f'{i+1}\n{h(a)} --> {h(b+.25)}\n{c}\n' for i,(a,b,c) in enumerate(subs)))
    m='0:00 El álbum de Pampa\n'+'\n'.join(f'{int(a//60)}:{int(a%60):02d} {c}' for a,c in caps); open(D+'/capitulos.txt','w',encoding='utf8').write(m); print(f'Listo: {F} · {int(t//60)}:{t%60:04.1f}\n'+m)
if __name__=='__main__': main()
