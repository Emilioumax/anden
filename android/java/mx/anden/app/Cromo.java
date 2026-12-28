package mx.anden.app;

import android.net.Uri;
import android.webkit.GeolocationPermissions;
import android.webkit.JsPromptResult;
import android.webkit.WebChromeClient;
import android.webkit.WebView;

/** Recibe las órdenes de src/nativo.js y el permiso de ubicación. */
class Cromo extends WebChromeClient {
    final Principal app;
    Cromo(Principal app) { this.app = app; }

    @Override public boolean onJsPrompt(WebView v, String url, String mensaje, String orden, JsPromptResult r) {
        if (url == null || !Principal.propia(Uri.parse(url))) { r.cancel(); return true; }
        if (!"anden".equals(mensaje) || orden == null) return false;
        app.lista = true;
        String respuesta = "";
        if (orden.equals("oscuro")) respuesta = app.noche() ? "1" : "0";
        r.confirm(respuesta);
        if (orden.startsWith("tema:")) app.tema(orden.equals("tema:oscuro"));
        else if (orden.startsWith("compartir:")) app.compartir(orden.substring(10));
        else if (orden.equals("salir")) app.finish();
        return true;
    }

    @Override public void onGeolocationPermissionsShowPrompt(String sitio, GeolocationPermissions.Callback respuesta) {
        if (sitio != null && Principal.propia(Uri.parse(sitio))) app.pedirUbicacion(sitio, respuesta);
        else respuesta.invoke(sitio, false, false);
    }
}
