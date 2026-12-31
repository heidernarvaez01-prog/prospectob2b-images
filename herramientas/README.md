# Piezas de LinkedIn (Prospecto B2B y APaCHe)

Preparación (una vez por sesión): `cd herramientas && npm i && cd ..` (requiere Python con Playwright, Pillow y ffmpeg).

- Carrusel: `python3 herramientas/piezas.py carrusel spec.json carpeta/` → `1.png…N.png` y `carrusel.pdf`.
- Clip de 8 s: `python3 herramientas/piezas.py clip spec.json salida.mp4 vista.png`.
- Ver el banco de animaciones: `python3 herramientas/piezas.py banco banco.png`.

Animaciones: `lottie/catalogo.csv` dice qué muestra cada una y para qué temas sirve. `lottie/uso.csv` registra cuáles ya se usaron: no repitas una animación usada en los últimos 15 días hábiles en la misma marca. Los colores se pasan solos a la paleta de cada marca.

## Formato del spec
`{"marca":"pb"|"ap","laminas":[...]}`. Texto entre `**dobles asteriscos**` se resalta. Campos comunes: `tag`, `titulo`, `texto`, `kicker` (etiqueta arriba a la derecha), `invertida` (fondo oscuro en pb / crema en ap).

| tipo | campos |
|---|---|
| portada | titulo, tag, numero (opcional), lottie (opcional), escala, tam |
| ilustracion | lottie, escala, tag, titulo, texto |
| barras | titulo, barras [[etiqueta, valor]], formato ("{v} %"), fuente |
| formula | titulo, bloques [..], destacado |
| checklist | titulo, items [..] |
| tarjetas | titulo, tarjetas [[num, palabra, frase]] (3) |
| mito | mito, realidad, texto |
| pasos | titulo, pasos [..] |
| comparacion | titulo, izq/der {titulo, barras [[etiqueta, valor, texto]]}, nota |
| cierre | titulo, url, texto, tam |

Clip: `{"marca","lottie","escala","kicker","tag","titulo","chips":[..],"pie_izq","pie_der"}`.

Reglas: menos de 25 palabras por lámina, titulares sin cortar ni puntos suspensivos, cifras solo con fuente, revisar cada PNG antes de publicar.
