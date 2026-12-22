import json, pickle, numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from shapely import wkt
from shapely.geometry import shape, Polygon, MultiPolygon, Point
from shapely.ops import unary_union
sys.path.insert(0,'/tmp/claude-0/s/112818362011/scratchpad/pipes'); from ovl import w2d, d2w
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
# photo -> drawing (least squares over matched bbox corners: building 320/2k, building 320/2.5k bottom, valitsejamaja)
P=np.array([[357,1466],[516,1550],[499,1743],[672,1844],[173,1473],[274,1592]],float)
D=np.array([[1513,1477],[1707,1579],[1684,1813],[1895,1936],[1287,1482],[1414,1632]],float)
A=np.c_[P[:,0],np.ones(6)]; sx,tx=np.linalg.lstsq(A,D[:,0],rcond=None)[0]
A=np.c_[P[:,1],np.ones(6)]; sy,ty=np.linalg.lstsq(A,D[:,1],rcond=None)[0]
res=np.c_[P[:,0]*sx+tx-D[:,0],P[:,1]*sy+ty-D[:,1]]
print('scale',round(sx,4),round(sy,4),'resid px max',np.abs(res).max().round(1),'= m',(np.abs(res).max()*0.127).round(2))
ph=np.asarray(Image.open('/root/.claude/uploads/a3e88bb1-34df-5aad-b7f5-2f81db74ec0f/bd917f51-image.jpg').convert('RGB')).astype(int)
r,g,b=ph[...,0],ph[...,1],ph[...,2]
m=(r>70)&(r<215)&(g<75)&(b<70)&(r-g>45)
m=ndi.binary_closing(ndi.binary_opening(m,iterations=3),iterations=6)
lab,n=ndi.label(m)
blobs=[]
for i in range(1,n+1):
    cnt=(lab==i).sum()
    if cnt<1500: continue
    mk=(lab==i).astype('uint8')*255
    # polygon from mask contour: use convex-ish outline via marching squares-lite: take boundary pixels -> shapely union of pixel boxes is heavy; downsample
    ys,xs=np.nonzero(lab==i)
    step=3; cells=set(zip((xs//step).tolist(),(ys//step).tolist()))
    polys=[Polygon([(x*step,y*step),((x+1)*step,y*step),((x+1)*step,(y+1)*step),(x*step,(y+1)*step)]) for x,y in cells]
    pg=unary_union(polys)
    def tw(pp):
        return [d2w(px*sx+tx, py*sy+ty) for px,py in pp]
    gs=[pg] if pg.geom_type=='Polygon' else list(pg.geoms)
    W=unary_union([Polygon(tw(q.exterior.coords),[tw(h.coords) for h in q.interiors]) for q in gs])
    blobs.append((cnt,xs.mean(),ys.mean(),W))
blobs.sort(key=lambda t:t[1])
kma=pickle.load(open(S+'up/kit/all.pkl','rb')); ext=pickle.load(open(S+'up/kit/extra.pkl','rb'))
vv=[(wkt.loads(g),p) for _,g,p in kma.get('kmakitsendused:kma_avalik_veevarustus',[])]
torud=unary_union([g for g,p in vv if 'torustik' in (p.get('nahtus_id_vaartus') or '')])
san=unary_union([wkt.loads(g) for _,g,p in ext.get('eelis:kr_puurk_sankaitseala',[])])
park=unary_union([wkt.loads(g) for _,g,p in ext.get('eelis:kr_kaitseala',[])])
PL=shape(json.load(open(S+'up/ky.json'))['features'][0]['geometry'])
out=[]
for k,(cnt,mx,my,Wg) in enumerate(blobs,1):
    mr=Wg.minimum_rotated_rectangle; cs=list(mr.exterior.coords)
    import math
    e=[math.dist(cs[i],cs[i+1]) for i in range(2)]
    row={'laik':k,'photo_xy':[round(mx),round(my)],'pind_m2':round(Wg.area),'mõõt_m':[round(max(e),1),round(min(e),1)],
         'torude_vööndis_m2':round(Wg.intersection(torud).area,1),'kaugus_torude_vööndist_m':round(Wg.distance(torud),1),
         'sanitaarkaitsealas_m2':round(Wg.intersection(san).area,1),'kaitsealuses_pargis_m2':round(Wg.intersection(park).area,1),
         'kinnistust_väljas_m2':round(Wg.difference(PL).area,1),'keskpunkt':[round(Wg.centroid.x,1),round(Wg.centroid.y,1)]}
    out.append(row); print(row)
pickle.dump([b[3] for b in blobs],open(S+'pipes/marks.pkl','wb'))
# pipes: which mains run through the east part, with a short description
for g,p in vv:
    if 'torustik' in (p.get('nahtus_id_vaartus') or '') and any(g.distance(b[3])<15 for b in blobs):
        print('TORU',p.get('nahtus_id_vaartus'),'|',p.get('nimi'),'| min kaugus laigust',round(min(g.distance(b[3]) for b in blobs),1),'| kinnistul m2',round(g.intersection(PL).area))
json.dump(out,open(S+'pipes/marks.json','w'),ensure_ascii=False,indent=1)
# picture: drawing crop with marks
im=Image.open(S+'pipes/ovl_full.png').convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
for _,_,_,Wg in blobs:
    for q in ([Wg] if Wg.geom_type=='Polygon' else Wg.geoms):
        d.polygon([w2d(x,y) for x,y in q.exterior.coords],fill=(200,0,0,90),outline=(160,0,0,255))
Image.alpha_composite(im,ov).convert('RGB').crop((1100,1300,2520,2100)).save(S+'pipes/marks_east.png')
