package mx.anden.app;

import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.webkit.WebView;

/** Pregunta a la vez a todas las fuentes de ubicación del teléfono y entrega la primera respuesta a la página. */
class Ubicador implements LocationListener {
    final Principal app;
    LocationManager sistema;
    boolean activo;
    Ubicador(Principal app) { this.app = app; }

    void pedir() {
        activo = true;
        sistema = (LocationManager) app.getSystemService("location");
        // Con permiso aproximado, Android redondea la posición venga de donde venga
        if (!(escuchar("fused") | escuchar("network") | escuchar("gps"))) responder(2, "0,0,0");
    }

    private boolean escuchar(String fuente) {
        try {
            if (sistema == null || !sistema.isProviderEnabled(fuente)) return false;
            sistema.requestLocationUpdates(fuente, 0, 0, this);
            return true;
        } catch (RuntimeException e) {
            return false; // el teléfono no la tiene, o exige la ubicación precisa
        }
    }

    void negar() { activo = true; responder(1, "0,0,0"); }

    void detener() {
        activo = false;
        if (sistema != null) sistema.removeUpdates(this);
    }

    private void responder(int codigo, String datos) {
        if (!activo) return;
        detener();
        WebView w = app.web;
        if (w != null) w.evaluateJavascript("window.andenUbicacion&&andenUbicacion(" + codigo + "," + datos + ")", null);
    }

    @Override public void onLocationChanged(Location l) {
        if (l != null) responder(0, l.getLatitude() + "," + l.getLongitude() + "," + (l.hasAccuracy() ? String.valueOf(l.getAccuracy()) : "9999"));
    }
    @Override public void onStatusChanged(String fuente, int estado, Bundle datos) { }
    @Override public void onProviderEnabled(String fuente) { }
    @Override public void onProviderDisabled(String fuente) { }
}
