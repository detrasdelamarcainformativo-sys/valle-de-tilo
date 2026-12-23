---
name: valle-de-tilo
description: Produce episodios y Shorts del canal infantil "El Valle de Tilo" con presupuesto cero. Usar cuando pidan un episodio, un Short, la tanda semanal, o cambiar personajes, voces o escenarios de Tilo, Pampa y Chispa.
---
# El Valle de Tilo · estudio de animación a costo cero

Todo corre en esta carpeta: guion YAML -> voces -> animación -> música -> video. **Nunca** usar APIs, créditos ni servicios pagos (tampoco conectores de video que consuman créditos).

## Flujo
1. Copiar esta carpeta a un directorio de trabajo con permiso de escritura. `pip install -r requirements.txt` (hace falta ffmpeg con rubberband). La voz (~330 MB) se descarga sola de GitHub la primera vez.
2. Escribir `episodios/epNN.yaml` tomando `ep01.yaml` como modelo de formato, no de historia. Numerar siguiendo la lista de episodios de abajo o lo que diga la persona.
3. `python3 motor/validar.py episodios/epNN.yaml`
4. `python3 motor/render.py episodios/epNN.yaml --cuadros 3,20,45,...` -> mirar 10 o más cuadros: nadie tapado, nada cortado, cara y gesto acordes con lo que se dice.
5. `python3 motor/render.py episodios/epNN.yaml` en segundo plano (unos 4 a 8 min con 2 núcleos). Deja en `salida/epNN/` el .mp4, los subtítulos .srt y la miniatura.
6. Entregar .mp4, miniatura, .srt y los datos de `youtube:` para pegar. **Una persona ve y aprueba cada video antes de publicar.** Nunca decir que algo está publicado sin comprobarlo.

Plan: 1 episodio de 5 a 7 min (martes) + 2 Shorts (jueves y sábado) por semana, y 1 compilado de 15 a 20 min por mes. Detalle en TANDA_SEMANAL.md. Si no alcanza el tiempo, entregar menos videos, nunca peores.

## Biblia de la serie
Edad: 3 a 6. Español latino neutro ("tú"). Duración: 5 a 7 min (orientativo: unas 600 palabras, 7 escenas y 3 o 4 momentos de juego dan 5 min; medir con --cuadros, que informa la duración real).
- **Tilo** (él): brotecito naranja, curioso e impulsivo. Propone la primera idea, que suele fallar de forma graciosa. El brote de su cabeza se mueve con el ánimo.
- **Pampa** (ella): mulita con anteojos, planificadora y serena. Hace listas. Si se pone nerviosa se hace bolita. No da sermones: cuenta lo que le pasa a ella.
- **Chispa** (ella): luciérnaga veloz y sensible. Su luz muestra lo que siente (`luz` 0 a 1).
- **Narrador**: cálido y breve; abre y cierra, no explica lo que ya se ve.

Cada historia: un deseo concreto -> un problema -> dos intentos fallidos y graciosos -> una estrategia real que el niño puede practicar en casa -> un momento de participación con pausa verdadera -> cierre con una pregunta para hablar con un adulto querido.
Variar siempre: tema, lugar, hora, quién tiene el problema, quién lo resuelve, tipo de participación (respirar, contar, buscar, adivinar, moverse). No repetir la respiración en todos: YouTube no monetiza el contenido que parece hecho con la misma plantilla.
Nunca: marcas, personajes ajenos, miedo, burla, castigos, consejos médicos, retos peligrosos, pedir suscripción a los niños, "mira otro video".

Episodios hechos: ver ESTADO.md. Ideas: ep06 El eco del valle (escuchar) · ep07 Pampa dice que no (límites) · ep08 El farol roto (reparar y pedir perdón).

## Formato de pasos
`{de, di, set, sfx, antes, pausa, vel}` habla · `{espera: s}` acción sin voz · `{respirar: 1, inhala, exhala, luz, solo, camara}` respiración guiada.
`set` anima personajes o `mundo` durante `dur` segundos.
- Personaje: `x` (-480 a 480), `y` (360 = suelo; Chispa vuela de 0 a 200), `s`, `cara`, `gesto`, `luz`, `bola` (Pampa), `salto`, `temblor`, `vueltas`, `mareo`. Separar al menos 330 en x.
- Mundo: `cx, cy, z` (cámara; 1 = plano general, 1.45 = medio, 1.75 = primer plano) y `luces` (0 a 7, solo `arbol`).
- Caras: normal feliz risa sorpresa triste nervios pensar calma mareo. Gestos: reposo saludar festejo pensar panza explicar senalar senalar_izq flor diente.
- Participación: `numero: 1` muestra un número grande; `{adivina: 3.8}` muestra un `?` con reloj y deja responder.
- Objetos (en `inicio` y `set`, como un personaje; `op` 0/1 los oculta o muestra, `frente: 1` los pone delante): manta canasta lista_mojada nube charco carpa rana tambor semilla brote maceta regadera sombra_gigante oso linterna torre bloques barco tabla puente arroyo piedra cartel manzano farolito album. `capa` ordena los que se superponen (mayor = más adelante).
- Mundo, además: `lluvia` 0/1, `arcoiris` 0/1, `sacude` 0 a 1.6.
- Ritmo del episodio: `pausa_base` (.5) y `vel_base` (.93) dan un tono más tranquilo.
- Fondos: pradera arbol rio casa × dia atardecer noche gris. Música: alegre duda calma magica. Sfx: pop brillo apagar boing fiu giro farol gota trueno pisoton rana tambor pasos soplar. Ambiente: grillos lluvia.
- Escenas especiales: `tipo: titulo` y `tipo: final` (con `texto`). Vertical: `vertical: true`, `z` cercano a .86 y x entre -205 y 205 con `s` cercano a .75.
Cada 5 o 6 episodios, sumar un fondo o un objeto nuevo en `motor/fondos.py` para que la serie crezca.

## Compilados
`episodios/comp01.yaml` es el modelo: escenas de unión nuevas y `{episodio: epNN}` donde entra cada cuento. Pasos: renderizar cada episodio y el compilado con `render.py`, y después `python3 motor/compilar.py episodios/compNN.yaml`. No vuelve a codificar y deja `capitulos.txt`. Falla a propósito si un guion cambió después de su render. Para GitHub (máximo 100 MB) hacer una copia liviana con ffmpeg.

## Voces
Kokoro-82M, licencia Apache 2.0. En español conviene evitar frases sueltas muy cortas con "luz" o "volvió": se entienden mal. No usar voces Piper en español: varias parten de un modelo base (lessac) cuyos datos tienen una licencia restrictiva.

## Publicación
Hasta que Google apruebe la auditoría de la API, programar desde YouTube Studio (hasta 15 archivos por tanda): "Es contenido creado para niños: Sí". Después: `publicar/subir_youtube.py`, siempre con `--probar` primero y `--aprobado` solo si la persona aprobó ese video. Las credenciales quedan en su computadora, jamás en el chat.
