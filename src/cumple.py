"""Feliz cumpleaños: Pinkie Pie le lleva el pastel en carrito a Tiffany, la novia de Chucky."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
import m6

S = 512
here = os.path.dirname(os.path.abspath(__file__))
FREDOKA = os.path.join(here, "fonts", "Fredoka.ttf")
CONFETTI = [(255, 80, 160), (255, 210, 40), (80, 200, 255), (140, 230, 90), (190, 120, 255), (255, 255, 255)]
CANDY = [(255, 90, 170), (255, 150, 60), (255, 225, 60), (90, 215, 255), (200, 120, 255), (255, 90, 170)]
PLUM = (70, 10, 55)

# Pinkie + cart (official Hasbro vector, 1400 px wide). Flame boxes in that image.
FLAMES = [(246, 196, 292, 270), (306, 152, 346, 238), (368, 140, 410, 237), (434, 172, 478, 255)]
PK_W, TF_H = 322, 318  # on-screen sizes
PK_X, PK_Y = S - PK_W - 2, None  # filled in below
TF_X = 2


def fredoka(size, weight=700):
    f = ImageFont.truetype(FREDOKA, size)
    f.set_variation_by_axes([weight, 100])
    return f


# ======================================================================= assets
def cart_parts():
    """Pinkie+cart without the candle halo (its soft alpha doubles the weight) and one sprite per flame."""
    im = Image.open(os.path.join(here, "cumple", "pinkie_carrito.png")).convert("RGBA")
    a = np.asarray(im).astype(float)
    r, g, b, al = (a[..., k] for k in range(4))
    H, W = al.shape
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    sat, lum = (mx - mn) / np.maximum(mx, 1), 0.3 * r + 0.59 * g + 0.11 * b
    yy, xx = np.mgrid[0:H, 0:W]
    circ, top = np.hypot(xx - 360, yy - 190) < 330, yy < 352  # halo around the candles / above the top tier
    keep = (al >= 250) & ((sat > 0.3) | (lum < 160))
    lab, n = ndimage.label(keep & top & circ)
    sizes = ndimage.sum(keep & top & circ, lab, range(1, n + 1))
    small = np.isin(lab, 1 + np.nonzero(sizes < 40)[0])
    a[circ & ((al < 235) | (top & (~keep | small)))] = 0
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    r, b, al = a[..., 0], a[..., 2], a[..., 3]
    sprites = []
    for x0, y0, x1, y1 in FLAMES:
        sub = (al[y0:y1, x0:x1] >= 250) & (r[y0:y1, x0:x1] > 200) & (b[y0:y1, x0:x1] < 170) \
            & (r[y0:y1, x0:x1] - b[y0:y1, x0:x1] > 90)
        lab, n = ndimage.label(sub)
        if n > 1:
            sub = lab == 1 + int(np.argmax(ndimage.sum(sub, lab, range(1, n + 1))))
        sub = ndimage.binary_fill_holes(sub)
        m = np.zeros(al.shape, bool); m[y0:y1, x0:x1] = sub
        a[ndimage.binary_dilation(m, iterations=2)] = 0
        ys, xs = np.nonzero(m)
        bx0, by0, bx1, by1 = xs.min() - 3, ys.min() - 3, xs.max() + 4, ys.max() + 4
        spr = im.crop((bx0, by0, bx1, by1))
        spr.putalpha(Image.fromarray((m[by0:by1, bx0:bx1] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
        sprites.append((spr, bx0, by0))
    return Image.fromarray(a.astype(np.uint8), "RGBA"), sprites


BASE, SPRITES = cart_parts()
SC = PK_W / BASE.width
PK_H = int(BASE.height * SC)
BASE_S = BASE.resize((PK_W, PK_H), Image.LANCZOS)
PK_Y = S - PK_H - 2


def tiffany():
    """rembg leaves her body at alpha 224-254: harden it so WhatsApp's alpha budget goes to the edges only."""
    im = Image.open(os.path.join(here, "cumple", "tiffany_cut.png")).convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: max(0, min(255, (v - 70) * 255 // 130))))
    return im.resize((round(im.width * TF_H / im.height), TF_H), Image.LANCZOS)


TIFF = tiffany()
TF_Y = S - TF_H - 4
CAKE_TOP = (int(BASE.width * 0.25 * SC), int(BASE.height * 0.33 * SC))  # behind the top tier, in cart coords


def cart(t):
    """Pinkie+cart at screen size with flickering flames; t in [0,1)."""
    fr = BASE_S.copy()
    for k, (spr, bx, by) in enumerate(SPRITES):
        ph = 2 * math.pi * (t * 3 + k * 0.37)
        sy = 1 + 0.16 * math.sin(ph) + 0.06 * math.sin(2.3 * ph + k)
        sx = 1 / math.sqrt(sy)
        sk = 0.10 * math.sin(ph * 0.5 + k * 1.7)
        w, h = spr.size
        # anchor at bottom center: output (u,v) -> input (x,y)
        ax, ay = w / 2, h
        cf = (1 / sx, -sk / sy, ax - ax / sx + sk * ay / sy, 0, 1 / sy, ay - ay / sy)
        big = spr.transform((w, h), Image.AFFINE, cf, resample=Image.BICUBIC)
        nw, nh = max(1, round(w * SC)), max(1, round(h * SC))
        fr.alpha_composite(big.resize((nw, nh), Image.LANCZOS), (round(bx * SC), round(by * SC)))
    d = ImageDraw.Draw(fr)  # cartoon twinkles instead of the halo
    for k, (x, y, r) in enumerate(((225, 175, 20), (505, 140, 22), (440, 85, 15), (300, 95, 14))):
        v = max(0.0, math.sin(2 * math.pi * (t * 2 + k * 0.29)))
        if v > 0.15:
            m6.sparkle(d, x * SC, y * SC, r * SC * v + 2, 255, PLUM)
            m6.sparkle(d, x * SC, y * SC, r * SC * v, 255, (255, 235, 90))
    return fr


def party_hat(h=62, tilt=-14):
    """striped cone hat with a pompom; 4x supersampled."""
    k = 4
    W, H = int(h * 0.78) * k, h * k
    im = Image.new("RGBA", (W, H + 14 * k)); d = ImageDraw.Draw(im)
    cone = [(W / 2, 10 * k), (W - 4 * k, H), (4 * k, H)]
    d.polygon(cone, fill=(255, 80, 170, 255))
    stripes = Image.new("RGBA", im.size); ds = ImageDraw.Draw(stripes)
    for i in range(-6, 10):
        y = 10 * k + i * 13 * k
        ds.polygon([(0, y), (W, y - 22 * k), (W, y - 15 * k), (0, y + 7 * k)], fill=(255, 225, 60, 255))
    mk = Image.new("L", im.size); ImageDraw.Draw(mk).polygon(cone, fill=255)
    im.paste(stripes, (0, 0), Image.fromarray(np.minimum(np.asarray(mk), np.asarray(stripes.getchannel("A")))))
    d.line(cone + [cone[0]], fill=PLUM + (255,), width=3 * k, joint="curve")
    d.rounded_rectangle([2 * k, H - 5 * k, W - 2 * k, H + 4 * k], 4 * k, fill=(90, 215, 255, 255), outline=PLUM + (255,), width=3 * k)
    for x, y, r in ((W / 2, 10 * k, 9 * k),):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255), outline=PLUM + (255,), width=3 * k)
    im = im.resize((im.width // k, im.height // k), Image.LANCZOS)
    return im.rotate(tilt, expand=True, resample=Image.BICUBIC)


HAT = party_hat(h=64, tilt=-12)


def title(shift):
    """two-line candy gradient title, plum outline and drop shadow."""
    lines = [("¡FELIZ", 104), ("CUMPLEAÑOS!", 96)]
    sw = 8
    fonts = []
    for txt, size in lines:
        f = fredoka(size)
        while f.getlength(txt) + 2 * sw > 496:
            f = fredoka(f.size - 2)
        fonts.append(f)
    W, H = 512, 200
    ys = [56, 142]
    mask = Image.new("L", (W, H)); st = Image.new("L", (W, H))
    dm, ds = ImageDraw.Draw(mask), ImageDraw.Draw(st)
    for (txt, _), f, y in zip(lines, fonts, ys):
        dm.text((W / 2, y), txt, font=f, fill=255, anchor="mm")
        ds.text((W / 2, y), txt, font=f, fill=255, anchor="mm", stroke_width=sw, stroke_fill=255)
    x = np.linspace(0, 1, W)[None, :] * 0.9 + np.linspace(0, 0.35, H)[:, None] + shift
    x = (x % 1.0) * (len(CANDY) - 1)
    lo = np.floor(x).astype(int); fr_ = (x - lo)[..., None]
    cols = np.array(CANDY, float)
    grad = Image.fromarray((cols[lo] * (1 - fr_) + cols[np.minimum(lo + 1, len(CANDY) - 1)] * fr_).astype(np.uint8), "RGB")
    out = Image.new("RGBA", (W, H))
    sh = Image.new("RGBA", (W, H), PLUM + (0,)); sh.putalpha(st)  # hard drop shadow: soft alpha is heavy
    out.alpha_composite(sh, (3, 5))
    o = Image.new("RGBA", (W, H), PLUM + (0,)); o.putalpha(st); out.alpha_composite(o)
    # thin white inner rim so the gradient pops off the plum
    rim = Image.new("RGBA", (W, H), (255, 255, 255, 0)); rim.putalpha(mask.filter(ImageFilter.MaxFilter(5))); out.alpha_composite(rim)
    fill = grad.convert("RGBA"); fill.putalpha(mask); out.alpha_composite(fill)
    return out


def put_title(fr, img, scale, cy=84):
    if scale != 1.0:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    fr.alpha_composite(img, (int((S - img.width) / 2), int(cy - img.height / 2)))


# ======================================================================= confetti
def make_confetti(seed=7, n=75):
    rnd = random.Random(seed)
    parts = []
    for _ in range(n):
        ang = math.radians(rnd.uniform(-172, -8))
        v = rnd.uniform(18, 46)
        parts.append(dict(vx=v * math.cos(ang), vy=v * math.sin(ang) - 6, col=rnd.choice(CONFETTI),
                          spin=rnd.uniform(0, 6.28), w=rnd.uniform(0.7, 1.3), dot=rnd.random() < 0.2,
                          tilt=rnd.uniform(0, 6.28)))
    return parts


CONF = make_confetti()


def draw_confetti(fr, origin, tt):
    """tt in 'frames since the pop' (float). Gravity + drag, flutter sideways. 2x supersampled."""
    if tt is None or tt <= 0:
        return
    k = 2
    lay = Image.new("RGBA", (S * k, S * k)); d = ImageDraw.Draw(lay)
    ox, oy = origin
    drag = (1 - 0.82 ** tt) / 0.18
    for p in CONF:
        x = ox + p["vx"] * drag + 7 * math.sin(tt * 0.8 + p["spin"])
        y = oy + p["vy"] * drag + 0.45 * tt * tt + 1.5 * tt
        if y > S + 10 or x < -10 or x > S + 10:
            continue
        if p["dot"]:
            r = 3.2 * p["w"] * k
            d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], fill=p["col"] + (255,))
        else:
            a = p["tilt"] + tt * 0.7
            sq = abs(math.cos(p["spin"] + tt * 0.9)) * 0.8 + 0.2  # flips as it tumbles
            hw, hh = 7 * p["w"] * k, 3.6 * sq * k
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x * k + ca * u - sa * v, y * k + sa * u + ca * v) for u, v in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
            d.polygon(pts, fill=p["col"] + (255,))
    fr.alpha_composite(lay.resize((S, S), Image.LANCZOS))


# ======================================================================= anim
def scene(px_off=0, bob=0, rot=0.0, t=0.0, conf_tt=None, hat_dy=None, text_scale=None, shift=0.0, sparks=0.0, tf_dy=0):
    fr = Image.new("RGBA", (S, S))
    ox = PK_X + px_off
    draw_confetti(fr, (ox + CAKE_TOP[0], PK_Y + CAKE_TOP[1]), conf_tt)  # behind everyone: nothing lands on a face
    fr.alpha_composite(TIFF, (TF_X, TF_Y + tf_dy))
    if hat_dy is not None:
        hx = TF_X + int(TIFF.width * 0.47) - HAT.width // 2 + 6
        fr.alpha_composite(HAT, (hx, TF_Y + tf_dy - HAT.height + 34 + int(hat_dy)))
    c = cart(t)
    if rot:
        pad = Image.new("RGBA", (c.width + 40, c.height + 40)); pad.alpha_composite(c, (20, 20))
        c = pad.rotate(rot, center=(20 + c.width * 0.5, 20 + c.height), resample=Image.BICUBIC)
        fr.alpha_composite(c, (ox - 20, PK_Y - 20 + int(bob)))
    elif ox < S:
        fr.alpha_composite(c, (ox, PK_Y + int(bob)))
    if sparks:
        d = ImageDraw.Draw(fr)
        for x, y, r in ((24, 196, 18), (488, 196, 16), (470, 24, 14), (40, 18, 12)):
            m6.sparkle(d, x, y, r * sparks + 4, 255, PLUM)
            m6.sparkle(d, x, y, r * sparks, 255, (255, 230, 80))
    if text_scale:
        put_title(fr, title(shift), text_scale)
    return fr


def cumple_anim():
    frames, delays = [], []

    def add(ms, **kw):
        frames.append(scene(**kw)); delays.append(ms)

    add(220, px_off=S, t=0.0)  # Tiffany alone, waiting
    n_in = 5
    for k in range(n_in):  # Pinkie rolls in from the right, hopping
        u = (k + 1) / n_in
        e = 1 - (1 - u) ** 1.6
        off = int((1 - e) * (PK_W + 20))
        add(80, px_off=off, bob=-7 * abs(math.sin(k * math.pi / 2 + 0.6)), rot=2.0 * math.sin(k * 1.6), t=k / 7)
    add(80, px_off=-8, bob=0, rot=-2.5, t=0.8)  # brakes, cake leans
    #        text, conf, hat drop, sparks, tiffany hop
    pops = [(1.32, 1.0, -40, 1.0, -10), (0.92, 2.0, -10, 0.8, -14), (1.05, 3.2, 3, 0.6, -5), (1.0, 4.6, 0, 0.4, 0)]
    for k, (sc, tt, hd, sp, hop) in enumerate(pops):
        add(70 if k < 3 else 100, px_off=-2 if k == 0 else 0, rot=1.2 if k == 0 else 0, t=0.9 + k / 7, conf_tt=tt,
            hat_dy=hd, text_scale=sc, shift=0.05 * k, sparks=sp, tf_dy=hop)
    n_hold = 8
    for k in range(n_hold):
        tt = 6.5 + k * 2.0
        add(160, bob=-2 * (k % 2), t=(k / n_hold) % 1, conf_tt=tt, hat_dy=-2 * ((k + 1) % 2),
            text_scale=1.0 + 0.025 * (k % 2), shift=0.2 + 0.1 * k, sparks=0.25 * ((k + 1) % 2))
    delays[-1] = 450
    return frames, delays


def alpha_levels(im, n=5):
    """img2webp stores alpha losslessly: 5 levels halve the weight and still antialias at 512 px."""
    a = np.asarray(im.getchannel("A")).astype(float)
    im.putalpha(Image.fromarray((np.round(a / 255 * (n - 1)) * 255 / (n - 1)).astype(np.uint8)))
    return im


def save_anim(name, frames, delays):
    d = os.path.join(here, "cumpleframes", name); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    for i, f in enumerate(frames):
        alpha_levels(f).save(os.path.join(d, f"f{i:02d}.png"))
    open(os.path.join(d, "delays.txt"), "w").write(" ".join(map(str, delays)))


ANIMS = ("cumple_anim",)

if __name__ == "__main__":
    want = set(sys.argv[1:])
    for n in ANIMS:
        if not want or n in want:
            save_anim(n, *globals()[n]()); print(n)
