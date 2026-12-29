"""Hace public/dia.webp y public/noche.webp a partir de escena.c, que calcula la luz de un andén inventado.
Uso, desde scripts/escena:  gcc -O3 -march=native -ffast-math -o escena escena.c -lm
  ./escena 1080 2341 256 0 2 p0.bin & ./escena 1080 2341 256 1 2 p1.bin & wait      (unos 7 minutos)
  python revelar.py p 1080 2341
Las luces se guardan por separado: para otra hora del día basta con cambiar mezcla(), sin volver a calcular."""
import sys, numpy as np, cv2
def lee(pre,W,H):
    o=np.zeros((H,W,22),np.float32)
    for i in (0,1): d=np.fromfile(f'{pre}{i}.bin',np.float32).reshape(-1,W,22); o[i::2]=d
    return o
def tono(c,exp,sat=1.0):
    c=np.maximum(c*exp,0); a,b,cc,d,e=2.51,.03,2.43,.59,.14; c=np.clip(c*(a*c+b)/(c*(cc*c+d)+e),0,1); l=c.mean(2,keepdims=True); c=np.clip(l+(c-l)*sat,0,1); return c**(1/2.2)
def brillo(c,umbral,k,s):
    H,W=c.shape[:2]; b=np.clip(c-umbral,0,8); p=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); m=sum(cv2.GaussianBlur(p,(0,0),W/393*x/4) for x in s)/len(s); return c+k*cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
def mezcla(o,modo,linea=(.55,.60,1.0)):
    g=[o[...,i*3:i*3+3] for i in range(7)]; T=o[...,21:22]; ln=np.array(linea,np.float32)
    if modo=='dia': c=g[0]*.80+g[1]*1.75+g[3]*.02+g[4]*.08; niebla=np.array([.74,.86,.97],np.float32)*.9; exp,sat,k=.50,1.32,.06
    elif modo=='noche': c=g[2]*.62+g[0]*np.array([.03,.04,.09],np.float32)*.5+g[3]*1.15+g[4]*.45+g[5]*.55+g[6]*ln*1.1; niebla=np.array([.42,.26,.26],np.float32)*.5; exp,sat,k=1.0,1.12,.45
    elif modo=='amanecer': c=g[2]*np.array([1.3,.9,.75],np.float32)*.6+g[0]*np.array([.5,.42,.5],np.float32)*.5+g[1]*np.array([1.0,.45,.2],np.float32)*.25+g[3]*.25+g[4]*.4+g[5]*.3+g[6]*ln*.5; niebla=np.array([.75,.5,.45],np.float32)*.7; exp,sat,k=.95,1.05,.4
    c=c*T+niebla*(1-T); c=brillo(c,1.0,k,(4,14,40)); return tono(c,exp,sat)
if __name__=='__main__':
    from pathlib import Path
    from PIL import Image
    pre,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); o=lee(pre,W,H); P=Path(__file__).resolve().parents[2]/'public'
    for m in ('dia','noche'):
        i=(mezcla(o,m)[...,::-1]*255+.5).astype(np.uint8); i=cv2.fastNlMeansDenoisingColored(i,None,3 if m=='dia' else 4,4,5,17); Image.fromarray(i[...,::-1]).save(P/f'{m}.webp',quality=86,method=6)
