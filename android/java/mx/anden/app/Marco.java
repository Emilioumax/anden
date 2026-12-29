package mx.anden.app;

import android.graphics.Insets;
import android.os.Build;
import android.view.WindowInsets;
import android.widget.FrameLayout;

/** Desde Android 15 la app ocupa toda la pantalla: la página recibe cuánto miden las barras y la cámara, y aquí se deja libre el teclado. */
class Marco extends FrameLayout {
    final Principal app;
    Marco(Principal app) { super(app); this.app = app; }

    @Override public WindowInsets onApplyWindowInsets(WindowInsets w) {
        if (Build.VERSION.SDK_INT < 35) return super.onApplyWindowInsets(w); // antes lo hacía el sistema
        Insets b = w.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
        int teclado = w.getInsets(WindowInsets.Type.ime()).bottom;
        setPadding(0, 0, 0, teclado);
        app.margenes(b.top, b.right, teclado > 0 ? 0 : b.bottom, b.left);
        return WindowInsets.CONSUMED;
    }
}
