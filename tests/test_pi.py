"""Contrastes matemáticos y verificación de las pistas decodificadas."""
import subprocess
import unittest

import numpy as np

from src.main import DIGITOS, FPS, FS, INICIOS, PUNTOS, VIDEO, hz


class Pruebas(unittest.TestCase):
    def test_pi(self):
        """Contrasta las primeras cien posiciones con la referencia dada. Sin entradas ni retorno."""
        self.assertEqual(DIGITOS[:100],
            '14159265358979323846264338327950288419716939937510'
            '58209749445923078164062862089986280348253421170679')
        self.assertEqual(len(set(PUNTOS)),153)
        self.assertEqual(len(DIGITOS),153)

    @unittest.skipUnless(VIDEO.exists(),'Se requiere el MP4')
    def test_luces(self):
        """Comprueba en gris cada celda antes y al encenderse. Sin entradas ni retorno."""
        orden = ['ffmpeg','-v','error','-i',str(VIDEO),'-vf','scale=540:960',
                 '-pix_fmt','gray','-f','rawvideo','-']
        with subprocess.Popen(orden,stdout=subprocess.PIPE) as lector:
            for k in range(1350):
                cuadro = np.frombuffer(lector.stdout.read(540*960),np.uint8).reshape(960,540)
                if k in INICIOS:
                    x,y = PUNTOS[INICIOS.index(k)]
                    x,y = int(x/2),y//2
                    zona = np.s_[y-8:y+8,x-7:x+7]
                    self.assertLess(anterior[zona].max(),145,k)
                    self.assertGreater(cuadro[zona].max(),185,k)
                anterior = cuadro
        self.assertEqual(lector.returncode,0)

    @unittest.skipUnless(VIDEO.exists(),'Se requiere el MP4')
    def test_notas(self):
        """Compara el máximo espectral de cada ataque con su frecuencia en Hz. Sin entradas ni retorno."""
        datos = subprocess.check_output(['ffmpeg','-v','error','-i',str(VIDEO),
                                         '-ac','1','-f','f32le','-'])
        audio = np.frombuffer(datos,'<f4')
        for k,d in zip(INICIOS,DIGITOS):
            i = k*FS//FPS
            espectro = abs(np.fft.rfft(audio[i:i+9600]*np.hanning(9600),n=FS))
            self.assertAlmostEqual(espectro.argmax(),hz[int(d)],delta=1)
