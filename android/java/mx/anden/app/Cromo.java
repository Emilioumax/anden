package mx.anden.app;

import android.net.Uri;
import android.webkit.JsPromptResult;
import android.webkit.WebChromeClient;
import android.webkit.WebView;

/** Recibe las órdenes de src/nativo.js. */
class Cromo extends WebChromeClient {
    final Principal app;
    Cromo(Principal app) { this.app = app; }

    @Override public boolean onJsPrompt(WebView v, String url, String mensaje, String orden, JsPromptResult r) {
        if (url == null || !Principal.propia(Uri.parse(url))) { r.cancel(); return true; }
        if (!"anden".equals(mensaje) || orden == null) return false;
        app.lista = true;
        String respuesta = "";
        if (orden.equals("oscuro")) respuesta = app.noche() ? "1" : "0";
        else if (orden.equals("margenes")) respuesta = app.margenes;
        r.confirm(respuesta);
        if (orden.startsWith("tema:")) app.tema(orden.equals("tema:oscuro"));
        else if (orden.startsWith("tope:")) app.tope(Integer.parseInt(orden.substring(5), 16));
        else if (orden.startsWith("compartir:")) app.compartir(orden.substring(10));
        else if (orden.startsWith("ubicar:")) app.ubicar();
        else if (orden.equals("salir")) app.finish();
        return true;
    }
}
