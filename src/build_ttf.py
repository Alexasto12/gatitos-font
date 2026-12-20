"""Lee los SVG de cada estilo y monta el TTF con fontTools."""
import json, glob, os, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import SVGPath
from fontTools.ttLib.removeOverlaps import removeOverlaps
sys.path.insert(0, os.path.dirname(__file__))
from glyphs import CMAP

FAMILY = "Gatitos"
STYLES = {"Regular": (400, 0x40, 0, 0), "Bold": (700, 0x20, 1, 0),
          "Italic": (400, 0x01, 2, -12), "BoldItalic": (700, 0x21, 3, -12)}


def build(style, svgdir, out):
    weight, fssel, macstyle, angle = STYLES[style]
    adv = json.load(open(f"{svgdir}/_advances.json"))
    order = [".notdef"] + sorted(adv)
    glyphs, metrics = {}, {}
    ymin, ymax = 0, 0
    for name in order:
        pen = TTGlyphPen(None)
        if name == ".notdef":
            for c in [[(50, 0), (50, 700), (450, 700), (450, 0)], [(100, 50), (400, 50), (400, 650), (100, 650)]]:
                pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
            glyphs[name] = pen.glyph(); metrics[name] = (500, 50); continue
        svg = SVGPath(f"{svgdir}/{name}.svg", transform=(1, 0, 0, -1, 0, 0))
        bp = BoundsPen(None); svg.draw(bp)
        svg.draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=False))
        glyphs[name] = pen.glyph()
        if bp.bounds:
            ymin = min(ymin, bp.bounds[1]); ymax = max(ymax, bp.bounds[3])
        metrics[name] = (adv[name], round(bp.bounds[0]) if bp.bounds else 0)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({ord(ch): gn for ch, gn in CMAP.items()})
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    asc, dsc = int(ymax) + 10, int(ymin) - 10
    fb.setupHorizontalHeader(ascent=asc, descent=dsc)
    full = f"{FAMILY} {style}" if style != "Regular" else FAMILY
    sub = {"Regular": "Regular", "Bold": "Bold", "Italic": "Italic", "BoldItalic": "Bold Italic"}[style]
    fb.setupNameTable({"familyName": FAMILY, "styleName": sub, "uniqueFontIdentifier": f"{FAMILY}-{style}-1.0",
                       "fullName": f"{FAMILY} {sub}", "psName": f"{FAMILY}-{style}", "version": "Version 1.000",
                       "designer": "Alejandro Cabrera Carrasco", "copyright": "Copyright (c) 2026 Alejandro Cabrera Carrasco",
                       "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
                       "licenseInfoURL": "https://openfontlicense.org"})
    fb.setupOS2(usWeightClass=weight, fsSelection=fssel, sTypoAscender=asc, sTypoDescender=dsc,
                sTypoLineGap=0, usWinAscent=asc, usWinDescent=-dsc, sxHeight=480, sCapHeight=700,
                achVendID="ALXS")
    fb.setupPost(italicAngle=angle)
    fb.font["head"].macStyle = macstyle
    removeOverlaps(fb.font)   # limpia solapes y direcciones de contorno
    fb.save(out)
    print(out, len(order), "glifos", asc, dsc)


if __name__ == "__main__":
    os.makedirs("fonts", exist_ok=True)
    for st in STYLES:
        build(st, f"svg/{st}", f"fonts/{FAMILY}-{st}.ttf")
