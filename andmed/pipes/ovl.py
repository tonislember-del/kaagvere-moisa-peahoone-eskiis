import json, math, pickle, numpy as np
from PIL import Image, ImageDraw
from shapely import wkt
from shapely.geometry import shape
from shapely.ops import unary_union
Image.MAX_IMAGE_PIXELS=None
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
R=json.load(open(S+'etfit/rot.json'))
th=math.radians(R['th']); c_,s_=math.cos(th),math.sin(th)
M,W,H,PAD,dx,dy,cx,cy=R['M'],R['W'],R['H'],R['PAD'],R['dx'],R['dy'],R['cx'],R['cy']
def w2d(x,y):  # world -> 100 dpi drawing px
    px,py=(x-cx)/M,(cy-y)/M
    u=px*c_-py*s_+(W+2*PAD)/2+dx-PAD; v=px*s_+py*c_+(H+2*PAD)/2+dy-PAD
    return (2*u,2*v)
def d2w(u,v):
    u2,v2=u/2-((W+2*PAD)/2+dx-PAD), v/2-((H+2*PAD)/2+dy-PAD)
    px=u2*c_+v2*s_; py=-u2*s_+v2*c_
    return (cx+px*M, cy-py*M)
json.dump({'note':'see ovl.py'},open(S+'pipes/ok.json','w'))
if __name__=='__main__':
    im=Image.open(S+'etfit/p26-26.png').convert('RGB'); d=ImageDraw.Draw(im)
    nb=json.load(open(S+'up/nb.json'))['features']
    for f in nb:
        g=shape(f['geometry']); me=f['properties']['tunnus']=='29101:001:0984'
        for poly in (g.geoms if hasattr(g,'geoms') else [g]):
            d.line([w2d(x,y) for x,y in poly.exterior.coords],fill=(0,0,0) if me else (0,120,255),width=4 if me else 2)
    kma=pickle.load(open(S+'up/kit/all.pkl','rb')); ext=pickle.load(open(S+'up/kit/extra.pkl','rb'))
    vv=[(wkt.loads(g),p) for _,g,p in kma.get('kmakitsendused:kma_avalik_veevarustus',[])]
    for g,p in vv:
        if 'torustik' not in (p.get('nahtus_id_vaartus') or ''): continue
        for poly in (g.geoms if hasattr(g,'geoms') else [g]):
            if poly.geom_type=='Polygon': d.line([w2d(x,y) for x,y in poly.exterior.coords],fill=(120,0,200),width=3)
    for _,g,p in ext.get('eelis:kr_puurk_sankaitseala',[]):
        g=wkt.loads(g); d.line([w2d(x,y) for x,y in g.exterior.coords],fill=(0,160,170),width=4)
    pu=[wkt.loads(g) for _,g,p in ext.get('eelis:kr_yksikobjektid',[])][0]
    u,v=w2d(pu.x,pu.y); d.ellipse([u-12,v-12,u+12,v+12],outline=(0,0,0),width=4)
    im.save(S+'pipes/ovl_full.png'); im.crop((1100,1300,2520,2100)).save(S+'pipes/ovl_east.png')
    # round-trip check
    x,y=669200,6471220; print('roundtrip', [round(v,3) for v in d2w(*w2d(x,y))])
