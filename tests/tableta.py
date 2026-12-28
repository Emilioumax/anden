"""Tableta y computadora: la ruta, la línea y la estación nunca quedan cortadas ni tapadas, en iPad y en navegador.
Uso: python tests/tableta.py listo-para-publicar"""
import http.server, json, sys, threading
from playwright.sync_api import sync_playwright
class S(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=sys.argv[1],**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),S); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
V=json.dumps({'origen':'pantitlan','destino':'universidad'})
FUERA="""()=>{const m=document.querySelector('.mapa').getBoundingClientRect(),h=document.querySelector('.hoja')?.getBoundingClientRect(),a=document.querySelector('.mapa-arriba').getBoundingClientRect();
 const r=[...document.querySelectorAll('.mapa .marcado circle, .mapa .marcado text, .mapa .recorrido polyline')].map(e=>e.getBoundingClientRect());
 const mal=r.filter(b=>b.left<m.left-1||b.right>m.right+1||b.bottom>m.bottom+1||b.top<a.bottom-8||(h&&b.left<h.right&&b.right>h.left&&b.top<h.bottom&&b.bottom>h.top)); const c=r.reduce((s,b)=>[Math.min(s[0],b.left),Math.max(s[1],b.right)],[1e9,-1e9]);
 return [r.length,mal.length,Math.round((c[1]-c[0])/m.width*100)]}"""
W=((1024,1366),(1366,1024),(1180,820),(1024,768),(1440,900),(1920,1080)); malas=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in W:
      for iph in (True,False):
        c=b.new_context(viewport={'width':w,'height':h},locale='es-MX',timezone_id='America/Mexico_City',has_touch=True,service_workers='block',reduced_motion='reduce')
        c.add_init_script(f"localStorage.setItem('anden-viaje',{json.dumps(V)})"+(";document.addEventListener('DOMContentLoaded',()=>document.documentElement.dataset.app='iphone')" if iph else ''))
        for e in ('inicio','rutas','mapa','avisos'):
            g=c.new_page(); g.goto(U+'#'+e); g.wait_for_selector('.cabeza, .mapa'); g.wait_for_timeout(500); r=g.evaluate(FUERA)
            if r[1] or r[2]<25: malas+=1; print('MAL',w,h,iph,e,r)
            if g.evaluate("document.documentElement.scrollHeight>innerHeight+1||[...document.querySelectorAll('.hoja,.mapa-zoom')].some(e=>e.getBoundingClientRect().bottom>innerHeight)"): malas+=1; print('MAL, algo se sale de la pantalla',w,h,iph,e)
            if e=='rutas': # cambiar de sección sin recargar
                for v in ('inicio','mapa','avisos','rutas'):
                    g.evaluate(f"location.hash='{v}'"); g.wait_for_timeout(350); r=g.evaluate(FUERA)
                    if r[1] or r[2]<25: malas+=1; print('MAL al cambiar a',w,h,iph,v,r)
            g.close()
        # línea resaltada y estación elegida
        g=c.new_page(); g.goto(U+'#inicio'); g.wait_for_timeout(500); g.click('.mapa-lineas button:nth-child(8)'); g.wait_for_timeout(300)
        r=g.evaluate("""()=>{const m=document.querySelector('.mapa').getBoundingClientRect(),h=document.querySelector('.hoja').getBoundingClientRect();const r=[...document.querySelectorAll('.mapa .via.l8 polyline')].map(e=>e.getBoundingClientRect());return [r.length,r.filter(b=>b.left<m.left||b.right>m.right||b.bottom>m.bottom||(b.left<h.right&&b.right>h.left&&b.top<h.bottom&&b.bottom>h.top)).length]}""")
        if r[1]: malas+=1; print('MAL línea',w,h,iph,r)
        g.click('.hoja .recorre li:nth-child(3) button'); g.wait_for_timeout(300)
        r=g.evaluate("""()=>{const m=document.querySelector('.mapa').getBoundingClientRect(),h=document.querySelector('.hoja').getBoundingClientRect(),b=document.querySelector('.marcado.elegida').getBoundingClientRect();return b.left<m.left||b.right>m.right||b.bottom>m.bottom||(b.left<h.right&&b.right>h.left&&b.top<h.bottom&&b.bottom>h.top)}""")
        if r: malas+=1; print('MAL ficha',w,h,iph)
        c.close()
    b.close()
print('FALLAS:', malas or 'ninguna'); sys.exit(malas > 0)
