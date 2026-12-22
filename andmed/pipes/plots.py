import json, pickle, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union
sys.path.insert(0,'/tmp/claude-0/s/112818362011/scratchpad/pipes'); from ovl import w2d, d2w
Image.MAX_IMAGE_PIXELS=None
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
a=np.asarray(Image.open(S+'etfit/p26-26.png').convert('RGB')).astype(int); Hh,Ww=a.shape[:2]
r,g,b=a[...,0],a[...,1],a[...,2]
red=(r>190)&(g<80)&(b<80)
barrier=Image.fromarray((red*255).astype('uint8'))
d=ImageDraw.Draw(barrier)
PL=shape(json.load(open(S+'up/ky.json'))['features'][0]['geometry'])
d.line([w2d(x,y) for x,y in PL.exterior.coords],fill=255,width=5)
B=ndi.binary_dilation(np.asarray(barrier)>0,iterations=1)
lab,n=ndi.label(~B)
# label positions of the ET plot texts (100 dpi px): read from crop picture: KRUNT 4115 ~ (1100+975,1300+205), 4410 ~ (1100+840,1300+590), 4017 near künnapuu, 18052 main
pts={'4115':(2075,1505),'4410':(1940,1890)}
res={}
for k,(u,v) in pts.items():
    L=lab[v,u]; m=lab==L
    area=m.sum()*0.127**2
    ys,xs=np.nonzero(m)
    # polygon via union of 4px cells -> world
    st=4; cells=set(zip((xs//st).tolist(),(ys//st).tolist()))
    pg=unary_union([Polygon([(x*st,y*st),((x+1)*st,y*st),((x+1)*st,(y+1)*st),(x*st,(y+1)*st)]) for x,y in cells]).buffer(1.5).buffer(-1.5)
    W=Polygon([d2w(x,y) for x,y in pg.exterior.coords]) if pg.geom_type=='Polygon' else None
    print(k,'pikslitest m2',round(area),'polügoon m2',round(W.area) if W else None,'bbox px',xs.min(),ys.min(),xs.max(),ys.max())
    res[k]=W
pickle.dump(res,open(S+'pipes/etplots.pkl','wb'))
