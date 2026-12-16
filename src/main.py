"""Generación del corto vertical desde la raíz del repositorio."""
import json
import math
import random
import subprocess
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from mpmath import mp
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ORO, LUZ, VINO = "#CCA757", "#FFF2D4", "#80001E"
FILAS = list(range(1, 24, 2)) + [3]*3
PUNTOS = [(540+38*(j-(n-1)/2), 532+59*i)
          for i, n in enumerate(FILAS) for j in range(n)]
FPS, FS = 30, 48000
INICIOS = [15+7*i for i in range(len(PUNTOS))]
NOTAS = "Do4 Re4 Mi4 Sol4 La4 Do5 Re5 Mi5 Sol5 La5".split()
hz = [440*2**(s/12) for s in (-9,-7,-5,-2,0,3,5,7,10,12)]
VIDEO = Path("video/arbol-pi-9x16-v100.mp4")


def decimales(n):
    """Devuelve n cifras tras el punto de π por truncamiento, con 30 cifras de guarda."""
    with mp.workdps(n+30):
        return str(int(mp.pi*10**n))[1:]


DIGITOS = decimales(len(PUNTOS))


def sonido():
    """Escribe el WAV estéreo y devuelve su pico PCM relativo. El tiempo se mide en s."""
    mezcla = np.zeros((45*FS, 2))
    for i, (cuadro, d) in enumerate(zip(INICIOS, DIGITOS)):
        inicio = cuadro*FS//FPS
        t = np.arange(int(1.6*FS))/FS
        f = hz[int(d)]
        fase = 2*np.pi*f*t
        onda = np.sin(fase)+.24*np.sin(2*fase)+.09*np.sin(3*fase)
        nota = onda*(1-np.exp(-550*t))*np.exp(-5*t)*np.minimum(1,(1.6-t)*20)
        pan = (PUNTOS[i][0]-540)/1800
        mezcla[inicio:inicio+len(t)] += nota[:,None]*[1-pan,1+pan]
    # Cadencia con las mismas notas de la escala para cerrar ambos planos.
    for segundo, acorde in [(36,[0,2,3,5]),(39,[1,3,4]),(42,[0,3,5,7])]:
        for k, d in enumerate(acorde):
            inicio = int((segundo+.115*k)*FS)
            t = np.arange(int(2.6*FS))/FS
            tono = np.sin(2*np.pi*hz[d]*t)*(1-np.exp(-70*t))*np.exp(-1.65*t)
            mezcla[inicio:inicio+len(t)] += (.48*tono*np.minimum(1,(2.6-t)*8))[:,None]
    pcm = np.rint(mezcla*(26000/np.abs(mezcla).max())).astype('<i2')
    with wave.open('video/pi.wav','wb') as salida:
        salida.setparams((2,2,FS,0,'NONE',''))
        salida.writeframes(pcm.tobytes())
    return float(np.abs(pcm).max()/32768)


@lru_cache(None)
def fuente(px, peso):
    """Devuelve Montserrat de altura nominal px y peso variable, o monoespaciada con peso cero."""
    if not peso:
        return ImageFont.truetype('DejaVuSansMono.ttf',px)
    f = ImageFont.truetype(str(Path.home()/'.fonts/Montserrat-Variable.ttf'),px)
    f.set_variation_by_axes([peso])
    return f


def rotulo(im, y, cadena, px, color=LUZ, peso=650, x=540):
    """Dibuja el texto centrado en (x,y) en píxeles, con color y peso dados. Sin retorno."""
    f = fuente(px,peso)
    a,b,c,d = f.getbbox(cadena)
    assert c-a <= 1050, cadena
    ImageDraw.Draw(im).text((round(x-(a+c)/2),round(y-(b+d)/2)),cadena,color,font=f)


def fondo():
    """Devuelve el lienzo RGB con cabecera y destellos de posiciones reproducibles."""
    im = Image.new('RGB',(1080,1920),'#131315')
    dibujo = ImageDraw.Draw(im)
    azar = random.Random(314)
    for _ in range(390):
        x,y = azar.randrange(1080),azar.randrange(1920)
        if abs(x-540) > max(135,(y-420)*.55) and 380<y<1440:
            r = azar.choice([1,1,2,3])
            dibujo.ellipse((x-r,y-r,x+r,y+r),azar.choice(['#624c31','#483829',ORO]))
            if r==3:
                dibujo.line((x-8,y,x+8,y),ORO)
                dibujo.line((x,y-10,x,y+10),ORO)
    logo = Image.open('assets/logo-v2.png').resize((100,100))
    mascara = Image.new('L',logo.size)
    ImageDraw.Draw(mascara).ellipse((0,0,99,99),255)
    im.paste(logo,(351,50),mascara)
    rotulo(im,100,'Reox Lab',52,LUZ,730,605)
    dibujo.rounded_rectangle((321,171,759,235),32,VINO)
    rotulo(im,203,'Simulado con Python',34)
    return im


def arbol(base):
    """Devuelve una copia del fondo con estrella y todas las posiciones aún apagadas."""
    im = base.copy()
    vertices = []
    for i in range(10):
        a = math.pi*i/5
        r = 86 if i%2==0 else 44
        vertices.append((540+r*math.sin(a),425-r*math.cos(a)))
    ImageDraw.Draw(im).polygon(vertices,ORO)
    rotulo(im,425,'π',56,'#131315',800)
    for (x,y),d in zip(PUNTOS,DIGITOS):
        rotulo(im,y,d,46,'#51463A',600,x)
    return im


@lru_cache(None)
def brillo(d, nivel):
    """Devuelve una luz RGBA de un dígito, desde el reposo cero hasta el máximo siete."""
    luz = Image.new('RGBA',(100,100))
    rotulo(luz,50,d,46,ORO,700,50)
    halo = luz.getchannel('A').filter(ImageFilter.GaussianBlur(10))
    luz.paste('#FFB632',(0,0,100,100),halo.point([min(255,int(v*(.65+nivel*.55))) for v in range(256)]))
    rotulo(luz,50,d,46,LUZ if nivel else '#F2C96E',700,50)
    return luz


def encender(im, i, nivel):
    """Pega en im la luz del índice i con intensidad nivel. Modifica la imagen sin devolverla."""
    x,y = PUNTOS[i]
    luz = brillo(DIGITOS[i],nivel)
    im.paste(luz,(int(x)-50,y-50),luz)


def planos():
    """Produce los cuadros RGB en orden temporal. Solo se actualiza el dígito en curso."""
    base = fondo()
    fijo = arbol(base)
    rotulo(fijo,296,'La melodía de π',58,LUZ,750)
    for k in range(1350):
        if k>=1260:
            if k==1260:
                im = base.copy()
                im.paste(Image.open('assets/logo-v2.png').resize((440,440)),(320,430))
                rotulo(im,989,'Ciencia y tecnología',75)
                rotulo(im,1094,'sin humo',102,ORO,800)
                rotulo(im,1320,'Suscríbete',55)
                rotulo(im,1425,'@reoxlab',78,ORO)
            yield im
            continue
        n = min(len(DIGITOS),max(0,(k-15)//7+1))
        if n and k==INICIOS[n-1]:
            encender(fijo,n-1,0)
        im = fijo.copy()
        if n and k-INICIOS[n-1]<7:
            encender(im,n-1,7-k+INICIOS[n-1])
        if k<90:
            rotulo(im,1510,'¿Cuántos decimales de π',61)
            rotulo(im,1595,'caben en este árbol?',64,ORO)
        elif k<1080:
            rotulo(im,1495,f"{n} decimales",72,ORO,750)
            if 600<=k<720:
                rotulo(im,1605,'for d in DIGITOS:',48,LUZ,0)
                rotulo(im,1670,'    f = hz[int(d)]',48,LUZ,0)
            elif k>=945:
                rotulo(im,1620,'¿Cuántos habrá al terminar?',53)
            else:
                rotulo(im,1620,'Cada dígito suena al encenderse.',44)
        else:
            rotulo(im,1545,str(n),182,ORO,800)
            rotulo(im,1700,'decimales de π',62)
        yield im


def construir():
    """Genera audio, MP4, portada decodificada y mediciones en disco. Sin argumentos ni retorno."""
    VIDEO.parent.mkdir(exist_ok=True)
    Path('datos').mkdir(exist_ok=True)
    pico = sonido()
    orden = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s','1080x1920','-r','30','-i','-','-i','video/pi.wav','-c:v','libx264',
             '-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac',
             '-b:a','256k','-movflags','+faststart',str(VIDEO)]
    with subprocess.Popen(orden,stdin=subprocess.PIPE) as proceso:
        for im in planos():
            proceso.stdin.write(im.tobytes())
    if proceso.returncode:
        raise RuntimeError('Falló FFmpeg')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss','30','-i',str(VIDEO),
                    '-frames:v','1','video/arbol-pi-portada.png'],check=True)
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate,channels',
        '-of','json',str(VIDEO)]))
    info.update(decimales=len(PUNTOS),filas=FILAS,secuencia=DIGITOS,
                escala='Pentatónica mayor de Do',pico_PCM=pico,
                notas={i:dict(nota=nota,Hz=hz[i]) for i,nota in enumerate(NOTAS)},
                fotogramas_de_encendido=INICIOS)
    Path('datos/mediciones.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    construir()
