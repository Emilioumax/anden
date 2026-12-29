package mx.anden.app;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.webkit.WebSettings;
import android.webkit.WebView;

/** Única pantalla: muestra la app web que viene dentro del APK. */
public class Principal extends Activity {
    static final String SERVIDOR = "appassets.androidplatform.net"; // dominio reservado por Google para archivos locales
    static int caidas;
    WebView web;
    Marco marco;
    boolean lista; // la página ya respondió
    String margenes = "0,0,0,0"; // arriba, derecha, abajo e izquierda, en pixeles
    final Ubicador ubicador = new Ubicador(this);

    @Override protected void onCreate(Bundle estado) {
        super.onCreate(estado);
        requestWindowFeature(1); // sin título
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSaveFormData(false);
        s.setGeolocationEnabled(false); // la ubicación la pide Ubicador, no la página
        s.setCacheMode(2); // sin caché: todo viene en el APK
        s.setBlockNetworkLoads(true); // además, la app no tiene permiso de internet
        WebView.setWebContentsDebuggingEnabled(false);
        web.setBackgroundColor(0xFF2B3FF2);
        web.setWebViewClient(new Cliente(this));
        web.setWebChromeClient(new Cromo(this));
        marco = new Marco(this);
        marco.setBackgroundColor(0xFF2B3FF2);
        marco.addView(web);
        setContentView(marco);
        if (Build.VERSION.SDK_INT >= 33) Atras.registrar(this);
        if (estado == null || web.restoreState(estado) == null) web.loadUrl("https://" + SERVIDOR + "/index.html");
    }

    /** Solo la página que viene en el APK puede usar funciones del celular. */
    static boolean propia(Uri u) {
        return u != null && "https".equals(u.getScheme()) && SERVIDOR.equals(u.getHost()) && u.getPort() == -1 && u.getUserInfo() == null;
    }

    /** El motor web se cerró: se crea otro. Si se repite, la app se cierra en vez de quedarse en un ciclo. */
    void reiniciar() {
        int n = caidas;
        n++;
        caidas = n;
        WebView vieja = web;
        web = null;
        lista = false;
        setContentView(new View(this));
        if (vieja != null) vieja.destroy();
        if (n > 2) finish();
        else recreate();
    }

    void tema(boolean oscuro) {
        int color = oscuro ? 0xFF0C1226 : 0xFFFFFFFF;
        Window v = getWindow();
        v.addFlags(0x80000000); // la app pinta las barras del sistema
        if (Build.VERSION.SDK_INT >= 35) { // las barras son transparentes: se ve el fondo del marco
            v.getInsetsController().setSystemBarsAppearance(oscuro ? 0 : 24, 24); // iconos oscuros sobre fondo claro
        } else {
            v.setStatusBarColor(color);
            v.getDecorView().setSystemUiVisibility(oscuro ? 0 : 0x2000);
            v.setNavigationBarColor(oscuro ? color : 0xFF10182F);
        }
        if (marco != null) marco.setBackgroundColor(color);
        if (web != null) web.setBackgroundColor(color);
    }

    /** Antes de Android 15 la barra de estado no es transparente: se pinta del color de lo que queda debajo. */
    void tope(int color) {
        if (Build.VERSION.SDK_INT < 35) getWindow().setStatusBarColor(0xFF000000 | color);
    }

    void margenes(int arriba, int derecha, int abajo, int izquierda) {
        String m = arriba + "," + derecha + "," + abajo + "," + izquierda;
        if (m.equals(margenes)) return;
        margenes = m;
        if (web != null) web.evaluateJavascript("window.andenMargenes&&andenMargenes(" + m + ")", null);
    }

    boolean noche() { return (getResources().getConfiguration().uiMode & 0x30) == 0x20; }

    void compartir(String texto) {
        Intent i = new Intent("android.intent.action.SEND");
        i.setType("text/plain");
        i.putExtra("android.intent.extra.TEXT", texto.length() > 4000 ? texto.substring(0, 4000) : texto);
        startActivity(Intent.createChooser(i, null));
    }

    void ubicar() {
        if (checkSelfPermission("android.permission.ACCESS_COARSE_LOCATION") == 0) ubicador.pedir();
        // La versión de Google Play solo declara la aproximada: ahí el sistema niega la otra sin preguntar
        else requestPermissions(new String[] {"android.permission.ACCESS_COARSE_LOCATION", "android.permission.ACCESS_FINE_LOCATION"}, 7);
    }

    @Override public void onRequestPermissionsResult(int codigo, String[] permisos, int[] respuestas) {
        if (codigo != 7) return;
        boolean si = false;
        for (int i = 0; i < respuestas.length; i++) if (respuestas[i] == 0) si = true;
        if (si) ubicador.pedir();
        else ubicador.negar();
    }

    @Override protected void onStop() { // fuera de la app no se usa la ubicación
        ubicador.detener();
        super.onStop();
    }

    void atras() {
        if (lista && web != null) web.evaluateJavascript("window.andenAtras&&andenAtras()", null);
        else finish();
    }

    @Override public void onBackPressed() { atras(); } // hasta Android 12

    @Override protected void onSaveInstanceState(Bundle estado) {
        super.onSaveInstanceState(estado);
        if (web != null) web.saveState(estado);
    }

    @Override protected void onDestroy() {
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
