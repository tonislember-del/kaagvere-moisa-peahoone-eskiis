import warnings; warnings.filterwarnings('ignore')
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
import geo
S = 0.0635; P = lambda x, y: (1486 + x / S, 2394 - y / S)
im = Image.open(geo.ETR).convert('RGB'); d = ImageDraw.Draw(im)
def poly(g, col, w=4):
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.geom_type == 'Polygon':
            d.line([P(*c) for c in p.exterior.coords], fill=col, width=w)
poly(geo.PL, (0, 0, 0), 3)
poly(geo.VM, (0, 230, 255), 9)
for k, g in geo.ETP.items(): poly(g, (0, 230, 255), 7)
poly(geo.TORUD, (120, 0, 200), 3)
poly(geo.PARK, (0, 120, 255), 3)
d.rectangle([P(0, 18), P(65, 0)], outline=(0, 0, 0), width=4)
for (x, y, s) in geo.TREES_RAW:
    lx, ly = geo.w2l(x, y); u, v = P(lx, ly); d.ellipse([u - 10, v - 10, u + 10, v + 10], outline=(0, 0, 0), width=6)
im.crop((2300, 2700, 4400, 4100)).resize((1500, 1000)).save(geo.SP + 'dp2_frame.png')
print('ok')
