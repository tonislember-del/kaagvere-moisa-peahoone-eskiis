# ET eskiisjoonise puud (III klass roheline, II klass sinine, I klass punane) värvi järgi -> kohalik raam
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pickle, geo
from PIL import Image
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None
im = np.asarray(Image.open(geo.ETR).convert('RGB')).astype(int)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
cls = {
    'III': (g > 200) & (r > 60) & (r < 170) & (b < 140) & (g - r > 60),
    'II': (b > 170) & (r > 80) & (r < 160) & (g > 80) & (g < 160) & (b - g > 40),
}
out = []
for k, m in cls.items():
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        area = (lab[sl] == i).sum()
        rad = (area / np.pi) ** 0.5 * 0.0635
        if rad < 1.2 or rad > 9:
            continue
        cy, cx = ndi.center_of_mass(lab == i) if area < 0 else ((sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2)
        x, y = (cx - 1486) * 0.0635, (2394 - cy) * 0.0635
        out.append((k, round(x, 2), round(y, 2), round(rad, 2)))
pl = geo.PL.buffer(25)
from shapely.geometry import Point
out = [t for t in out if pl.contains(Point(t[1], t[2]))]
pickle.dump(out, open(geo.SP + 'dp2_trees.pkl', 'wb'))
print(len(out), {k: sum(1 for t in out if t[0] == k) for k in cls}, out[:5])
