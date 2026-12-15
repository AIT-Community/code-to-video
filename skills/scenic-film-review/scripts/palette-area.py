import numpy as np, json
from PIL import Image
from pathlib import Path
def measure(img):
 a=np.asarray(img.convert("RGB"))/255
 h,w,c=a.shape
 m=np.ones((h,w),bool);m[:int(h*.18),:int(w*.16)]=False
 y=a[m]@[.2126,.7152,.0722]
 hue,sat,val=np.array(img.convert("HSV"))[m].T/255
 warm=((hue<1/6)|(hue>.93))&(sat>.15)&(val>.32)
 return {k:round(v*100,1) for k,v in dict(dark=(y<.30).mean(),light=(y>.6).mean(),warm=warm.mean(),white=(y>.97).mean()).items()}
if __name__=='__main__':
 import sys
 if len(sys.argv)!=3: raise SystemExit('palette-area.py before.jpg after.jpg')
 a,b=map(Image.open,sys.argv[1:])
 assert a.size==b.size
 print(json.dumps([measure(a),measure(b)]))
