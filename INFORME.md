# Árbol de π v1.0.0 · Informe para revisión de Francisco

Se obtuvieron 153 decimales de π con mpmath en Magi. Se truncó el resultado con 30 cifras de guarda. Las primeras 100 posiciones coinciden con la referencia proporcionada. La copa contiene 144 dígitos distribuidos en 12 filas, mientras que el tronco contiene nueve. Se excluyó del conteo el símbolo π de la estrella.

## Sonido

Se utilizó la escala pentatónica mayor de do con la de referencia a 440 Hz. A los dígitos del 0 al 9 se asignaron do, re, mi, sol y la de las octavas 4 y 5, en ese orden. Las frecuencias se encuentran en `datos/mediciones.json`. Se sintetizaron las notas con NumPy mediante senos, dos armónicos y una envolvente de ataque y decaimiento.

Se dejó la melodía sola para distinguir cada ataque, incluso cuando se repite un dígito. Se omitió el tema épico. El primer dígito se enciende a los 0,5 s y el último a los 35,97 s, con intervalos de siete fotogramas o 11 200 muestras por canal. Desde los 36 s se utilizan acordes de la misma escala para el veredicto y la tarjeta.

Música propia CC0 1.0. Melodía de π generada por código. Los decimales son un hecho matemático. No se utilizaron grabaciones de terceros.

## Verificación

Con ffprobe se midieron 45,000 s en ambas pistas. Se obtuvieron 1350 fotogramas H.264 de 1080 × 1920 a 30 fotogramas por segundo y audio AAC estéreo a 48 kHz. Se extrajo la portada del fotograma 900 del MP4.

Se aprobaron las tres pruebas de unittest. En el video decodificado se verificó el incremento de luminancia de cada posición respecto al fotograma anterior. En los primeros 200 ms de cada nota se comparó el máximo del espectro con la frecuencia asignada. Las 153 notas cumplieron la tolerancia de 1 Hz.

Se revisaron los fotogramas 0, 45, 675, 1140 y 1300. Se leen el gancho, el símbolo π, los dígitos en Montserrat y el código del plano intermedio. Se distingue el total de 153 decimales en el veredicto y se lee @reoxlab en la tarjeta de cierre.

## Repositorios y publicación

Se trabajó en la rama local dev. Los dos envíos de dev fallaron. Gitea (origin) respondió `Push to create is not enabled for users.` GitHub (github) respondió `ERROR: Repository not found.` Queda pendiente el envío a ambos remotos. Se conservaron los archivos audiovisuales en video/ fuera de Git. Se excluyeron del repositorio público las instrucciones internas y el registro de ejecución.

La fecha prevista es el domingo 20 de diciembre de 2026 a las 09:00 CST. Los textos de TEXTOS.md quedan sujetos a revisión de Francisco. No se programaron publicaciones ni se modificaron las de las 12:00 y las 19:00.
