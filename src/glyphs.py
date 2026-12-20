"""Gatitos v2: cada letra integra anatomia felina en su estructura.
Cabezas como terminales, colas afiladas como trazos, patitas como remates,
bigotes y narices como barras, caras dentro de las contraformas."""
import math, os, json
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry.polygon import orient

C, X, ASC, DSC = 700, 480, 740, -230
U = unary_union


class G:
    def __init__(s, W):
        s.W = W; s.h = W / 2; s.e = (W - 120) * 1.2

    # ---------- geometria basica ----------
    def S(s, pts, w=None):
        w = w or s.W
        return LineString(pts).buffer(w / 2, quad_segs=16, cap_style="round", join_style="round")

    @staticmethod
    def arc(cx, cy, rx, ry, a0, a1):
        n = max(8, int(abs(a1 - a0) / 3))
        return [(cx + rx*math.cos(math.radians(a0 + (a1 - a0)*i/n)),
                 cy + ry*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]

    @staticmethod
    def bez(p0, p1, p2, p3, n=36):
        o = []
        for i in range(n + 1):
            t = i/n; u = 1 - t
            o.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                      u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
        return o

    def taper(s, pts, w0, w1):
        """trazo que se afila (colas, bigotes): casco convexo de circulos consecutivos"""
        L = [0.0]
        for a, b in zip(pts, pts[1:]):
            L.append(L[-1] + math.dist(a, b))
        tot = L[-1] or 1
        cs = [Point(p).buffer(max(1.5, (w0 + (w1 - w0)*(l/tot)**0.8)/2), quad_segs=10) for p, l in zip(pts, L)]
        return U([U([a, b]).convex_hull for a, b in zip(cs, cs[1:])])

    # ---------- piezas felinas ----------
    def ear(s, x, yc, lean=0.0, k=1.0):
        bw = s.W*k
        tri = Polygon([(x - bw/2, yc), (x + bw/2, yc), (x + lean*s.W, yc + s.h + .62*s.W*k)])
        return tri.buffer(-s.W*.07).buffer(s.W*.11, join_style="round")

    def head(s, x, y, r=None, ears=(130, 60), eyes=1, face=0):
        """cabeza redonda con orejas; eyes=1 ojo cerrado (en negativo), 2 = dos ojos cerrados"""
        r = r or s.W*.78
        def p(a, rr): return (x + rr*math.cos(math.radians(a)), y + rr*math.sin(math.radians(a)))
        hd = U([Point(x, y).buffer(r, quad_segs=16)] +
               [Polygon([p(a - 27, r*.82), p(a + 27, r*.82), p(a, r*1.72)]).buffer(r*.06) for a in ears])
        cut = []
        lw = max(r*.2, 15)
        if eyes == 1:
            ex = x + face*r*.3
            cut.append(s.S(s.arc(ex, y + r*.18, r*.36, r*.3, 205, 335), lw))
        elif eyes == 2:
            for dx in (-.38, .38):
                cut.append(s.S(s.arc(x + dx*r, y + r*.08, r*.24, r*.22, 200, 340), lw))
        return hd.difference(U(cut)) if cut else hd

    def paw(s, x, y, ang, k=1.0):
        """remate en patita: almohadilla + 3 deditos"""
        W = s.W*k; d = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        pad = Point(x + d[0]*W*.08, y + d[1]*W*.08).buffer(W*.56, quad_segs=16)
        toes = []
        for da in (-50, 0, 50):
            a = math.radians(ang + da)
            toes.append(Point(x + math.cos(a)*W*.78, y + math.sin(a)*W*.78).buffer(W*.27, quad_segs=10))
        return U([pad] + toes)

    def tail(s, pts, w0=None, w1=None, stripes=()):
        w0 = w0 or s.W*.82; w1 = w1 or s.W*.26
        t = s.taper(pts, w0, w1)
        if stripes:
            cuts = []
            for f in stripes:
                i = int(f*(len(pts) - 1)); a, b = pts[i], pts[min(i + 1, len(pts) - 1)]
                ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi/2
                dx, dy = math.cos(ang)*s.W*.7, math.sin(ang)*s.W*.7
                cuts.append(LineString([(a[0] - dx, a[1] - dy), (a[0] + dx, a[1] + dy)]).buffer(s.W*.065, cap_style="flat"))
            t = t.difference(U(cuts))
        return t

    def whisker(s, x, y, ang, ln, bend=0.0):
        a = math.radians(ang); d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
        p3 = (x + d[0]*ln, y + d[1]*ln)
        p1 = (x + d[0]*ln*.35 + n[0]*bend*ln, y + d[1]*ln*.35 + n[1]*bend*ln)
        p2 = (x + d[0]*ln*.7 + n[0]*bend*ln, y + d[1]*ln*.7 + n[1]*bend*ln)
        return s.taper(s.bez((x, y), p1, p2, p3, 20), s.W*.24, s.W*.1)

    def nose(s, x, y, k=1.0):
        W = s.W*k
        return Polygon([(x - .3*W, y + .14*W), (x + .3*W, y + .14*W), (x, y - .22*W)]).buffer(.07*W)

    def mouth(s, x, y, k=1.0):
        W = s.W*k
        return U([s.S(s.arc(x - .18*W, y, .18*W, .16*W, 180, 360), .13*s.W),
                  s.S(s.arc(x + .18*W, y, .18*W, .16*W, 180, 360), .13*s.W)])

    def slit(s, x, y, k=1.0):
        return affinity.scale(Point(x, y).buffer(1, quad_segs=12), s.W*.11*k, s.W*.21*k)

    def dot_eye(s, x, y, k=1.0):
        return Point(x, y).buffer(s.W*.15*k, quad_segs=12)


# ====================================================================== glifos
def build(W):
    g = G(W); h, e = g.h, g.e
    S, arc, bez, ear, tail, head, paw = g.S, g.arc, g.bez, g.ear, g.tail, g.head, g.paw
    yt, yb = C - h, h
    xt, at, yd = X - h, ASC - h, DSC + h
    gl = {}
    def pt(cx, cy, rx, ry, a): return (cx + rx*math.cos(math.radians(a)), cy + ry*math.sin(math.radians(a)))

    # ---------------- MAYUSCULAS ----------------
    def A():   # tu A: boca como barra, ojos triangulares, barriga, cola
        w = 500 + e; L, R = h, w - h; r = .78*W
        body = S([(L, yb), (L, yt - r)] + arc(L + r, yt - r, r, r, 180, 90) + arc(R - r, yt - r, r, r, 90, 0) + [(R, yb)])
        mouth = S(bez((L, .56*C), (L + (R - L)*.3, .66*C), (R - (R - L)*.3, .66*C), (R, .56*C)), .42*W)
        belly = S([(L, .2*C), (R, .2*C)], .85*W)
        g0 = U([body, mouth, belly, ear(L + .12*W, yt - .05*W, -.18), ear(R - .12*W, yt - .05*W, .18)])
        se = W*.19; eyes = []
        for x in (w/2 - .55*W, w/2 + .55*W):
            top = yt - h
            eyes.append(Polygon([(x - se, top + 20), (x + se, top + 20), (x + se, top), (x, top - 1.6*se), (x - se, top)]).buffer(W*.03))
        tl = tail(bez((L, .3*C), (L - 1.7*W, .26*C), (L - 1.6*W, .62*C), (L - 1.15*W, .76*C)), W*.8, W*.4)
        return U([g0, tl] + eyes)

    def B():   # gato de perfil: cuenco de arriba = cabeza (bigotes), abajo = cuerpo, cola
        w = 480 + e; L, R = h, w - h; R1 = R - .3*W; ym = .55*C
        r1, r2 = (yt - ym)/2, (ym - yb)/2
        hx = R1 - r1
        return U([S([(L, yb), (L, yt)]),
                  S([(L, yt), (hx, yt)] + arc(hx, ym + r1, r1, r1, 90, -90) + [(L, ym)]),
                  S([(L, ym), (R - r2, ym)] + arc(R - r2, yb + r2, r2, r2, 90, -90) + [(L, yb)]),
                  ear(hx + .15*W, yt, .2), ear(L + .55*W, yt, -.05, .85),
                  g.dot_eye(hx + .25*W, ym + r1 + .05*W),
                  g.whisker(R1 + .3*W, ym + r1 + .1*W, 12, 1.0*W, .08), g.whisker(R1 + .3*W, ym + r1 - .15*W, -12, 1.0*W, -.08),
                  tail(bez((L, yb + .1*W), (L - 1.4*W, yb), (L - 1.5*W, .32*C), (L - 1.0*W, .46*C)), stripes=(.45, .65))])

    def C_():  # gato dormido enroscado: cabeza arriba, cola afilada abajo
        w = 560 + e; cx, cy = w/2, C/2; rx, ry = cx - h, cy - h
        hx, hy = pt(cx, cy, rx, ry, 52)
        return U([S(arc(cx, cy, rx, ry, 52, 265)),
                  tail(arc(cx, cy, rx, ry, 262, 318) + [pt(cx, cy, rx*.86, ry*.8, 330)], W, W*.25, stripes=(.5,)),
                  head(hx, hy, W*1.05, ears=(115, 50), face=.5)])

    def D():   # cara de frente: ojos, nariz, boca y bigotes dentro del cuenco
        w = 560 + e; L, R = h, w - h; x0 = L + (R - L)*.32; rx = R - x0; ry = (yt - yb)/2
        cxi = (L + R)/2 + .1*W; cy = C/2
        face = [g.slit(cxi - .62*W, cy + .7*W), g.slit(cxi + .62*W, cy + .7*W), g.nose(cxi, cy + .05*W),
                g.mouth(cxi, cy - .28*W)]
        wh = [g.whisker(cxi - .45*W, cy - .05*W, 188, 1.0*W, -.05), g.whisker(cxi - .45*W, cy - .25*W, 202, .95*W, -.05),
              g.whisker(cxi + .45*W, cy - .05*W, -8, 1.0*W, .05), g.whisker(cxi + .45*W, cy - .25*W, -22, .95*W, .05)]
        return U([S([(L, yb), (L, yt), (x0, yt)] + arc(x0, cy, rx, ry, 90, -90) + [(L, yb)]),
                  ear(L + .05*W, yt, -.15), ear(x0 + .4*rx, yt - .08*W, .18)] + face + wh)

    def E():   # gato estirandose: los brazos acaban en patitas
        w = 470 + e; L, R = h, w - h
        return U([S([(L, yb), (L, yt)]), S([(L, yt), (R - .6*W, yt)]), S([(L, C/2), (R - .9*W, C/2)]),
                  S([(L, yb), (R - .6*W, yb)]),
                  paw(R - .6*W, yt, 0, .85), paw(R - .9*W, C/2, 0, .8), paw(R - .6*W, yb, 0, .85),
                  ear(L - .05*W, yt, -.18)])

    def F():
        w = 460 + e; L, R = h, w - h
        return U([S([(L, yb), (L, yt)]), S([(L, yt), (R - .6*W, yt)]), S([(L, C*.48), (R - .9*W, C*.48)]),
                  paw(R - .6*W, yt, 0, .85), paw(R - .9*W, C*.48, 0, .8), ear(L - .05*W, yt, -.18)])

    def G_():  # enroscado: cabeza arriba, el espolon es la cola metida
        w = 580 + e; cx, cy = w/2, C/2; rx, ry = cx - h, cy - h
        hx, hy = pt(cx, cy, rx, ry, 52)
        return U([S(arc(cx, cy, rx, ry, 52, 360)),
                  tail(bez((cx + rx, cy), (cx + rx*.7, cy + .45*W), (cx + rx*.25, cy + .3*W), (cx + rx*.05, cy - .15*W)), W, W*.28),
                  head(hx, hy, W*1.05, ears=(115, 50), face=.5)])

    def H():   # la barra es nariz + bigotes que atraviesan la cara
        w = 520 + e; L, R = h, w - h; cx = w/2; y0 = .47*C
        return U([S([(L, yb), (L, yt)]), S([(R, yb), (R, yt)]),
                  ear(L, yt, -.18), ear(R, yt, .18), g.nose(cx, y0 + .1*W, 1.3), g.mouth(cx, y0 - .32*W),
                  g.whisker(cx - .3*W, y0 + .12*W, 177, cx + .5*W, -.03), g.whisker(cx - .3*W, y0 - .15*W, 190, cx + .4*W, -.04),
                  g.whisker(cx + .3*W, y0 + .12*W, 3, cx + .5*W, .03), g.whisker(cx + .3*W, y0 - .15*W, -10, cx + .4*W, .04),
                  g.slit(cx - .65*W, .72*C), g.slit(cx + .65*W, .72*C)])

    def I():   # gato sentado de frente: cabeza arriba, patitas abajo
        w = 3.4*W; cx = w/2
        return U([S([(cx, yb), (cx, yt)]), head(cx, yt - .1*W, W*.95, ears=(128, 52), eyes=2),
                  Point(cx - .58*W, yb + .02*W).buffer(W*.55), Point(cx + .58*W, yb + .02*W).buffer(W*.55)])

    def J():   # cabeza arriba, el gancho es la cola
        w = 460 + e; L, R = h, w - h; cy = .36*C; rx = (R - L)/2
        return U([S([(R, yt), (R, cy)]),
                  tail(arc(L + rx, cy, rx, cy - yb, 0, -180) + [(L, cy + .08*C), (L + .3*W, cy + .16*C)], W, W*.28, stripes=(.55,)),
                  head(R, yt + .05*W, W*1.0, ears=(125, 55), face=.3)])

    def K():   # el brazo es una pata levantada, la pierna una cola
        w = 520 + e; L, R = h, w - h; j = (L + (R - L)*.3, .5*C)
        return U([S([(L, yb), (L, yt)]), S([(L + .3*W, .42*C), (R - .45*W, yt - .45*W)]), paw(R - .45*W, yt - .45*W, 48, .85),
                  tail(bez(j, (R - .6*W, .3*C), (R - .1*W, .02*C), (R + .55*W, .16*C)), W, W*.28, stripes=(.6,)),
                  ear(L, yt, -.15)])

    def L_():  # gato tumbado: la barra es el cuerpo, el palo la cola levantada
        w = 520 + e; L, R = h, w - h
        return U([tail(bez((L, yb + .2*W), (L, .55*C), (L - .1*W, yt + .1*W), (L + .75*W, yt - .05*W)), W, W*.28, stripes=(.55, .72)),
                  S([(L, yb), (R - .7*W, yb)]), head(R - .55*W, yb + .5*W, W*1.0, ears=(110, 48), face=.5)])

    def M():   # las puntas son orejas y la V acaba en nariz
        w = 660 + e; L, R = h, w - h; cx = w/2; vy = .34*C
        return U([S([(L, yb), (L, yt), (cx, vy), (R, yt), (R, yb)]),
                  ear(L, yt, -.2, 1.15), ear(R, yt, .2, 1.15), g.nose(cx, vy - .02*W, 2.4)])

    def N():   # cabeza asomando arriba, diagonal atigrada
        w = 560 + e; L, R = h, w - h
        diag = S([(L, yt), (R, yb)])
        cuts = U([LineString([(L + (R - L)*f - .6*W, yt - (yt - yb)*f - .25*W), (L + (R - L)*f + .6*W, yt - (yt - yb)*f + .25*W)]).buffer(W*.065, cap_style="flat")
                  for f in (.38, .52, .66)])
        return U([S([(L, yb), (L, yt)]), diag.difference(cuts), S([(R, yb), (R, yt - .4*W)]),
                  head(R, yt, W*1.0, ears=(125, 55), face=.3)])

    def O():   # gato enroscado visto desde arriba: cabeza + cuerpo que acaba en cola
        w = 600 + e; cx, cy = w/2, C/2; rx, ry = cx - h, cy - h
        hx, hy = pt(cx, cy, rx, ry, 112)
        return U([S(arc(cx, cy, rx, ry, 120, 330)),
                  tail(arc(cx, cy, rx, ry, 326, 445), W, W*.22, stripes=(.35, .55)),
                  head(hx, hy, W*1.05, ears=(150, 85), face=-.2)])

    def P():   # cabeza de perfil sobre el palo: el cuenco es la cara
        w = 500 + e; L, R = h, w - h; ym = .4*C; r = (yt - ym)/2; hx = R - r
        return U([S([(L, yb), (L, yt), (hx, yt)] + arc(hx, ym + r, r, r, 90, -90) + [(L, ym)]),
                  ear(hx + .1*W, yt, .2), ear(L + .55*W, yt, -.05, .85), g.dot_eye(hx + .2*W, ym + r + .1*W),
                  g.whisker(R + .3*W, ym + r + .05*W, 10, 1.0*W, .08), g.whisker(R + .3*W, ym + r - .2*W, -14, 1.0*W, -.08)])

    def Q():   # cara de frente + cola atigrada como trazo de la Q
        w = 600 + e; cx, cy = w/2, C/2; rx, ry = cx - h, cy - h
        st = pt(cx, cy, rx, ry, -55)
        return U([S(arc(cx, cy, rx, ry, 0, 360)), ear(*pt(cx, cy, rx, ry, 122), -.15), ear(*pt(cx, cy, rx, ry, 58), .15),
                  g.slit(cx - .62*W, cy + .55*W), g.slit(cx + .62*W, cy + .55*W), g.nose(cx, cy - .15*W), g.mouth(cx, cy - .5*W),
                  tail(bez(st, (cx + rx*.9, -.14*C), (cx + rx + 1.3*W, -.14*C), (cx + rx + 1.35*W, .28*C)), W*.85, W*.28, stripes=(.45, .65))])

    def R_():  # cabeza de perfil + la pierna acaba en patita
        w = 520 + e; L, R = h, w - h; ym = .42*C; Rb = R - .3*W; r = (yt - ym)/2; hx = Rb - r
        return U([S([(L, yb), (L, yt), (hx, yt)] + arc(hx, ym + r, r, r, 90, -90) + [(L, ym)]),
                  S([(L + (R - L)*.42, ym), (R - .35*W, yb + .35*W)]), paw(R - .35*W, yb + .35*W, -40, .85),
                  ear(hx + .1*W, yt, .2), ear(L + .55*W, yt, -.05, .85), g.dot_eye(hx + .2*W, ym + r + .1*W),
                  g.whisker(Rb + .3*W, ym + r + .05*W, 10, .9*W, .08), g.whisker(Rb + .3*W, ym + r - .2*W, -14, .9*W, -.08)])

    def S_up(top=C, wid=500, hr=1.0, small=False):  # cuerpo en S: cabeza arriba, cola abajo
        w = wid + e; cx = w/2; ytt, ym = top - h, top/2; rx = cx - h
        r1, r2 = (ytt - ym)/2, (ym - yb)/2
        p1 = arc(cx, ym + r1, rx*.95, r1, 35, 270); p2 = arc(cx, ym - r2, rx, r2, 90, -95)
        p3 = arc(cx, ym - r2, rx, r2, -95, -160)
        hx, hy = p1[0]
        return U([S(p1 + p2), tail(p3 + [pt(cx, ym - r2, rx*.85, r2*.75, -175)], W, W*.26, stripes=() if small else (.5,)),
                  head(hx, hy, W*hr, ears=(115, 45), face=.5)])

    def T():   # gato tumbado encima de un poste
        w = 600 + e; L, R = h, w - h; cx = w/2 - .2*W
        return U([S([(L + .6*W, yt), (R - .5*W, yt)]), S([(cx, yt), (cx, yb)]),
                  head(L + .6*W, yt + .1*W, W*1.0, ears=(130, 68), face=-.4),
                  tail(bez((R - .5*W, yt), (R + .35*W, yt), (R + .3*W, yt - 1.5*W), (R - .15*W, yt - 2.1*W)), W*.9, W*.26, stripes=(.45, .65))])

    def U_():  # panza arriba: las dos patas al aire
        w = 560 + e; L, R = h + .2*W, w - h - .2*W; cy = .42*C; rx = (R - L)/2
        return U([S([(L, yt - .45*W), (L, cy)] + arc(L + rx, cy, rx, cy - yb, 180, 360) + [(R, yt - .45*W)]),
                  paw(L, yt - .45*W, 100, .92), paw(R, yt - .45*W, 80, .92)])

    def V():   # cabeza en V: puntas-oreja y bigotes
        w = 580 + e; L, R = h, w - h; cx = w/2; f = .45
        lx, ly = L + (cx - L)*f, yt - (yt - yb)*f
        return U([S([(L, yt), (cx, yb), (R, yt)]), ear(L, yt, -.2, 1.15), ear(R, yt, .2, 1.15),
                  g.whisker(lx - .3*W, ly, 172, 1.0*W, -.06), g.whisker(lx - .3*W, ly - .25*W, 192, .9*W, -.06),
                  g.whisker(2*cx - lx + .3*W, ly, 8, 1.0*W, .06), g.whisker(2*cx - lx + .3*W, ly - .25*W, -12, .9*W, .06)])

    def W_():  # la boca del gato (ω) con la nariz encima
        w = 760 + e; L, R = h, w - h; cx = w/2; rw = (cx - L)/2; cyw = .42*C; peak = .6*C
        return U([S([(L, yt)] + arc(L + rw, cyw, rw, cyw - yb, 180, 360) + [(cx, peak)]),
                  S([(cx, peak)] + arc(cx + rw, cyw, rw, cyw - yb, 180, 360) + [(R, yt)]),
                  g.nose(cx, peak + h + .3*W, 1.9)])

    def X_():  # patitas abajo, dos colas que se cruzan arriba
        w = 560 + e; L, R = h, w - h; cx, cy = w/2, C*.45
        return U([S([(cx, cy), (L + .45*W, yb + .3*W)]), S([(cx, cy), (R - .45*W, yb + .3*W)]),
                  paw(L + .45*W, yb + .3*W, -125, .82), paw(R - .45*W, yb + .3*W, -55, .82),
                  tail(bez((cx + .4*W, cy - .5*W), (cx - .3*W, cy + .6*W), (L + .2*W, yt), (L - .45*W, yt - .45*W)), W, W*.26),
                  tail(bez((cx - .4*W, cy - .5*W), (cx + .3*W, cy + .6*W), (R - .2*W, yt), (R + .45*W, yt - .45*W)), W, W*.26)])

    def Y():   # orejas arriba, bigotes en el cruce
        w = 560 + e; L, R = h, w - h; cx = w/2; j = (cx, .45*C)
        return U([S([(L, yt), j, (R, yt)]), S([j, (cx, yb)]), ear(L, yt, -.2, 1.15), ear(R, yt, .2, 1.15),
                  g.nose(cx, j[1] + .9*W, 1.1),
                  g.whisker(cx - .35*W, j[1] - .05*W, 200, 1.2*W, .1), g.whisker(cx - .35*W, j[1] - .3*W, 222, 1.0*W, .1),
                  g.whisker(cx + .35*W, j[1] - .05*W, -20, 1.2*W, -.1), g.whisker(cx + .35*W, j[1] - .3*W, -42, 1.0*W, -.1)])

    def Z():   # cabeza en la barra de arriba, cola en la de abajo
        w = 540 + e; L, R = h, w - h
        return U([S([(L + .6*W, yt), (R, yt), (L, yb), (R - .5*W, yb)]),
                  head(L + .6*W, yt + .1*W, W*1.0, ears=(130, 68), face=-.4),
                  tail(bez((R - .5*W, yb), (R + .5*W, yb - .1*W), (R + .75*W, .3*C), (R + .4*W, .5*C)), W, W*.26, stripes=(.5,))])

    for k, f in dict(A=A, B=B, C=C_, D=D, E=E, F=F, G=G_, H=H, I=I, J=J, K=K, L=L_, M=M, N=N, O=O, P=P,
                     Q=Q, R=R_, S=S_up, T=T, U=U_, V=V, W=W_, X=X_, Y=Y, Z=Z).items():
        gl[k] = f()

    # ---------------- MINUSCULAS ----------------
    r0 = (xt - yb)/2; cy0 = X/2
    def ring(L): return S(arc(L + r0, cy0, r0, r0, 0, 360))
    tailup = lambda x, d=1: tail(bez((x, yb + .2*W), (x, .62*ASC), (x, at + .1*W), (x + d*.75*W, at - .05*W)), W, W*.28)

    def a():   # tu a: gato sentado de perfil
        L = h; R = L + 2*r0
        return U([ring(L), S([(R, xt), (R, .3*X)]),
                  tail(bez((R, .3*X), (R, yb - .15*W), (R + 1.35*W, yb - .15*W), (R + 1.3*W, .75*X)), W*.78, W*.42),
                  ear(R - .12*W, xt, .18)])

    def b():   # el palo es la cola levantada
        L = h; cx = L + r0
        return U([tailup(L), ring(L), ear(*pt(cx, cy0, r0, r0, 62), .2), g.dot_eye(cx + .55*r0, cy0 + .2*r0, .8)])

    def c():   # dormido: cabeza arriba, cola abajo
        L = h; cx = L + r0
        hx, hy = pt(cx, cy0, r0, r0, 50)
        return U([S(arc(cx, cy0, r0, r0, 50, 270)), tail(arc(cx, cy0, r0, r0, 268, 322) + [pt(cx, cy0, r0*.85, r0*.8, 335)], W, W*.25),
                  head(hx, hy, W*.85, ears=(115, 48), face=.5)])

    def d():
        L = h; R = L + 2*r0; cx = L + r0
        return U([ring(L), tailup(R, -1), ear(*pt(cx, cy0, r0, r0, 118), -.2), g.dot_eye(cx - .55*r0, cy0 + .2*r0, .8)])

    def e_():  # la barra es la cola metida, remate en cola
        L = h; rx = r0*1.1; cx = L + rx; yb_ = cy0 - .1*X
        return U([S([(L, yb_), (L + 2*rx - .1*W, yb_)], .4*W), S(arc(cx, cy0, rx, r0, -12, 265)),
                  tail(arc(cx, cy0, rx, r0, 262, 300) + [pt(cx, cy0, rx*1.02, r0*.9, 312)], W, W*.3),
                  ear(*pt(cx, cy0, rx, r0, 82), .18)])

    def f():   # el gancho termina en cabeza mirando abajo
        xs = h + .9*W; rf = .85*W
        hx, hy = xs + rf + .35*W, at - rf + .1*W
        return U([S([(xs, yb), (xs, at - rf)] + arc(xs + rf, at - rf, rf, rf, 180, 60)),
                  S([(xs - .9*W, xt), (xs + 1.2*W, xt)]), head(hx, hy, W*.8, ears=(105, 40), face=.4)])

    def g_():  # cuenco con oreja, la cola es el descendente
        L = h; R = L + 2*r0
        return U([ring(L), S([(R, xt), (R, -20)]),
                  tail(arc(R - r0*.95, -20, r0*.95, -20 - yd, 0, -150) + [(L - .1*W, -.12*X)], W, W*.28),
                  ear(R, xt, .2)])

    def h_():  # cola arriba, la pata derecha acaba en patita
        L = h; R = L + 2*r0; rr = .55*X
        return U([tailup(L), S([(L, xt - rr*.5)] + arc((L + R)/2, xt - rr*.5, (R - L)/2, rr*.5, 180, 0) + [(R, yb + .35*W)]),
                  paw(R, yb + .3*W, -90, .78)])

    def i(): cx = h + .3*W; return U([S([(cx, yb), (cx, xt)]), head(cx, X + .9*W, W*.55, eyes=0)])

    def j():
        cx = h + 1.3*W
        return U([S([(cx, xt), (cx, -20)]), tail(arc(cx - 1.1*W, -20, 1.1*W, -20 - yd, 0, -165) + [(cx - 2.3*W, -.1*X)], W, W*.28),
                  head(cx, X + .9*W, W*.55, eyes=0)])

    def k():
        L = h; R = L + 330 + e
        return U([S([(L, yb), (L, at)]), S([(L + .3*W, .32*X), (R - .4*W, xt - .35*W)]), paw(R - .4*W, xt - .35*W, 45, .75),
                  S([(L + (R - L)*.38, .45*X), (R, yb)]), ear(L, at, .15)])

    def l(): return tailup(h + .4*W)

    def m():
        L = h; r1 = (330 + e)/4 + 70; rr = .45*X; x1 = L + 2*r1; x2 = x1 + 2*r1
        return U([S([(L, yb), (L, xt)]),
                  S([(L, xt - rr*.6)] + arc(L + r1, xt - rr*.6, r1, rr*.6, 180, 0) + [(x1, yb)]),
                  S([(x1, xt - rr*.6)] + arc(x1 + r1, xt - rr*.6, r1, rr*.6, 180, 0) + [(x2, yb + .35*W)]),
                  paw(x2, yb + .3*W, -90, .78), ear(L, xt, -.1)])

    def n():
        L = h; R = L + 2*r0 - .2*W; rr = .5*X
        return U([S([(L, yb), (L, xt)]), S([(L, xt - rr*.5)] + arc((L + R)/2, xt - rr*.5, (R - L)/2, rr*.5, 180, 0) + [(R, yb + .35*W)]),
                  paw(R, yb + .3*W, -90, .78), ear(L, xt, -.1)])

    def o():   # mini gato enroscado
        L = h; cx = L + r0
        hx, hy = pt(cx, cy0, r0, r0, 112)
        return U([S(arc(cx, cy0, r0, r0, 122, 330)), tail(arc(cx, cy0, r0, r0, 326, 442), W, W*.22),
                  head(hx, hy, W*.85, ears=(150, 85), face=-.2)])

    def p_():  # el cuenco es la cara mirando a la derecha
        L = h; cx = L + r0
        return U([S([(L, yd), (L, xt)]), ring(L), ear(*pt(cx, cy0, r0, r0, 70), .2), g.dot_eye(cx + .45*r0, cy0 + .2*r0, .8),
                  g.whisker(L + 2*r0 + .3*W, cy0, 8, .8*W, .08), g.whisker(L + 2*r0 + .3*W, cy0 - .22*W, -14, .8*W, -.08)])

    def q():   # cara mirando a la izquierda, descendente = cola
        L = h + .9*W; R = L + 2*r0; cx = L + r0
        return U([ring(L), tail([(R, xt)] + bez((R, xt), (R, .2*X), (R, yd + .3*W), (R + .7*W, yd)), W, W*.28),
                  ear(*pt(cx, cy0, r0, r0, 110), -.2), g.dot_eye(cx - .45*r0, cy0 + .2*r0, .8),
                  g.whisker(L - .3*W, cy0, 172, .8*W, -.08), g.whisker(L - .3*W, cy0 - .22*W, 194, .8*W, .08)])

    def r():   # gato asomandose: el hombro acaba en cabeza
        L = h; rr = 1.05*W
        return U([S([(L, yb), (L, xt)]), S([(L, xt - rr)] + arc(L + rr, xt - rr, rr, rr, 180, 90)),
                  head(L + rr + .45*W, xt - .05*W, W*.82, ears=(115, 50), face=.5)])

    def s(): return S_up(X, 410, .8, True)

    def t():
        xs = h + .9*W
        return U([S([(xs, X + .35*X), (xs, .3*X)]),
                  tail(bez((xs, .3*X), (xs, yb - .15*W), (xs + 1.25*W, yb - .15*W), (xs + 1.2*W, .62*X)), W*.78, W*.42),
                  S([(xs - .9*W, xt), (xs + 1.1*W, xt)]), ear(xs, X + .35*X, .15)])

    def u():   # panza arriba
        L = h + .15*W; R = L + 2*r0 - .1*W; cy = .48*X
        return U([S([(L, xt - .35*W), (L, cy)] + arc((L + R)/2, cy, (R - L)/2, cy - yb, 180, 360) + [(R, xt - .35*W)]),
                  paw(L, xt - .35*W, 100, .78), paw(R, xt - .35*W, 80, .78)])

    def v():
        w = 2*r0 + W + e*.5; L, R = h, w - h
        return U([S([(L, xt), (w/2, yb), (R, xt)]), ear(L, xt, -.2), ear(R, xt, .2),
                  g.whisker(R - .25*W, .45*X, 0, .8*W, .06), g.whisker(L + .25*W, .45*X, 180, .8*W, -.06)])

    def w_():  # la boca ω
        w = 3*r0 + W + e*.5; L, R = h, w - h; cx = w/2; rw = (cx - L)/2; cyw = .42*X; peak = .6*X
        return U([S([(L, xt)] + arc(L + rw, cyw, rw, cyw - yb, 180, 360) + [(cx, peak)]),
                  S([(cx, peak)] + arc(cx + rw, cyw, rw, cyw - yb, 180, 360) + [(R, xt)]), g.nose(cx, peak + h + .22*W, 1.5)])

    def x():
        w = 2*r0 + W; L, R = h, w - h; cx, cy = w/2, X*.42
        return U([S([(cx, cy), (L, yb)]), S([(cx, cy), (R, yb)]),
                  tail(bez((cx + .3*W, cy - .4*W), (cx - .2*W, cy + .4*W), (L + .1*W, xt), (L - .4*W, xt - .35*W)), W, W*.26),
                  tail(bez((cx - .3*W, cy - .4*W), (cx + .2*W, cy + .4*W), (R - .1*W, xt), (R + .4*W, xt - .35*W)), W, W*.26)])

    def y():
        w = 2*r0 + W + e*.5; L, R = h, w - h; cx = w/2
        return U([S([(L, xt), (cx, yb + .1*W)]), ear(L, xt, -.2),
                  tail(bez((R, xt), (cx, .0*X), (cx - .35*W, yd + .3*W), (L - .3*W, yd + .1*W)), W, W*.28),
                  ear(R, xt, .2)])

    def z():
        w = 2*r0 + W + .4*W; L, R = h, w - h
        return U([S([(L + .5*W, xt), (R, xt), (L, yb), (R - .4*W, yb)]), head(L + .5*W, xt + .08*W, W*.82, ears=(130, 68), face=-.4),
                  tail(bez((R - .4*W, yb), (R + .4*W, yb - .1*W), (R + .6*W, .35*X), (R + .3*W, .6*X)), W, W*.26)])

    for kk, ff in dict(a=a, b=b, c=c, d=d, e=e_, f=f, g=g_, h=h_, i=i, j=j, k=k, l=l, m=m, n=n, o=o, p=p_,
                       q=q, r=r, s=s, t=t, u=u, v=v, w=w_, x=x, y=y, z=z).items():
        gl[kk] = ff()

    # ---------------- DIGITOS ----------------
    dw = 480 + e; L, R = h, dw - h; cx = dw/2; rx = (R - L)/2
    # 0 = ovillo de lana
    zr, zry = rx*.95, C/2 - h
    inner = affinity.scale(Point(cx, C/2).buffer(1, quad_segs=32), zr - h, zry - h)
    threads = U([S(arc(cx - zr*1.15, C/2, zr*1.25, zry*1.05, -60, 60), .26*W),
                 S(arc(cx + zr*1.15, C/2 + .2*W, zr*1.25, zry*1.05, 120, 240), .26*W)]).intersection(inner)
    gl["zero"] = U([S(arc(cx, C/2, zr, zry, 0, 360)), threads,
                    g.taper(bez(pt(cx, C/2, zr, zry, -60), (R + .4*W, -.02*C), (R + .9*W, .05*C), (R + 1.1*W, .2*C)), W*.4, W*.2)])
    gl["one"] = U([S([(cx, yb), (cx, yt)]), S([(cx, yt), (cx - 1.2*W, yt - .9*W)]), S([(L + .3*W, yb), (R - .3*W, yb)])])
    ry2 = .27*C
    gl["two"] = S(arc(cx, yt - ry2, rx, ry2, 160, -25) + [(L, yb), (R, yb)])
    r3 = (yt - C/2)/2
    gl["three"] = S(arc(cx, C/2 + r3, rx*.9, r3, 150, -90) + arc(cx, C/2 - r3, rx, r3, 90, -150))
    x4 = R - .55*W
    gl["four"] = U([S([(x4, yt), (L, .3*C), (R + .1*W, .3*C)]), S([(x4, yt), (x4, yb)])])
    gl["five"] = S([(R, yt), (L + .1*W, yt), (L + .05*W, .58*C)] + arc(cx, .33*C, rx, .33*C - h, 125, -150))
    six = U([S(arc(cx, .33*C, rx, .33*C - h, 0, 360)),
             g.taper(bez((L, .33*C), (L, .85*C), (cx, yt), (R - .1*W, yt - .2*W)), W, W*.3)])
    gl["six"] = six
    gl["seven"] = S([(L, yt), (R, yt), (cx - .3*W, yb)])
    # 8 = gato sentado (cabeza sobre cuerpo)
    rt8 = (yt - .55*C)/2; rb8 = (.55*C - yb)/2
    gl["eight"] = U([S(arc(cx, .55*C + rt8, rx*.78, rt8, 0, 360)), S(arc(cx, .55*C - rb8, rx, rb8, 0, 360)),
                     ear(cx - rx*.55, yt - .2*W, -.15, .8), ear(cx + rx*.55, yt - .2*W, .15, .8)])
    gl["nine"] = affinity.rotate(six, 180, origin=(dw/2, C/2))

    # ---------------- PUNTUACION ----------------
    hr = W*.52; pc = hr + 10
    hd = lambda x, y: head(x, y, hr, eyes=0)
    gl["period"] = hd(pc, hr)
    gl["comma"] = U([hd(pc, hr), g.taper(bez((pc + .1*W, hr*.2), (pc + .25*W, -.8*W), (pc - .2*W, -1.2*W), (pc - .55*W, -1.35*W)), .55*W, .2*W)])
    gl["exclam"] = U([g.taper([(pc, yt), (pc, .36*C)], W, W*.45), hd(pc, hr)])
    rq = 1.3*W
    gl["question"] = U([S(arc(rq + h, yt - rq*.9, rq, rq*.9, 165, -60) + [(rq + h - .1*W, .4*C)]), hd(rq + h - .1*W, hr)])
    gl["colon"] = U([hd(pc, hr), hd(pc, X - hr - .2*W)])
    gl["semicolon"] = U([gl["comma"], hd(pc, X - hr - .2*W)])
    gl["hyphen"] = g.taper([(h, X/2), (h + 1.8*W, X/2)], W*.8, W*.3)
    gl["quotesingle"] = g.taper([(h, yt), (h, .74*C)], W, W*.4)
    gl["quotedbl"] = U([g.taper([(h, yt), (h, .74*C)], W, W*.4), g.taper([(h + 1.4*W, yt), (h + 1.4*W, .74*C)], W, W*.4)])
    gl["parenleft"] = S(arc(h + 2.2*W, C*.38, 2.2*W, C*.62, 115, 245))
    gl["parenright"] = S(arc(h, C*.38, 2.2*W, C*.62, -65, 65))
    gl["slash"] = S([(h, DSC*.5), (h + 2.6*W, yt)])
    gl["plus"] = U([S([(h, .4*C), (h + 2.4*W, .4*C)]), S([(h + 1.2*W, .4*C - 1.2*W), (h + 1.2*W, .4*C + 1.2*W)])])
    gl["equal"] = U([S([(h, .3*C), (h + 2.4*W, .3*C)], .8*W), S([(h, .52*C), (h + 2.4*W, .52*C)], .8*W)])
    # * = huella
    px, py = 1.6*W, .42*C
    pad = affinity.scale(Point(px, py).buffer(1, quad_segs=16), W*.85, W*.7)
    toes = [Point(px + math.cos(math.radians(a))*W*1.3, py + math.sin(math.radians(a))*W*1.15).buffer(W*.36) for a in (155, 115, 65, 25)]
    gl["asterisk"] = U([pad] + toes)
    c0 = (C + DSC)/2 + 60
    gl["exclamdown"] = affinity.rotate(gl["exclam"], 180, origin=(pc, c0))
    gl["questiondown"] = affinity.rotate(gl["question"], 180, origin=(rq + h, c0))
    gl["space"] = None

    # ---------------- ACENTOS ----------------
    acute = g.taper([(0, 0), (.8*W, .8*W)], W*.4, W*.75)
    dier = U([Point(-.7*W, .3*W).buffer(.36*W), Point(.7*W, .3*W).buffer(.36*W)])
    tilde = g.taper(bez((-1.0*W, 0), (-.4*W, .9*W), (.3*W, -.5*W), (1.05*W, .45*W)), W*.55, W*.25)
    gl["dotlessi"] = S([(h + .3*W, yb), (h + .3*W, xt)])

    def comp(base, mark, ytop, cxm=None):
        geo = gl[base]
        if cxm is None:
            minx, _, maxx, _ = geo.bounds; cxm = (minx + maxx)/2
        return U([geo, affinity.translate(mark, cxm, ytop)])

    lo, up = X + 1.15*W, C + .5*W
    gl["aacute"] = comp("a", acute, lo, h + r0)
    gl["eacute"] = comp("e", acute, lo, h + r0*1.1)
    gl["oacute"] = comp("o", acute, lo + .3*W, h + r0 + .3*W)
    gl["uacute"] = comp("u", acute, lo)
    gl["iacute"] = comp("dotlessi", affinity.translate(acute, -.2*W, 0), X + .45*W)
    gl["udieresis"] = comp("u", dier, lo)
    gl["ntilde"] = comp("n", tilde, lo + .1*W)
    gl["Aacute"] = comp("A", acute, up, (500 + e)/2)
    gl["Eacute"] = comp("E", acute, up + .25*W, h + 1.6*W)
    gl["Iacute"] = comp("I", acute, up + .9*W)
    gl["Oacute"] = comp("O", acute, up + .2*W, (600 + e)/2 + .6*W)
    gl["Uacute"] = comp("U", acute, up - .3*W)
    gl["Udieresis"] = comp("U", dier, up - .2*W)
    gl["Ntilde"] = comp("N", tilde, up + .5*W, (560 + e)/2 - .5*W)
    return gl


CMAP = {**{c: c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"},
        "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six",
        "7": "seven", "8": "eight", "9": "nine", ".": "period", ",": "comma", "!": "exclam",
        "?": "question", ":": "colon", ";": "semicolon", "-": "hyphen", "'": "quotesingle",
        '"': "quotedbl", "(": "parenleft", ")": "parenright", "/": "slash", "+": "plus", "=": "equal",
        "*": "asterisk", "¡": "exclamdown", "¿": "questiondown", " ": "space", "á": "aacute", "é": "eacute",
        "í": "iacute", "ó": "oacute", "ú": "uacute", "ü": "udieresis", "ñ": "ntilde",
        "Á": "Aacute", "É": "Eacute", "Í": "Iacute", "Ó": "Oacute", "Ú": "Uacute", "Ü": "Udieresis",
        "Ñ": "Ntilde", "ı": "dotlessi"}


def to_svg_path(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    d = []
    for p in polys:
        if p.area < 4:
            continue
        p = orient(p, sign=-1.0)
        for rg in [p.exterior] + list(p.interiors):
            pts = list(rg.coords)[:-1]
            d.append("M" + " L".join(f"{x:.1f} {-y:.1f}" for x, y in pts) + " Z")
    return " ".join(d)


def export(W, italic, outdir):
    os.makedirs(outdir, exist_ok=True)
    gl = build(W); meta = {}
    sb = 40 + (W - 120)*.25
    for name, geo in gl.items():
        if geo is None:
            meta[name] = 300 + (W - 120)
            open(f"{outdir}/{name}.svg", "w").write(
                f'<svg xmlns="http://www.w3.org/2000/svg" data-advance="{meta[name]}" viewBox="0 -1000 {meta[name]} 1300"></svg>')
            continue
        if italic:
            geo = affinity.skew(geo, xs=12, origin=(0, 0))
        geo = geo.buffer(0).simplify(.6).buffer(0)
        minx, _, maxx, _ = geo.bounds
        geo = affinity.translate(geo, sb - minx, 0)
        meta[name] = round(maxx - minx + 2*sb)
        open(f"{outdir}/{name}.svg", "w").write(
            f'<svg xmlns="http://www.w3.org/2000/svg" data-advance="{meta[name]}" viewBox="0 -1000 {meta[name]} 1300">'
            f'<path fill="#2a1418" d="{to_svg_path(geo)}"/></svg>')
    json.dump(meta, open(f"{outdir}/_advances.json", "w"))


if __name__ == "__main__":
    import shutil
    shutil.rmtree("svg", ignore_errors=True)
    for style, W, it in [("Regular", 120, False), ("Bold", 150, False), ("Italic", 120, True), ("BoldItalic", 150, True)]:
        export(W, it, f"svg/{style}")
        print(style, "ok")
