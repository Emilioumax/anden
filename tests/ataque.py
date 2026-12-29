"""Ataca la web con enlaces, datos guardados y listas de cierres maliciosos: no debe caerse, ejecutar nada ni conectarse a otro lado.
Uso: python tests/ataque.py listo-para-publicar enlaces|guardado|lista"""
import http.server, threading, json, sys
from playwright.sync_api import sync_playwright
D=sys.argv[1]
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer.handle_error=lambda *a: None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
X='<img src=x onerror="window.MALO=1">'
with sync_playwright() as p:
    b=p.chromium.launch(); mal=[]; PARTE=sys.argv[2]
    def nueva(cierres=None):
        c=b.new_context(viewport={'width':390,'height':844},service_workers='block'); g=c.new_page(); g.err=[]; g.on('pageerror',lambda e:g.err.append(str(e)[:120])); g.fuera=[]; g.on('request',lambda r: r.url.startswith(('http','ws')) and not r.url.startswith(U) and g.fuera.append(r.url))
        if cierres is not None: g.route('**/cierres.json',lambda r:r.fulfill(json=cierres) if not isinstance(cierres,str) else r.fulfill(body=cierres,content_type='application/json'))
        return g
    def ver(que,g):
        g.wait_for_timeout(250); caida=g.locator('.falla').count(); m=g.evaluate('window.MALO'); 
        if caida or m or g.fuera or g.err: mal.append(que); print('  FALLA',que,'| caída' if caida else '', m or '', g.fuera[:2], g.err[:1])
    for h in () if PARTE!='enlaces' else ('constructor','toString','__proto__','hasOwnProperty','valueOf','inicio/../x','%3Cimg%20src=x%20onerror=alert(1)%3E','javascript:alert(1)','x'*50000):
        g=nueva(); g.goto(U+'#'+h); ver('enlace #'+h[:30],g); g.context.close()
        g=nueva(); g.goto(U); g.wait_for_timeout(200); g.evaluate('h=>{location.hash=h}',h); ver('cambio a #'+h[:30],g); g.context.close()
    feos=[None,5,'x',[],{},[None],[[None,None]],{'origen':X,'destino':X},{'origen':'__proto__','destino':'constructor'},[{'origen':{'a':1},'destino':[1]}]*500,json.loads('{"__proto__":{"polluted":1}}'),{'casa':'constructor','trabajo':X},{'tema':X,'letra':'1e9','prioridad':{}},'\u0000'*1000]
    for k in () if PARTE!='guardado' else ('viaje','favs','estaciones','recientes','lugares','ajustes'):
        for i,v in enumerate(feos):
            g=nueva(); g.goto(U+'privacidad.html'); g.evaluate('([k,v])=>localStorage.setItem(k,v)',['anden-'+k,json.dumps(v)]); 
            for vista in ('inicio','rutas','perfil'): g.goto(U+'#'+vista); g.reload(); ver(f'guardado {k} {i} en {vista}',g)
            if g.evaluate('({}).polluted'): mal.append('contaminación'); print('  FALLA contaminación',k,i)
            g.context.close()
    listas=['','null','[]','{"avisos":{}}','no es json',{'actualizado':X,'avisos':[{'titulo':X,'texto':X,'linea':X,'fuente':X,'url':'javascript:alert(1)'},{'titulo':'a','url':'https://u:p@malo.test/'},None,5,'x'],'estaciones':[X,{'nombre':X},{'nombre':{'a':1}},None,5],'tramos':[{'linea':'constructor','de':'__proto__','a':X},None,5]},
            {'avisos':[{'titulo':'t'*10**5,'texto':'y'*10**5}]*60,'estaciones':['z'*10**4]*400}]
    for i,l in enumerate(listas if PARTE=='lista' else []):
        g=nueva(l)
        for vista in ('avisos','inicio','rutas','mapa'): g.goto(U+'#'+vista); g.reload(); ver(f'lista {i} en {vista}',g)
        h=g.evaluate("[...document.querySelectorAll('a')].map(a=>a.href).filter(h=>!/^https?:/.test(h))"); 
        if h: mal.append('enlace'); print('  FALLA enlaces',h)
        g.context.close()
    b.close()
print('FALLAS:',mal or 'ninguna'); sys.exit(bool(mal))
