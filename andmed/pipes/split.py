import json, pickle, sys, math, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from shapely import wkt
from shapely.geometry import shape, Polygon, Point, LineString
from shapely.ops import unary_union, split as ssplit
sys.path.insert(0,'/tmp/claude-0/s/112818362011/scratchpad/pipes'); from ovl import w2d, d2w
Image.MAX_IMAGE_PIXELS=None
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
PXM=0.127
P=pickle.load(open(S+'pipes/placed.pkl','rb')); east=P['east']
PL=shape(json.load(open(S+'up/ky.json'))['features'][0]['geometry'])
kma=pickle.load(open(S+'up/kit/all.pkl','rb'))
vv=[(wkt.loads(g),p) for _,g,p in kma.get('kmakitsendused:kma_avalik_veevarustus',[])]
torud=unary_union([g for g,p in vv if 'torustik' in (p.get('nahtus_id_vaartus') or '')])
# fix trees: close the disc before labelling
a=np.asarray(Image.open(S+'etfit/p26-26.png').convert('RGB')).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
blue=(b>200)&(r>100)&(r<180)&(g>100)&(g<180)&(b-r>40)
blue=ndi.binary_fill_holes(ndi.binary_closing(blue,iterations=4))
lab,n=ndi.label(blue); trees=[]
for i,sl in enumerate(ndi.find_objects(lab),1):
    cnt=(lab[sl]==i).sum()
    if cnt<200: continue
    ys,xs=np.nonzero(lab==i); x,y=d2w(xs.mean(),ys.mean()); rad=math.sqrt(cnt/math.pi)*PXM
    if PL.buffer(3).contains(Point(x,y)): trees.append((x,y,rad))
print('II klassi puud kinnistul:',[(round(x,1),round(y,1),round(rr,1)) for x,y,rr in trees])
u0,v0=w2d(669250,6471240); ax=d2w(u0+1/PXM,v0); AX=np.array([ax[0]-669250,ax[1]-6471240]); PE=np.array([-AX[1],AX[0]])
for name,(h1,h2) in P['houses'].items():
    print('==',name)
    for k,h in enumerate((h1,h2),1):
        print('  maja',k,'II kl puu võra all:',[(round(x),round(y),round(rr,1)) for x,y,rr in trees if h.distance(Point(x,y))<rr],
              ' lähim II kl puu tüvi m:',round(min(h.distance(Point(x,y)) for x,y,rr in trees),1))
    # best straight line (any angle) with h1 >=4 m west, h2 >=4 m east: maximise east area
    best=None
    c1=np.array([h1.centroid.x,h1.centroid.y])
    for ang in np.arange(-40,40.1,2):
        th=math.radians(ang); dvec=PE*math.cos(th)+AX*math.sin(th); nvec=np.array([dvec[1],-dvec[0]])
        if np.dot(nvec,AX)<0: nvec=-nvec
        for s in np.arange(0,60,0.25):
            c=c1+AX*s
            cut=Polygon([tuple(c-dvec*300),tuple(c+dvec*300),tuple(c+dvec*300+nvec*400),tuple(c-dvec*300+nvec*400)])
            line=LineString([tuple(c-dvec*300),tuple(c+dvec*300)])
            if h1.intersects(cut) or h1.distance(line)<4: continue
            if not h2.within(cut) or h2.distance(line)<4: break
            e=east.intersection(cut).area
            if best is None or e>best[0]: best=(e,ang,s,east.difference(cut).area)
    print('  suurim idakrunt sirge piiriga (majad >=4 m piirist):',round(best[0]),'m2 nurk',best[1],'° läänekrunt idaosas',round(best[3]))
    # how far must house 1 be moved west (keeping house 2) so that east plot reaches 4000?
    for extra in np.arange(0,30,0.5):
        hh=Polygon([tuple(np.array(p)-AX*extra) for p in h1.exterior.coords])
        okk=False
        for s in np.arange(0,60,0.25):
            c=np.array([hh.centroid.x,hh.centroid.y])+AX*s; line=LineString([tuple(c-PE*300),tuple(c+PE*300)])
            cut=Polygon([tuple(c-PE*300),tuple(c+PE*300),tuple(c+PE*300+AX*400),tuple(c-PE*300+AX*400)])
            if hh.intersects(cut) or hh.distance(line)<4: continue
            if not h2.within(cut) or h2.distance(line)<4: break
            if east.intersection(cut).area>=4000: okk=True; break
        if okk: print('  maja 1 tuleks nihutada veel',extra,'m läände, et idakrunt saaks 4000 m2 (sirge piir risti teljega)'); break
    # pipe-corridor boundary: east of pipe zone
    pz=torud.intersection(east.buffer(30))
    print('  idaosa pind torukoridorist idas (kui piir järgib toru):', round(east.difference(unary_union([east.intersection(Polygon([tuple(np.array([h1.centroid.x,h1.centroid.y])-AX*200-PE*300),tuple(np.array([h1.centroid.x,h1.centroid.y])-AX*200+PE*300),tuple(np.array([h1.centroid.x,h1.centroid.y])+AX*0+PE*300),tuple(np.array([h1.centroid.x,h1.centroid.y])+AX*0-PE*300)]))])).area))
pickle.dump(trees,open(S+'pipes/trees2.pkl','wb'))
