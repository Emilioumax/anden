package mx.anden.app;

import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;

/** Entrega solo los archivos del APK, bloquea todo lo demás y abre los enlaces https en el navegador. */
class Cliente extends WebViewClient {
    final Principal app;
    Cliente(Principal app) { this.app = app; }

    /** Lista cerrada: cualquier otra ruta no existe. */
    static String tipo(String ruta) {
        if ("/index.html".equals(ruta)) return "text/html";
        if ("/app.js".equals(ruta)) return "text/javascript";
        if ("/app.css".equals(ruta)) return "text/css";
        if ("/cierres.json".equals(ruta)) return "application/json";
        if ("/dia.webp".equals(ruta) || "/noche.webp".equals(ruta)) return "image/webp";
        return null;
    }

    /** Aunque algo lograra inyectar código, estas reglas impiden que corra o que se comunique. tests/seguridad.py las comprueba. */
    static HashMap<String, String> cabeceras() {
        HashMap<String, String> h = new HashMap<String, String>();
        h.put("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; font-src data:; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; require-trusted-types-for 'script'; trusted-types 'none'");
        h.put("Permissions-Policy", "geolocation=(self), camera=(), microphone=(), payment=(), usb=(), bluetooth=(), clipboard-read=()");
        h.put("X-Content-Type-Options", "nosniff");
        h.put("Referrer-Policy", "no-referrer");
        h.put("Cache-Control", "no-store");
        return h;
    }

    static WebResourceResponse vacia(int codigo, String motivo) {
        return new WebResourceResponse("text/plain", "utf-8", codigo, motivo, cabeceras(), new ByteArrayInputStream(new byte[0]));
    }

    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest pedido) {
        Uri u = pedido.getUrl();
        if ("data".equals(u.getScheme())) return null; // la tipografía; qué se permite lo decide la política de arriba
        if (!Principal.propia(u) || !"GET".equals(pedido.getMethod())) return vacia(403, "Forbidden");
        String ruta = u.getPath(), tipo = tipo(ruta);
        if (tipo == null) return vacia(404, "Not Found");
        try {
            return new WebResourceResponse(tipo, "utf-8", 200, "OK", cabeceras(), app.getAssets().open("www" + ruta));
        } catch (IOException e) {
            return vacia(404, "Not Found");
        }
    }

    @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest pedido) {
        Uri u = pedido.getUrl();
        if (Principal.propia(u)) return false;
        // Fuera de la app solo salen enlaces https que la persona tocó: nada de intent:, file:, tel: ni aperturas automáticas
        if (!"https".equals(u.getScheme()) || u.getHost() == null || !pedido.hasGesture()) return true;
        try {
            Intent i = new Intent("android.intent.action.VIEW", u);
            i.addCategory("android.intent.category.BROWSABLE");
            app.startActivity(i);
        } catch (ActivityNotFoundException e) {
            return true; // no hay con qué abrirlo
        }
        return true;
    }

    @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail detalle) {
        app.reiniciar();
        return true;
    }
}
