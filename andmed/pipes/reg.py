import json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
S='/home/user/kaagvere-moisa-peahoone-eskiis/andmed/'
ph=np.asarray(Image.open('/root/.claude/uploads/a3e88bb1-34df-5aad-b7f5-2f81db74ec0f/bd917f51-image.jpg').convert('RGB')).astype(int)
dr=np.asarray(Image.open(S+'etfit/p26-26.png').convert('RGB')).astype(int)
def blobs(a,mask,minpx):
    lab,n=ndi.label(ndi.binary_opening(mask,iterations=2))
    out=[]
    for i,sl in enumerate(ndi.find_objects(lab),1):
        cnt=(lab[sl]==i).sum()
        if cnt>=minpx:
            ys,xs=np.nonzero(lab==i); out.append((round(xs.mean(),1),round(ys.mean(),1),cnt,sl[1].start,sl[0].start,sl[1].stop,sl[0].stop))
    return out
def pink(a): r,g,b=a[...,0],a[...,1],a[...,2]; return (r>215)&(g<130)&(b>90)&(b<190)
def brown(a): r,g,b=a[...,0],a[...,1],a[...,2]; return (r>150)&(r<215)&(g>100)&(g<165)&(b>40)&(b<110)&(r-b>70)
for nm,a,mp in (('photo',ph,300),('draw',dr,400)):
    print(nm,'PINK',blobs(a,pink(a),mp)[:5])
    bb=blobs(a,brown(a),mp); print(nm,'BROWN',len(bb)); [print('  ',x) for x in sorted(bb,key=lambda t:-t[2])[:10]]
