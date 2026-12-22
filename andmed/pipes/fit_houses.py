import json, pickle, math, sys
from shapely import wkt
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
sys.path.insert(0,'/tmp/claude-0/s/112818362011/scratchpad/pipes'); from ovl import w2d, d2w
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
marks=pickle.load(open(S+'pipes/marks.pkl','rb'))
kma=pickle.load(open(S+'up/kit/all.pkl','rb'))
vv=[(wkt.loads(g),p) for _,g,p in kma.get('kmakitsendused:kma_avalik_veevarustus',[])]
torud=unary_union([g for g,p in vv if 'torustik' in (p.get('nahtus_id_vaartus') or '')])
PXM=0.127  # m per drawing px
def house(cxw,cyw,L,D):
    u,v=w2d(cxw,cyw); hl,hd=L/2/PXM,D/2/PXM
    return Polygon([d2w(u-hl,v-hd),d2w(u+hl,v-hd),d2w(u+hl,v+hd),d2w(u-hl,v+hd)])
# drawing x-axis direction in world, to slide houses along their long axis
u0,v0=w2d(669250,6471240); ax=d2w(u0+1/PXM,v0); dirx=(ax[0]-669250,ax[1]-6471240)
print('house axis in world (unit):',[round(v,3) for v in dirx],'bearing deg from north',round(math.degrees(math.atan2(dirx[0],dirx[1])),1))
for name,(L,D) in {'S':(31.2,10.0),'L':(37.5,10.6)}.items():
    for k,m in enumerate(marks,1):
        c=m.centroid; h=house(c.x,c.y,L,D)
        # free run along axis: slide until zone hit on each side
        def clear(sign):
            for s10 in range(0,400):
                s=sign*s10/10; hh=house(c.x+dirx[0]*s,c.y+dirx[1]*s,L,D)
                if hh.intersects(torud): return s
            return None
        print(name,'maja',k,'| keskel laigul: torude vööndis m2',round(h.intersection(torud).area,1),'kaugus vööndist m',round(h.distance(torud),1),
              '| laigu katab maja %',round(100*h.intersection(m).area/h.area),'| nihe läände kuni vööndini',clear(-1),'idasse',clear(1))
# free length between the two N-S pipe zones along house 2 line
c=marks[1].centroid
line=LineString([(c.x-dirx[0]*80,c.y-dirx[1]*80),(c.x+dirx[0]*80,c.y+dirx[1]*80)])
gap=line.difference(torud)
segs=[g for g in (gap.geoms if hasattr(gap,'geoms') else [gap]) if g.distance(c)<1]
print('vaba pikkus torude vööndite vahel maja 2 teljel, m:',[round(s.length,1) for s in segs])
c=marks[0].centroid
line=LineString([(c.x-dirx[0]*80,c.y-dirx[1]*80),(c.x+dirx[0]*80,c.y+dirx[1]*80)])
gap=line.difference(torud); segs=[g for g in (gap.geoms if hasattr(gap,'geoms') else [gap]) if g.distance(c)<1]
print('maja 1 teljel vaba pikkus (läänes kuni joonise servani 80 m):',[round(s.length,1) for s in segs])
print('---debug')
for k,m in enumerate(marks,1):
    c=m.centroid
    line=LineString([(c.x-dirx[0]*80,c.y-dirx[1]*80),(c.x+dirx[0]*80,c.y+dirx[1]*80)])
    X=line.intersection(torud)
    parts=list(X.geoms) if hasattr(X,'geoms') else [X]
    # signed position along axis of each crossing
    def pos(pt): return (pt[0]-c.x)*dirx[0]+(pt[1]-c.y)*dirx[1]
    print('maja',k,'telje lõiked torude vööndiga (m teljel, keskpunktist):',sorted([(round(pos(p.coords[0]),1),round(pos(p.coords[-1]),1)) for p in parts if not p.is_empty]))
    print('  laigu ulatus teljel:',round(min(pos(p) for p in m.exterior.coords) if m.geom_type=='Polygon' else 0,1),round(max(pos(p) for p in m.exterior.coords) if m.geom_type=='Polygon' else 0,1))
