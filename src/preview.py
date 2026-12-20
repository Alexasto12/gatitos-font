from PIL import Image, ImageDraw, ImageFont
import sys
T = "fonts/Gatitos-%s.ttf"
BG, INK, MUTED = (250, 246, 240), (42, 20, 24), (150, 130, 120)
W = 1400
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)

def block(draw, y, text, style, size, maxw=W - 100):
    f = ImageFont.truetype(T % style, size)
    words, line, lines = text.split(" "), "", []
    for w_ in words:
        t = (line + " " + w_).strip()
        if draw.textlength(t, font=f) > maxw and line:
            lines.append(line); line = w_
        else:
            line = t
    lines.append(line)
    for ln in lines:
        draw.text((50, y), ln, font=f, fill=INK); y += int(size * 1.25)
    return y

def make(out, full=True):
    img = Image.new("RGB", (W, 3900 if full else 1500), BG); d = ImageDraw.Draw(img)
    y = 40
    d.text((50, y), "Gatitos · referencia (tu dibujo) → fuente", font=lab, fill=MUTED); y += 50
    ref = Image.open("previews/referencia.png"); ref.thumbnail((520, 320))
    img.paste(ref, (50, y))
    f = ImageFont.truetype(T % "Regular", 300)
    d.text((640, y - 40), "Aa", font=f, fill=INK); y += 360
    rows = [("Regular", "ABCDEFGHIJKLM"), ("Regular", "NOPQRSTUVWXYZ"), ("Regular", "abcdefghijklm"),
            ("Regular", "nopqrstuvwxyz"), ("Regular", "0123456789 .,:;!?¡¿-'\"()/+=*"),
            ("Regular", "ÁÉÍÓÚÜÑ áéíóúüñ")]
    for st, t in rows:
        y = block(d, y, t, st, 120 if len(t) < 16 else 92)
    if full:
        y += 30
        for st in ["Regular", "Bold", "Italic", "BoldItalic"]:
            d.text((50, y), st, font=lab, fill=MUTED); y += 36
            y = block(d, y, "¡Miau! ¿Quién quiere atún? ***", st, 96) + 10
        d.text((50, y), "Texto corrido (Regular, 64 px)", font=lab, fill=MUTED); y += 36
        y = block(d, y, "El veloz murciélago hindú comía feliz cardillo y kiwi. La cigüeña tocaba el saxofón detrás del palenque de paja.", "Regular", 64)
        d.text((50, y), "Tamaño pequeño (Regular, 32 px)", font=lab, fill=MUTED); y += 36
        y = block(d, y, "Los gatitos duermen dieciséis horas al día, y el resto del tiempo lo pasan tirando cosas de la mesa.", "Regular", 32)
    img = img.crop((0, 0, W, y + 40))
    img.save(out)

make(sys.argv[1] if len(sys.argv) > 1 else "previews/preview.png")
