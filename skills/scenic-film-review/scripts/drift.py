"""Compare textured patches in a stationary shot, in pixels. Requires NumPy and ffmpeg."""
import argparse
import subprocess
import numpy as np

p=argparse.ArgumentParser()
p.add_argument("file")
p.add_argument("first")
p.add_argument("second")
p.add_argument("--region",nargs=4,required=True,type=int,metavar=("LEFT","TOP","WIDTH","HEIGHT"))
p.add_argument("--search",type=int,default=50)
args=p.parse_args()
x,y,w,h=args.region
s=args.search
if s<1 or x<s or y<s or min(w,h)<25: p.error("region too close to edge or too small")
def decoded(time):
    raw=subprocess.check_output(["ffmpeg","-v","error","-ss",time,"-i",args.file,"-frames:v","1","-vf",
        f"format=gray,crop={w+2*s}:{h+2*s}:{x-s}:{y-s}","-f","rawvideo","-"])
    return np.frombuffer(raw,np.uint8).reshape(h+2*s,w+2*s).astype(float)
a,b=decoded(args.first),decoded(args.second)
def sums(v,n):
    h=np.pad(v.cumsum(0).cumsum(1),((1,0),(1,0)))
    return h[n:,n:]+h[:-n,:-n]-h[n:,:-n]-h[:-n,n:]
n=25
matches=[]
for i in range(0,h-n+1,16):
    for j in range(0,w-n+1,16):
        patch=a[s+i:s+i+n,s+j:s+j+n]
        if patch.std()<15: continue
        sub=b[i:i+2*s+n,j:j+2*s+n]
        energy=np.maximum(1.,sums(sub*sub,n)-sums(sub,n)**2/(n*n))
        cross=np.fft.ifft2(np.fft.fft2(sub)*np.conj(np.fft.fft2(patch-patch.mean(),s=sub.shape))).real
        cc=cross[:2*s+1,:2*s+1]/(n*patch.std()*np.sqrt(energy))
        dy,dx=np.unravel_index(cc.argmax(),cc.shape)
        score=cc[dy,dx]
        cc[max(0,dy-4):dy+5,max(0,dx-4):dx+5]=-1
        if score>.76 and score-cc.max()>.075 and max(abs(dx-s),abs(dy-s))<s:
            matches.append([dx-s,dy-s])
if len(matches)<5: raise SystemExit("Insufficient reliable texture matches")
print("patches",len(matches),"median xy",np.median(matches,axis=0),
      "length percentiles 50,90",np.round(np.percentile(np.linalg.norm(matches,axis=1),[50,90]),1))
