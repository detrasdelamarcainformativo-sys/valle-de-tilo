"""Sube y programa un episodio con la API oficial de YouTube (YouTube Data API v3, sin costo).

IMPORTANTE: usalo recién cuando Google haya aprobado la auditoría de tu proyecto. Antes de eso, YouTube deja
bloqueado en PRIVADO todo lo que se sube por API; hasta entonces programá desde YouTube Studio.

Uso:  python3 publicar/subir_youtube.py ep01 --fecha 2027-01-12T18:00:00-03:00 --aprobado
Necesita credenciales.json (OAuth "app de escritorio", tuya) en esta carpeta. Nunca lo compartas ni lo subas a un repo público."""
import argparse, datetime as dt, os, sys, yaml
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.join(AQUI,'..'); PERM=['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.force-ssl']
A=argparse.ArgumentParser(); A.add_argument('id'); A.add_argument('--fecha',required=True); A.add_argument('--aprobado',action='store_true',help='confirma que una persona vio y aprobó el video'); A.add_argument('--probar',action='store_true',help='muestra lo que enviaría, sin subir'); a=A.parse_args()
ep=yaml.safe_load(open(f'{RAIZ}/episodios/{a.id}.yaml',encoding='utf8')); y=ep['youtube']; D=f'{RAIZ}/salida/{a.id}/{a.id}'
f=dt.datetime.fromisoformat(a.fecha)
if f.tzinfo is None: sys.exit('La fecha necesita zona horaria, por ejemplo 2027-01-12T18:00:00-03:00')
if f<=dt.datetime.now(dt.timezone.utc): sys.exit('La fecha tiene que ser futura.')
if len(y['titulo'])>100: sys.exit('El título supera los 100 caracteres.')
if not os.path.exists(D+'.mp4'): sys.exit('Falta el video: primero corré motor/render.py')
cuerpo=dict(snippet=dict(title=y['titulo'],description=y['descripcion'],tags=y['etiquetas'],categoryId='1',defaultLanguage='es',defaultAudioLanguage='es'),
            status=dict(privacyStatus='private',publishAt=f.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),selfDeclaredMadeForKids=True))
if a.probar: print(yaml.safe_dump(cuerpo,allow_unicode=True,sort_keys=False)); sys.exit()
if not a.aprobado: sys.exit('Falta --aprobado: nada se sube sin que una persona haya visto el video.')
from google_auth_oauthlib.flow import InstalledAppFlow; from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request; from googleapiclient.discovery import build; from googleapiclient.http import MediaFileUpload
tok=AQUI+'/token.json'; c=Credentials.from_authorized_user_file(tok,PERM) if os.path.exists(tok) else None
if not c or not c.valid:
    if c and c.expired and c.refresh_token: c.refresh(Request())
    else: c=InstalledAppFlow.from_client_secrets_file(AQUI+'/credenciales.json',PERM).run_local_server(port=0)
    open(tok,'w').write(c.to_json()); os.chmod(tok,0o600)
yt=build('youtube','v3',credentials=c); r=yt.videos().insert(part='snippet,status',body=cuerpo,media_body=MediaFileUpload(D+'.mp4',chunksize=8<<20,resumable=True)); res=None
while res is None:
    s,res=r.next_chunk()
    if s: print(f'{s.progress():.0%}')
v=res['id']
if os.path.exists(D+'_miniatura.jpg'): yt.thumbnails().set(videoId=v,media_body=MediaFileUpload(D+'_miniatura.jpg')).execute()
yt.captions().insert(part='snippet',body=dict(snippet=dict(videoId=v,language='es',name='Español')),media_body=MediaFileUpload(D+'_subtitulos_es.srt')).execute()
e=yt.videos().list(part='status',id=v).execute()['items'][0]['status']; print('Subido:',v,'| estado real en YouTube:',e['privacyStatus'],'| se publica:',e.get('publishAt','SIN PROGRAMAR'))
