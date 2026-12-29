P=/tmp/claude-0/s/400216165702/scratchpad/cam5; for p in "4.5 0" "5.24 1" "6.12 2" "8.98 3"; do set -- $p; python3 abertura.py $P quadro $1 $P/q$2.png & done; wait
python3 - <<'F'
import numpy as np
from PIL import Image
P='/tmp/claude-0/s/400216165702/scratchpad/cam5/';S=Image.new('RGB',(1930,2180))
for i in range(4):
    a=np.asarray(Image.open(f'{P}q{i}.png').convert('RGB')).astype(float)/255; g=(np.clip(a,0,1)**.4*255).astype('uint8'); S.paste(Image.fromarray((a*255).astype('uint8')).resize((960,540),1),(0,i*545)); S.paste(Image.fromarray(g).resize((960,540),1),(970,i*545)); print(i,(a[:14].max(),a[-14:].max(),a[:,:24].max(),a[:,-24:].max()))
S.save(P+'../ab.jpg',quality=93)
F
