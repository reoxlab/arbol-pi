# Árbol de π · Reox Lab v1.0.0

Se calculan los decimales de π con mpmath. Se leen de izquierda a derecha y de arriba abajo. La copa ocupa 12 filas de longitudes impares, desde 1 hasta 23. El tronco ocupa tres filas de tres dígitos. La estrella identifica la constante y queda fuera del conteo.

Se requiere Python 3.11 o posterior, FFmpeg con libx264, ffprobe, DejaVu Sans Mono y Montserrat variable en `~/.fonts/Montserrat-Variable.ttf`. Desde la raíz se ejecuta

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m src.main
.venv/bin/python -m unittest -v
```

Se genera el corto en `video/arbol-pi-9x16-v100.mp4`, junto con el audio PCM y la portada del segundo 30. Las pruebas de imagen y sonido requieren el MP4. En `datos/mediciones.json` se guardan los dígitos, los fotogramas de encendido y las frecuencias en Hz.

Música propia CC0 1.0. Melodía de π generada por código.
