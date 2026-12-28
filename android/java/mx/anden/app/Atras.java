package mx.anden.app;

import android.window.OnBackInvokedCallback;

/** Gesto de atrás en Android 13 o posterior. Desde Android 16 ya no se llama a onBackPressed. */
class Atras implements OnBackInvokedCallback {
    final Principal app;
    Atras(Principal app) { this.app = app; }

    static void registrar(Principal app) { app.getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, new Atras(app)); }

    @Override public void onBackInvoked() { app.atras(); }
}
