import json, pickle, sys, math, numpy as np
from shapely.geometry import shape, Polygon, Point, LineString
from shapely.ops import unary_union
sys.path.insert(0,'/tmp/claude-0/s/112818362011/scratchpad/pipes'); from ovl import w2d, d2w
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
PXM=0.127
P=pickle.load(open(S+'pipes/placed.pkl','rb')); east=P['east']
u0,v0=w2d(669250,6471240); ax=d2w(u0+1/PXM,v0); AX=np.array([ax[0]-669250,ax[1]-6471240]); PE=np.array([-AX[1],AX[0]])
def coords(h):  # along-axis/perp extents of polygon relative to origin O
    return h
O=np.array([669250.0,6471240.0])
def st(p): q=np.array(p)-O; return np.dot(q,AX),np.dot(q,PE)
def wp(s,t): return tuple(O+AX*s+PE*t)
res={}
for name,(h1,h2) in P['houses'].items():
    s1=[st(p) for p in h1.exterior.coords]; s2=[st(p) for p in h2.exterior.coords]
    e1=max(s for s,t in s1); w2=min(s for s,t in s2); south1=min(t for s,t in s1); north1=max(t for s,t in s1)
    best=None
    for xb in np.arange(e1+4, w2-4+0.01, 0.25):          # vertical part of the boundary (perp to axis)
        for yb in np.arange(south1-4, south1-30, -0.25):  # step: horizontal part south of house 1
            # west plot = region s<xb and t>yb
            Wq=Polygon([wp(-400,yb),wp(xb,yb),wp(xb,400),wp(-400,400)])
            Wp=east.intersection(Wq); Ep=east.difference(Wq)
            if Wp.area>=4000 and Ep.area>=4000 and Ep.geom_type=='Polygon' and Wp.geom_type=='Polygon':
                sc=abs(Wp.area-Ep.area)
                if best is None or sc<best[0]: best=(sc,xb,yb,Wp,Ep)
    if best:
        sc,xb,yb,Wp,Ep=best
        line=LineString([wp(-400,yb),wp(xb,yb),wp(xb,400)]).intersection(east.buffer(0.5))
        print(name,'astmeline piir: lääne',round(Wp.area),'ida',round(Ep.area),'| maja1 kaugus piirist',round(h1.distance(line),1),'maja2',round(h2.distance(line),1),
              '| idakrundi kitsaim koht lõunaribas m', round(min(Ep.intersection(Polygon([wp(-400,-400),wp(xb,-400),wp(xb,yb),wp(-400,yb)])).bounds[3:4] or [0]),1))
        res[name]={'line':line,'W':Wp,'E':Ep,'xb':xb,'yb':yb}
    else: print(name,'astmelist lahendust ei leitud')
# width of the southern strip that goes to the east plot
for name,r in res.items():
    strip=r['E'].intersection(Polygon([wp(-400,-400),wp(r['xb'],-400),wp(r['xb'],r['yb']),wp(-400,r['yb'])]))
    ts=[st(p)[1] for g in (strip.geoms if hasattr(strip,'geoms') else [strip]) for p in g.exterior.coords]
    print(name,'lõunariba pind',round(strip.area),'laius risti teljega u',round(max(ts)-min(ts),1),'m')
pickle.dump(res,open(S+'pipes/step.pkl','wb'))
