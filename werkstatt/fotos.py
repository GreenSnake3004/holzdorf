# Macht aus Fotos von Poly Haven (polyhaven.com, CC0) die Datei fotos.js mit den Oberflächen des Spiels.
# Aufruf: python3 -I fotos.py <Ordner mit den Fotos> <Zieldatei> <Ordner mit den Bildern aus zweige.py>. Erwartet <name>_d.jpg (Farbe) und <name>_n.jpg (Relief, nor_gl).
import sys, os, io, json, base64
import numpy as np
from PIL import Image, ImageFilter
Q, ZIEL = sys.argv[1], sys.argv[2]
# Name im Spiel: Foto, mittlere Farbe (passt zu den gemalten Farben), Kraft der Farbunterschiede, Kontrast, Relief?
L = {
  'wiese':  ('forrest_ground_01', (102, 114, 62), .55, 1.0, False),
  'erde':   ('brown_mud_dry', (142, 116, 84), .8, 1.05, False),
  'wald':   ('leaves_forest_ground', (92, 80, 54), .42, .62, False),
  'sand':   ('coast_sand_01', (196, 176, 138), .6, 1.1, False),
  'fels':   ('rock_boulder_dry', (156, 150, 140), .5, 1.0, False),
  'mauer':  ('castle_wall_slates', (140, 131, 115), .7, .95, True),
  'brett':  ('brown_planks_03', (147, 111, 73), .5, 1.0, True),
  'dach':   ('roof_slates_02', (146, 145, 145), 0, 1.35, True),
  'ziegel': ('roof_09', (165, 161, 158), .12, 1.1, True),
  'stroh':  ('thatch_roof_angled', (136, 117, 82), .3, 1.15, True),
  'rinde':  ('bark_brown_02', (112, 90, 68), .3, 1.0, True),
  'putz':   ('white_plaster_rough_01', (220, 204, 172), .3, .7, True),
}
def kodiere(bild, guete):
    b = io.BytesIO(); bild.save(b, 'WEBP', quality=guete, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
aus = {}
for n, (foto, ziel, bunt, kontrast, relief) in L.items():
    a = np.asarray(Image.open(os.path.join(Q, foto + '_d.jpg')).convert('RGB').resize((512, 512), Image.LANCZOS), float)
    # Große helle und dunkle Flecken glätten, damit sich das Muster nicht sichtbar wiederholt
    k = np.fft.fft2(a, axes=(0, 1)); f = np.fft.fftfreq(512) * 512; r = np.hypot(*np.meshgrid(f, f)); d = np.clip(r / 4, .25, 1); d[0, 0] = 1
    a = np.real(np.fft.ifft2(k * d[..., None], axes=(0, 1)))
    grau = (a @ [.3, .59, .11])[..., None]; ton = a - grau; ton -= ton.mean((0, 1))
    b = np.array(ziel) * (1 + (grau - grau.mean()) / grau.mean() * kontrast) + ton * bunt
    aus[n] = kodiere(Image.fromarray(np.clip(b, 0, 255).astype('uint8')), 76)
    if relief: aus[n + '_r'] = kodiere(Image.open(os.path.join(Q, foto + '_n.jpg')).convert('RGB').resize((512, 512), Image.LANCZOS), 74)
    print(n, len(aus[n]) // 1024, len(aus.get(n + '_r', '')) // 1024)
for n in ('laub', 'birke', 'tanne', 'farn'):   # dichte Zweige mit durchsichtigem Rand, siehe zweige.py
    b = io.BytesIO(); Image.open(os.path.join(sys.argv[3], n + '.png')).save(b, 'WEBP', quality=80, method=6, exact=True, alpha_quality=80); aus['blatt_' + n] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
open(ZIEL, 'w').write('// Oberflächen aus Fotos von Poly Haven (CC0). Erzeugt mit werkstatt/fotos.py, nicht von Hand ändern.\nwindow.FOTOS = ' + json.dumps(aus) + ';\n')
print('gesamt', os.path.getsize(ZIEL) // 1024, 'KB')
