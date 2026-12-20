# Gatitos

Fuente tipográfica de display donde cada letra es un gato. Nace de un boceto a mano de la **A** y la **a**; el resto del alfabeto sigue la misma idea: la anatomía del gato forma la estructura de la letra (en la A, la boca hace de barra).

![Preview](previews/preview.png)

## Variantes

| Archivo | Estilo |
|---|---|
| `fonts/Gatitos-Regular.ttf` | Regular (400) |
| `fonts/Gatitos-Bold.ttf` | Bold (700) |
| `fonts/Gatitos-Italic.ttf` | Italic |
| `fonts/Gatitos-BoldItalic.ttf` | Bold Italic |

96 glifos: A-Z, a-z, 0-9, puntuación básica (`. , : ; ! ? ¡ ¿ - ' " ( ) / + = *`) y acentos del español (á é í ó ú ü ñ y sus mayúsculas). El `*` es una huella.

## Algunas ideas

- **H**: la barra es la nariz con los bigotes.
- **W / w**: la boca del gato (ω) con la nariz encima.
- **L**: gato tumbado; la barra es el cuerpo y el palo la cola levantada.
- **T**: gato tumbado encima de un poste.
- **C, G, O**: gatos dormidos y enroscados.
- **E, F**: los brazos acaban en patitas. **U**: gato panza arriba.
- **0**: ovillo de lana. **8**: gato sentado.

| Mayúsculas | Minúsculas |
|---|---|
| ![](previews/mayusculas.png) | ![](previews/minusculas.png) |

Boceto original:

![Referencia](previews/referencia.png)

## Uso

Pensada para títulos y tamaños grandes. Con texto de unos 32 px se sigue leyendo, pero los detalles finos (bigotes, rayas) desaparecen. No incluye kerning.

```css
@font-face {
  font-family: "Gatitos";
  src: url("fonts/Gatitos-Regular.ttf") format("truetype");
  font-weight: 400;
}
```

## Cómo se genera

Todo es procedural: cada glifo se define en `src/glyphs.py` como trazos (con un grosor W), más cabezas, colas afiladas, patitas, bigotes y caras. El grosor es un parámetro, así que la negrita se regenera con otro W en vez de engordarse; la cursiva es la misma geometría inclinada 12°.

```bash
pip install fonttools skia-pathops shapely pillow
python3 src/glyphs.py      # genera svg/<Estilo>/<glifo>.svg
python3 src/build_ttf.py   # SVG -> fonts/*.ttf (fontTools)
python3 src/preview.py     # previews/preview.png
```

Ejecutar desde la raíz del repo.

## Licencia

[SIL Open Font License 1.1](OFL.txt). Puedes usarla, modificarla y redistribuirla libremente (también en proyectos comerciales); lo único que no se permite es vender la fuente por sí sola.
