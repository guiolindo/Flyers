# nitidez do rosto em escala fixa (200px), sem contar o ruído: energia de detalhe médio / contraste
import json,glob,cv2,numpy as np,sys
from PIL import Image,ImageOps
from multiprocessing import Pool
cv2.setNumThreads(1)
m={}
for f in glob.glob('m.jsonl.*'):
    for l in open(f): j=json.loads(l); m[j['nome']]=j
def md(n):
    j=m[n]; o=[]
    if not j['rostos']: return n,o
    g=np.asarray(ImageOps.exif_transpose(Image.open('full/'+n)).convert('L')).astype(np.float32)
    r=sorted(j['rostos'],key=lambda r:-r['cx'][2]*r['cx'][3]); a0=r[0]['cx'][2]
    for q in r[:8]:
        x,y,w,h=q['cx']
        if w<.5*a0: continue
        c=g[max(0,int(y)):int(y+h),max(0,int(x)):int(x+w)]
        if c.size<900: continue
        e=140/w; c=cv2.resize(c,None,fx=e,fy=e,interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC)
        c=c/(c.mean()+4)
        d=cv2.GaussianBlur(c,(0,0),1.1)-cv2.GaussianBlur(c,(0,0),2.2)
        k=cv2.GaussianBlur(c,(0,0),2.2)-cv2.GaussianBlur(c,(0,0),9)
        o.append([round(float(np.percentile(np.abs(d),95)/np.percentile(np.abs(k),95)),3),[x,y,w,h],q['olhos']])
    return n,o
if __name__=='__main__':
    p,t=int(sys.argv[1]),int(sys.argv[2])
    N=sorted(m)[p::t]
    with Pool(4) as P, open(f'nit.{p}','w') as f:
        for n,o in P.imap_unordered(md,N,chunksize=4): f.write(json.dumps([n,o])+'\n')
