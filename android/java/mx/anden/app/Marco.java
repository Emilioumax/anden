package mx.anden.app;

import android.content.Context;
import android.graphics.Insets;
import android.os.Build;
import android.view.WindowInsets;
import android.widget.FrameLayout;

/** Desde Android 15 la app ocupa toda la pantalla: aquí se dejan libres las barras del sistema, la cámara y el teclado. */
class Marco extends FrameLayout {
    Marco(Context c) { super(c); }

    @Override public WindowInsets onApplyWindowInsets(WindowInsets w) {
        if (Build.VERSION.SDK_INT < 35) return super.onApplyWindowInsets(w); // antes lo hacía el sistema
        Insets i = w.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
        setPadding(i.left, i.top, i.right, i.bottom);
        return WindowInsets.CONSUMED;
    }
}
