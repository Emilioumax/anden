"""Firmas de la API de Android que usa la app. javac las necesita para compilar; no van dentro del APK."""
API = {
 'android.content.Context': ('class', None, ['public int checkSelfPermission(String p){return 0;}', 'public Object getSystemService(String n){return null;}', 'public android.content.res.AssetManager getAssets(){return null;}', 'public android.content.res.Resources getResources(){return null;}', 'public void startActivity(Intent i){}']),
 'android.content.res.AssetManager': ('class', None, ['public java.io.InputStream open(String n) throws java.io.IOException{return null;}']),
 'android.content.res.Resources': ('class', None, ['public Configuration getConfiguration(){return null;}']),
 'android.content.res.Configuration': ('class', None, ['public int uiMode;']),
 'android.content.Intent': ('class', None, ['public Intent(String a){}', 'public Intent(String a, android.net.Uri u){}', 'public Intent setType(String t){return this;}', 'public Intent addCategory(String c){return this;}', 'public Intent putExtra(String k, String v){return this;}', 'public static Intent createChooser(Intent i, CharSequence t){return i;}']),
 'android.content.ActivityNotFoundException': ('class', 'RuntimeException', []),
 'android.net.Uri': ('abstract class', None, ['public static Uri parse(String s){return null;}', 'public abstract String getScheme();', 'public abstract String getHost();', 'public abstract int getPort();', 'public abstract String getUserInfo();', 'public abstract String getPath();']),
 'android.os.Bundle': ('class', None, []),
 'android.view.View': ('class', None, ['public View(android.content.Context c){}', 'public void setBackgroundColor(int c){}', 'public void setSystemUiVisibility(int v){}', 'public void setPadding(int a, int b, int c, int d){}', 'public WindowInsets onApplyWindowInsets(WindowInsets w){return w;}']),
 'android.view.ViewGroup': ('abstract class', 'View', ['public ViewGroup(android.content.Context c){super(c);}', 'public void addView(View v){}']),
 'android.widget.FrameLayout': ('class', 'android.view.ViewGroup', ['public FrameLayout(android.content.Context c){super(c);}']),
 'android.view.WindowInsets': ('final class', None, ['public static final WindowInsets CONSUMED = null;', 'public android.graphics.Insets getInsets(int t){return null;}', 'public static final class Type { public static int systemBars(){return 0;} public static int displayCutout(){return 0;} public static int ime(){return 0;} }']),
 'android.view.WindowInsetsController': ('interface', None, ['void setSystemBarsAppearance(int a, int m);']),
 'android.graphics.Insets': ('final class', None, ['public final int left = "".length(), top = "".length(), right = "".length(), bottom = "".length();']),
 'android.os.Build': ('class', None, ['public static class VERSION { public static final int SDK_INT = "".length(); }']),
 'android.window.OnBackInvokedCallback': ('interface', None, ['void onBackInvoked();']),
 'android.window.OnBackInvokedDispatcher': ('interface', None, ['void registerOnBackInvokedCallback(int p, OnBackInvokedCallback c);']),
 'android.view.Window': ('abstract class', None, ['public void addFlags(int f){}', 'public abstract void setStatusBarColor(int c);', 'public abstract void setNavigationBarColor(int c);', 'public abstract android.view.View getDecorView();', 'public WindowInsetsController getInsetsController(){return null;}']),
 'android.app.Activity': ('class', 'android.content.Context', ['protected void onCreate(android.os.Bundle b){}', 'public final boolean requestWindowFeature(int f){return true;}', 'public void setContentView(android.view.View v){}', 'public android.view.Window getWindow(){return null;}', 'public final void requestPermissions(String[] p, int c){}', 'public void onRequestPermissionsResult(int c, String[] p, int[] r){}', 'public void onBackPressed(){}', 'protected void onSaveInstanceState(android.os.Bundle b){}', 'protected void onStop(){}', 'protected void onDestroy(){}', 'public void finish(){}', 'public void recreate(){}', 'public final android.window.OnBackInvokedDispatcher getOnBackInvokedDispatcher(){return null;}']),
 'android.webkit.ValueCallback<T>': ('interface', None, ['void onReceiveValue(T v);']),
 'android.webkit.WebSettings': ('abstract class', None, ['public abstract void setJavaScriptEnabled(boolean b);', 'public abstract void setDomStorageEnabled(boolean b);', 'public abstract void setAllowFileAccess(boolean b);', 'public abstract void setAllowContentAccess(boolean b);', 'public abstract void setSaveFormData(boolean b);', 'public abstract void setGeolocationEnabled(boolean b);', 'public abstract void setCacheMode(int m);', 'public abstract void setBlockNetworkLoads(boolean b);']),
 'android.webkit.WebBackForwardList': ('abstract class', None, []),
 'android.webkit.WebView': ('class', 'android.view.View', ['public WebView(android.content.Context c){super(c);}', 'public static void setWebContentsDebuggingEnabled(boolean b){}', 'public WebSettings getSettings(){return null;}', 'public void setWebViewClient(WebViewClient c){}', 'public void setWebChromeClient(WebChromeClient c){}', 'public WebBackForwardList restoreState(android.os.Bundle b){return null;}', 'public WebBackForwardList saveState(android.os.Bundle b){return null;}', 'public void loadUrl(String u){}', 'public void evaluateJavascript(String s, ValueCallback<String> c){}', 'public void destroy(){}']),
 'android.webkit.WebViewClient': ('class', None, ['public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r){return null;}', 'public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r){return false;}', 'public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d){return false;}']),
 'android.webkit.WebChromeClient': ('class', None, ['public boolean onJsPrompt(WebView v, String u, String m, String d, JsPromptResult r){return false;}']),
 'android.webkit.WebResourceRequest': ('interface', None, ['android.net.Uri getUrl();', 'String getMethod();', 'boolean hasGesture();']),
 'android.webkit.WebResourceResponse': ('class', None, ['public WebResourceResponse(String m, String e, java.io.InputStream i){}', 'public WebResourceResponse(String m, String e, int c, String r, java.util.Map<String,String> h, java.io.InputStream i){}']),
 'android.webkit.JsPromptResult': ('class', None, ['public void confirm(String r){}', 'public void cancel(){}']),
 'android.webkit.RenderProcessGoneDetail': ('abstract class', None, []),
 'android.location.Location': ('class', None, ['public double getLatitude(){return 0;}', 'public double getLongitude(){return 0;}', 'public boolean hasAccuracy(){return true;}', 'public float getAccuracy(){return 0;}']),
 'android.location.LocationListener': ('interface', None, ['void onLocationChanged(Location l);', 'void onStatusChanged(String p, int e, android.os.Bundle b);', 'void onProviderEnabled(String p);', 'void onProviderDisabled(String p);']),
 'android.location.LocationManager': ('class', None, ['public boolean isProviderEnabled(String p){return false;}', 'public void requestLocationUpdates(String p, long t, float d, LocationListener l){}', 'public void removeUpdates(LocationListener l){}']),
}
def escribir(carpeta):
    rutas = []
    for nombre, (tipo, base, cuerpo) in API.items():
        paq, clase = nombre.split('<')[0].rsplit('.', 1); gen = nombre[len(paq) + 1:]
        d = carpeta / paq.replace('.', '/'); d.mkdir(parents=True, exist_ok=True); f = d / f'{clase}.java'
        f.write_text(f"package {paq};\npublic {tipo} {gen}{' extends ' + base if base else ''} {{\n" + '\n'.join(cuerpo) + '\n}\n', encoding='utf-8'); rutas.append(str(f))
    return rutas
