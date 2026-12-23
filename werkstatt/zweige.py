# Setzt aus einzelnen Blatt- und Zweigfotos (Poly Haven, CC0) dichte Zweigbilder mit durchsichtigem Rand zusammen.
# Aufruf: python3 -I zweige.py <Ordner mit den Blattfotos> <Zielordner>. Danach fotos.py.
import sys, numpy as np, random
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage
Q, Z = sys.argv[1], sys.argv[2]
def frei(d, a, gr):
    c = Image.open(f'{Q}/{d}').convert('RGB').resize((gr, gr), Image.LANCZOS); m = Image.open(f'{Q}/{a}').convert('L').resize((gr, gr), Image.LANCZOS); c.putalpha(m); return c
def teile(b, klein, x0=0, y1=9999):
    m = np.asarray(b)[..., 3] > 90; l, n = ndimage.label(ndimage.binary_dilation(m, iterations=2)); aus = []
    for i, s in enumerate(ndimage.find_objects(l)):
        if (l[s] == i + 1).sum() < klein or s[1].start < x0 or s[0].stop > y1: continue
        t = np.asarray(b)[s].copy(); t[..., 3] = np.where(l[s] == i + 1, t[..., 3], 0); aus.append(Image.fromarray(t))
    return aus
def ton(t, f, fa=(1, 1, 1)):
    a = np.asarray(t).astype(float); a[..., :3] = np.clip(a[..., :3] * f * np.array(fa), 0, 255); return Image.fromarray(a.astype('uint8'))
def auf(b, t, x, y, w, g, f, fa=(1, 1, 1)):   # Stielende des Blattes (unten Mitte) liegt auf x, y
    t = t.resize((max(2, int(t.width * g)), max(2, int(t.height * g))), Image.LANCZOS); k = Image.new('RGBA', (t.height * 2 + t.width, ) * 2); k.paste(t, (k.width // 2 - t.width // 2, k.height // 2 - t.height)); k = k.rotate(w, Image.BICUBIC)
    b.paste(Image.alpha_composite(b.crop((x - k.width // 2, y - k.height // 2, x - k.width // 2 + k.width, y - k.height // 2 + k.height)), ton(k, f, fa)), (x - k.width // 2, y - k.height // 2))
def fertig(b, name, rand):
    b = b.crop((rand, rand, b.width - rand, b.height - rand)); a = np.asarray(b).astype(float); m = a[..., 3:] / 255
    w = np.dstack([ndimage.gaussian_filter(a[..., k] * m[..., 0], 14) for k in range(3)]) / (ndimage.gaussian_filter(m[..., 0], 14)[..., None] + 1e-4)   # Farbe unter die durchsichtigen Stellen ziehen
    mi = (a[..., :3] * m).sum((0, 1)) / m.sum(); voll = np.clip(ndimage.gaussian_filter(m[..., 0], 14)[..., None] * 8, 0, 1); a[..., :3] = a[..., :3] * m + (w * voll + mi * (1 - voll)) * (1 - m)
    Image.fromarray(np.clip(a, 0, 255).astype('uint8')).resize((512, 512), Image.LANCZOS).save(f'{Z}/{name}.png'); print(name, m.mean().round(2), mi.round())
R = random.Random(4)
bl = teile(frei('island_tree_01_leaves_diff_2k.jpg', 'island_tree_01_leaves_alpha_1k.png', 1024), 4000)
bl = [t.crop(t.getbbox()) for t in bl]; print('Blaetter', len(bl), [t.size for t in bl])
def laub(name, n, g, fa, schmal=1):
    b = Image.new('RGBA', (1400, 1400)); L = []
    for i in range(n):   # viele kleine Büschel, hinten dunkel, vorne hell
        r = 400 * R.random() ** .6; a = R.random() * 6.283; L.append((i / n, 700 + np.cos(a) * r, 700 + np.sin(a) * r * .95, a))
    for u, x, y, a in L:
        for k in range(3):
            t = R.choice(bl); t = t.resize((int(t.width * schmal), t.height)); w = -np.degrees(a) - 90 + R.uniform(-75, 75)
            auf(b, t, int(x), int(y), w, g * R.uniform(.8, 1.2), (.42 + .72 * u) * R.uniform(.88, 1.12), (fa[0] * R.uniform(.9, 1.12), fa[1], fa[2]))
    fertig(b, name, 150)
laub('laub', 330, .235, (.84, 1.0, .82)); laub('birke', 380, .175, (1.08, 1.12, .8), 1.15)
fi = [t.crop(t.getbbox()) for t in teile(frei('fir_tree_01_twig_diff_2k.jpg', 'fir_tree_01_twig_alpha_2k.png', 2048), 9000, 320, 1720)]; fi.sort(key=lambda t: -t.height); print('Zweige', [t.size for t in fi])
b = Image.new('RGBA', (1500, 1500))   # Tannenast: Stiel unten Mitte, Spitze oben
for lage in range(2):
    for i in range(9):
        y = 1150 - i * 88; br = 1 - i / 10.5
        for s in (-1, 1): auf(b, R.choice(fi[:3]), 750 + s * 8, y, s * -(47 + R.uniform(-7, 7) - lage * 12), (.30 + .50 * br) * R.uniform(.9, 1.1), (.55 + .45 * lage) * R.uniform(.9, 1.1), (.86, 1.0, .98))
for u in range(9): auf(b, fi[1], 750, 1290 - u * 100, R.uniform(-6, 6), .5 - u * .012, 1.12, (.9, 1.04, .95))
fertig(b, 'tanne', 180)
fa = [t.crop(t.getbbox()) for t in teile(frei('fern_02__fern_02_diff_1k.jpg', 'fern_02_alpha_1k.png', 1024), 9000)]; print('Farn', [t.size for t in fa]); fa = [t for t in fa if t.height > 300]
b = Image.new('RGBA', (1500, 1500))
for i in range(15): u = i / 14; auf(b, fa[i % len(fa)], 750, 1290, (R.uniform(-62, 62)), .9 * R.uniform(.75, 1.1), .6 + .55 * u, (1.05, 1.05, .9))
fertig(b, 'farn', 200)
