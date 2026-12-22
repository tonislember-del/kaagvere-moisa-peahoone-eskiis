import warnings; warnings.filterwarnings('ignore')
import pickle, geo
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box
e = pickle.load(open(geo.SP + 'dp2_east.pkl', 'rb'))
S = 4.0; X0, Y1 = -60, 145
P = lambda x, y: ((x - X0) * S, (Y1 - y) * S)
W, H = int((210 - X0) * S), int((Y1 + 160) * S)
bg = Image.open(geo.ETR).convert('RGB')
# taust: ET joonis kohalikus raamis (px = 1486 + x/0.0635)
im = Image.new('RGB', (W, H), 'white')
cx0, cy0 = 1486 + X0 / 0.0635, 2394 - Y1 / 0.0635
crop = bg.crop((int(cx0), int(cy0), int(cx0 + W / S / 0.0635), int(cy0 + H / S / 0.0635))).resize((W, H))
im = Image.blend(im, crop, 0.45)
d = ImageDraw.Draw(im)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
def poly(g, col, w=3):
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.geom_type == 'Polygon': d.line([P(*c) for c in p.exterior.coords], fill=col, width=w)
        elif p.geom_type == 'LineString': d.line([P(*c) for c in p.coords], fill=col, width=w)
for gx in range(-60, 211, 10):
    d.line([P(gx, Y1), P(gx, -160)], fill=(220, 220, 220) if gx % 50 else (150, 150, 150), width=1)
    if gx % 50 == 0: d.text(P(gx + 0.5, Y1 - 1), str(gx), fill='black', font=F)
for gy in range(-160, 146, 10):
    d.line([P(X0, gy), P(210, gy)], fill=(220, 220, 220) if gy % 50 else (150, 150, 150), width=1)
    if gy % 50 == 0: d.text(P(X0 + 0.5, gy + 4), str(gy), fill='black', font=F)
poly(geo.PL, (0, 0, 0), 5); poly(e['W'], (0, 150, 0), 4); poly(e['E'], (0, 150, 0), 4)
poly(geo.TORUD, (140, 0, 220), 3); poly(geo.SAN, (0, 170, 180), 3); poly(geo.VM, (230, 0, 160), 4)
poly(e['h1'], (200, 80, 0), 5); poly(e['h2'], (200, 80, 0), 5)
d.line([P(-60, -27), P(210, -27)], fill=(255, 0, 0), width=2)
d.rectangle([P(0, 18), P(65, 0)], outline=(0, 0, 255), width=4)
im.save(geo.SP + 'dp2_look.png'); print(im.size)
