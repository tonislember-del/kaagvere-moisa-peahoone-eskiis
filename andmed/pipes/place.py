import json, pickle, sys, math, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from shapely import wkt
from shapely.geometry import shape, Polygon, Point, LineString
from shapely.ops import unary_union
sys.path.insert(0,'/tmp/claude-0/s/112818362011/scratchpad/pipes'); from ovl import w2d, d2w
Image.MAX_IMAGE_PIXELS=None
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
PXM=0.127
kma=pickle.load(open(S+'up/kit/all.pkl','rb')); ext=pickle.load(open(S+'up/kit/extra.pkl','rb'))
vv=[(wkt.loads(g),p) for _,g,p in kma.get('kmakitsendused:kma_avalik_veevarustus',[])]
torud=unary_union([g for g,p in vv if 'torustik' in (p.get('nahtus_id_vaartus') or '')])
san=unary_union([wkt.loads(g) for _,g,p in ext.get('eelis:kr_puurk_sankaitseala',[])])
park=unary_union([wkt.loads(g) for _,g,p in ext.get('eelis:kr_kaitseala',[])])
PL=shape(json.load(open(S+'up/ky.json'))['features'][0]['geometry'])
marks=pickle.load(open(S+'pipes/marks.pkl','rb'))
etp=pickle.load(open(S+'pipes/etplots.pkl','rb'))
# valitsejamaja from the pink block in the drawing
vm=Polygon([d2w(1287,1482),d2w(1414,1482),d2w(1414,1632),d2w(1287,1632)])
# II-class trees: blue-violet discs in the drawing
a=np.asarray(Image.open(S+'etfit/p26-26.png').convert('RGB')).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
blue=(b>200)&(r>110)&(r<175)&(g>110)&(g<175)&(b-r>45)
lab,n=ndi.label(ndi.binary_opening(blue,iterations=1))
trees=[]
for i,sl in enumerate(ndi.find_objects(lab),1):
    m=lab[sl]==i; cnt=m.sum()
    if cnt<150: continue
    ys,xs=np.nonzero(lab==i); u,v=xs.mean(),ys.mean(); rad=math.sqrt(cnt/math.pi)*PXM
    x,y=d2w(u,v)
    if PL.buffer(5).contains(Point(x,y)): trees.append((x,y,rad))
print('II klassi puid kinnistul',len(trees),[(round(x,1),round(y,1),round(rr,1)) for x,y,rr in trees])
u0,v0=w2d(669250,6471240); ax=d2w(u0+1/PXM,v0); AX=np.array([ax[0]-669250,ax[1]-6471240]); PE=np.array([-AX[1],AX[0]])  # PE = left of axis = drawing up (north-ish)
def house(c,L,D):
    c=np.array(c); hl,hd=L/2,D/2
    return Polygon([tuple(c-AX*hl-PE*hd),tuple(c+AX*hl-PE*hd),tuple(c+AX*hl+PE*hd),tuple(c-AX*hl+PE*hd)])
CLR=2.0
def ok(h,other=None):
    return (h.distance(torud)>=CLR and PL.buffer(-4).contains(h) and h.distance(san)>0 and not h.intersects(park.buffer(0))
            and h.distance(vm)>=15 and (other is None or h.distance(other)>=8))
out={}
for name,(L,D) in {'S':(31.2,10.0),'L':(37.5,10.6)}.items():
    placed=[]
    for k,m in enumerate(marks):
        c0=np.array([m.centroid.x,m.centroid.y]); best=None
        for s in np.arange(-12,12.01,0.25):
            for t in np.arange(-8,8.01,0.25):
                c=c0+AX*s+PE*t; h=house(c,L,D)
                if ok(h, placed[0] if placed else None):
                    dist=math.hypot(s,t)
                    if best is None or dist<best[0]-1e-9: best=(dist,s,t,h)
        dist,s,t,h=best
        info={'nihe_m':round(dist,2),'piki_telge_m':round(s,2),'risti_m':round(t,2),'kaugus_torude_vööndist_m':round(h.distance(torud),2),
              'kaugus_kinnistu_piirist_m':round(h.distance(PL.exterior),2),'kaugus_valitsejamajast_m':round(h.distance(vm),1),
              'laigu_katvus_%':round(100*h.intersection(m).area/h.area),
              'II_klassi_puud_võra_all':[ (round(x),round(y)) for x,y,rr in trees if h.distance(Point(x,y))<rr],
              'ET_krundil_4115_m2':round(h.intersection(etp['4115']).area),'ET_krundil_4410_m2':round(h.intersection(etp['4410']).area)}
        print(name,'maja',k+1,info)
        placed.append(h)
    if len(placed)==2: print(name,'majade vahe m',round(placed[0].distance(placed[1]),1))
    out[name]=placed
# east part as union of the two ET plots; split by a line along PE (perpendicular to house axis) so that both halves >=4000 and line midway-ish
east=unary_union([etp['4115'],etp['4410']]).buffer(0.8).buffer(-0.8)
print('idaosa pind ET joonise järgi m2',round(east.area))
splits={}
for name,(h1,h2) in out.items():
    best=None
    for s in np.arange(-60,60,0.25):
        c=np.array([h1.centroid.x,h1.centroid.y])+AX*s
        line=LineString([tuple(c-PE*200),tuple(c+PE*200)])
        cut=Polygon([tuple(c-PE*200),tuple(c+PE*200),tuple(c+PE*200+AX*400),tuple(c-PE*200+AX*400)])
        e=east.intersection(cut); w=east.difference(cut)
        d1,d2=h1.distance(line),h2.distance(line)
        if h1.intersects(cut) or not h2.within(cut): continue
        score=abs(e.area-w.area)
        if min(e.area,w.area)>=4000 and min(d1,d2)>=4 and (best is None or score<best[0]): best=(score,s,round(w.area),round(e.area),round(d1,1),round(d2,1),line)
    if best: print(name,'uus piir: lääne m2',best[2],'ida m2',best[3],'maja1 kaugus piirist',best[4],'maja2',best[5]); splits[name]=best[6]
    else: print(name,'4000 m2 jaotus ei õnnestu')
pickle.dump({'houses':out,'splits':splits,'trees':trees,'vm':vm,'east':east},open(S+'pipes/placed.pkl','wb'))
