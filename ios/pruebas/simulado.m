// Ejecuta la lógica de principal.m con clases simuladas. No reemplaza la prueba en un iPhone: revisa decisiones, no a iOS.
// Uso: bash ios/pruebas/correr.sh carpeta_compilada
#define PRUEBA
#include "../principal.m"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
static char bitacora[8192]; static const char *raiz; static int fallas;
static void anota(const char *f, ...) { va_list a; va_start(a, f); size_t l = strlen(bitacora); vsnprintf(bitacora + l, sizeof bitacora - l, f, a); va_end(a); }
static void ok(const char *que, int si) { printf("  %s %s%s%s\n", si ? "bien " : "FALLA", que, si ? "" : " | ", si ? "" : bitacora); fallas += !si; bitacora[0] = 0; }
static int hay(const char *s) { return strstr(bitacora, s) != NULL; }
#define CLASE(x) object_getClassName(x)

@implementation NSObject
+ (id)alloc { return class_createInstance(self, 0); } + (id)new { return [[self alloc] init]; } + (Class)class { return self; } + (void)initialize {}
- (id)init { return self; } - (id)retain { return self; } - (void)release {} - (id)autorelease { return self; }
- (BOOL)isKindOfClass:(Class)c { for (Class k = object_getClass(self); k; k = class_getSuperclass(k)) if (k == c) return YES; return NO; }
@end
// NSString: d[0] apunta al texto, igual que en las cadenas que crea el compilador
static id cad(const char *s) { NSString *x = [C(NSString) alloc]; x->d[0] = strdup(s); return x; }
static const char *txt(id s) { return s ? (const char *)((NSObject *)s)->d[0] : "(nil)"; }
@implementation NSString
- (BOOL)isEqualToString:(NSString *)s { return s && !strcmp(txt(self), txt(s)); } - (BOOL)hasPrefix:(NSString *)s { return !strncmp(txt(self), txt(s), strlen(txt(s))); }
- (NSString *)substringFromIndex:(NSUInteger)i { return cad(txt(self) + i); } - (NSUInteger)length { return strlen(txt(self)); } - (NSInteger)integerValue { return atol(txt(self)); }
- (NSString *)stringByAppendingString:(NSString *)s { char b[9000]; snprintf(b, sizeof b, "%s%s", txt(self), txt(s)); return cad(b); }
+ (id)stringWithFormat:(NSString *)f, ... { char b[9000] = ""; const char *p = txt(f); va_list a; va_start(a, f);
    while (*p) { size_t l = strlen(b);
        if (!strncmp(p, "%@", 2)) { strcat(b, txt(va_arg(a, id))); p += 2; }
        else if (!strncmp(p, "%.6f", 4)) { snprintf(b + l, sizeof b - l, "%.6f", va_arg(a, double)); p += 4; }
        else if (!strncmp(p, "%.0f", 4)) { snprintf(b + l, sizeof b - l, "%.0f", va_arg(a, double)); p += 4; }
        else { b[l] = *p++; b[l + 1] = 0; } }
    va_end(a); return cad(b); }
@end
@implementation NSURL // s: dirección completa; d: esquema, sitio y ruta
+ (id)URLWithString:(NSString *)t { NSURL *u = [self alloc]; strncpy(u->s, txt(t), 699); const char *p = strchr(u->s, ':'); if (!p) return nil;
    u->d[0] = strndup(u->s, p - u->s); p++; if (!strncmp(p, "//", 2)) { p += 2; size_t l = strcspn(p, "/"); u->d[1] = strndup(p, l); p += l; } char *r = strdup(p); r[strcspn(r, "?#")] = 0; u->d[2] = r; return u; }
- (NSString *)scheme { return cad(d[0]); } - (NSString *)host { return d[1] && *(char *)d[1] ? cad(d[1]) : nil; } - (NSString *)path { return cad(d[2]); }
- (NSURL *)URLByAppendingPathComponent:(NSString *)x { char b[900]; snprintf(b, sizeof b, "%s/%s", s, txt(x)); return [C(NSURL) URLWithString:cad(b)]; }
- (BOOL)setResourceValue:(id)v forKey:(NSString *)k error:(id *)e { anota("marca=%s:%s=%g ", (char *)d[2], txt(k), ((NSObject *)v)->n[0]); return YES; }
@end
@implementation NSNumber + (id)numberWithBool:(BOOL)b { NSNumber *x = [self new]; x->n[0] = b; return x; } @end
@implementation NSDictionary + (id)dictionary { NSObject *o = [self new]; o->d[0] = calloc(40, sizeof(id)); return o; } - (id)objectForKey:(id)q { id *t = d[0]; for (int i = 0; i < n[0]; i++) if ([t[2 * i] isEqualToString:q]) return t[2 * i + 1]; return nil; } @end
@implementation NSMutableDictionary - (void)setObject:(id)o forKey:(id)q { if (!o || !q) { ok("diccionario con nil", 0); abort(); } id *t = d[0]; int i = n[0]++; t[2 * i] = q; t[2 * i + 1] = o; } @end
@implementation NSArray + (id)arrayWithObject:(id)x { NSArray *a = [self new]; a->d[0] = calloc(20, sizeof(id)); ((id *)a->d[0])[0] = x; a->n[0] = 1; return a; } - (id)lastObject { return n[0] ? ((id *)d[0])[(int)n[0] - 1] : nil; }
- (id)objectAtIndex:(NSUInteger)i { if (i >= n[0]) { ok("índice fuera del arreglo", 0); abort(); } return ((id *)d[0])[i]; } @end
@implementation NSMutableArray + (id)array { NSArray *a = [self new]; a->d[0] = calloc(20, sizeof(id)); return a; } - (void)addObject:(id)o { ((id *)d[0])[(int)n[0]++] = o; } @end
@implementation NSData + (id)data { return [self new]; } + (id)dataWithContentsOfURL:(NSURL *)u { FILE *f = fopen(u->d[2], "rb"); if (!f) return nil; NSData *x = [self new]; fseek(f, 0, SEEK_END); x->n[0] = ftell(f); fclose(f); return x; } @end
@implementation NSFileManager + (NSFileManager *)defaultManager { return [self new]; } - (NSArray *)URLsForDirectory:(NSUInteger)x inDomains:(NSUInteger)m { return [C(NSArray) arrayWithObject:[C(NSURL) URLWithString:cad(x == 5 && m == 1 ? "file:///casa/Library" : "file:///otra")]]; } - (BOOL)createDirectoryAtURL:(NSURL *)u withIntermediateDirectories:(BOOL)i attributes:(id)a error:(id *)e { anota("carpeta=%s ", (char *)u->d[2]); return YES; } @end
@implementation NSBundle + (NSBundle *)mainBundle { return [self new]; } - (NSURL *)resourceURL { char b[600]; snprintf(b, sizeof b, "file://%s", raiz); return [C(NSURL) URLWithString:cad(b)]; } @end
@implementation NSURLRequest + (id)requestWithURL:(NSURL *)x { NSURLRequest *r = [self new]; r->d[0] = x; return r; } - (NSURL *)URL { return d[0]; } @end
@implementation NSHTTPURLResponse - (id)initWithURL:(NSURL *)u statusCode:(NSInteger)x HTTPVersion:(NSString *)v headerFields:(NSDictionary *)h { n[0] = x; d[0] = h; return self; } @end
@implementation NSError - (NSInteger)code { return n[0]; } @end
@implementation UIResponder @end
@implementation UIColor + (UIColor *)colorWithRed:(CGFloat)x green:(CGFloat)g blue:(CGFloat)b alpha:(CGFloat)a { UIColor *c = [self new]; c->n[0] = x; return c; } @end
@implementation UIImage + (UIImage *)systemImageNamed:(NSString *)x { UIImage *i = [self new]; i->d[0] = strdup(txt(x)); return i; } @end
// Como en iOS: el margen que suma un controlador llega a su vista y a todo lo que tiene dentro (d[4]: vista de arriba; n[4]: margen sumado)
static CGRect PANTALLA = {{0, 0}, {390, 844}};
@implementation UIView - (id)initWithFrame:(CGRect)x { return self; } - (CGRect)bounds { return PANTALLA; } - (void)setFrame:(CGRect)x { anota("%s=%g,%g,%g,%g ", CLASE(self), x.origin.x, x.origin.y, x.size.width, x.size.height); }
- (void)addSubview:(UIView *)v { v->d[4] = self; anota("agrega=%s ", CLASE(v)); } - (UIEdgeInsets)safeAreaInsets { CGFloat a = 34; for (NSObject *x = self; x; x = x->d[4]) a += x->n[4]; return (UIEdgeInsets){47, 3, a, 5}; } - (void)setBackgroundColor:(UIColor *)c { anota("fondo=%.2f ", c->n[0]); } - (void)setOpaque:(BOOL)o {}
- (void)setHidden:(BOOL)h { anota("oculta=%d ", h); } - (void)setNeedsLayout { anota("reacomoda "); } - (CGSize)sizeThatFits:(CGSize)s { return CGSizeMake(s.width, 49); } - (void)setTintColor:(UIColor *)c {} - (void)setOverrideUserInterfaceStyle:(NSInteger)e { anota("estilo=%ld ", e); } @end
@implementation UIScrollView - (void)setContentInsetAdjustmentBehavior:(NSInteger)b { anota("ajuste=%ld ", b); } - (void)setBounces:(BOOL)b {} @end
@implementation UITabBarItem - (id)initWithTitle:(NSString *)t image:(UIImage *)i tag:(NSInteger)x { d[0] = strdup(txt(t)); n[0] = x; anota("boton=%s/%s ", txt(t), txt(i)); return self; } - (NSInteger)tag { return n[0]; } - (void)setBadgeValue:(NSString *)v { anota("contador %s=%s ", (char *)d[0], txt(v)); } @end
static id delegado_barra;
@implementation UITabBar - (CGSize)sizeThatFits:(CGSize)s { return CGSizeMake(s.width, 49 + [self safeAreaInsets].bottom); } - (void)setItems:(NSArray *)b { d[0] = b; } - (NSArray *)items { return d[0]; } - (void)setSelectedItem:(UITabBarItem *)b { anota("elegida=%s ", txt(b)); } - (void)setDelegate:(id)x { delegado_barra = x; } @end
static id texto_compartido; static int ipad;
@implementation UIPopoverPresentationController - (void)setSourceView:(UIView *)v { anota("globo "); } - (void)setSourceRect:(CGRect)r { anota("en=%g,%g ", r.origin.x, r.origin.y); } @end
@implementation UIViewController - (UIView *)view { if (!d[5]) d[5] = [C(UIView) new]; return d[5]; } - (void)viewDidLoad {} - (void)viewDidLayoutSubviews {} - (void)addChildViewController:(UIViewController *)c {} - (void)didMoveToParentViewController:(UIViewController *)c {} - (void)setAdditionalSafeAreaInsets:(UIEdgeInsets)m { ((NSObject *)[self view])->n[4] = m.bottom; anota("margen=%g ", m.bottom); } - (NSInteger)preferredStatusBarStyle { return 0; } - (void)setNeedsStatusBarAppearanceUpdate {} - (UIViewController *)presentedViewController { return nil; }
- (void)presentViewController:(UIViewController *)c animated:(BOOL)a completion:(void (^)(void))h { anota("presenta=%s ", CLASE(c)); } - (UIPopoverPresentationController *)popoverPresentationController { return ipad ? [C(UIPopoverPresentationController) new] : nil; } @end
@implementation UIActivityViewController - (id)initWithActivityItems:(NSArray *)a applicationActivities:(NSArray *)b { texto_compartido = [a lastObject]; return self; } @end
@implementation UIScene @end
@implementation UIWindowScene @end
@implementation UISceneSession @end
@implementation UIApplicationShortcutItem - (NSString *)type { return d[0]; } @end
@implementation UISceneConnectionOptions - (UIApplicationShortcutItem *)shortcutItem { return d[0]; } @end
@implementation UIWindow - (id)initWithWindowScene:(UIWindowScene *)e { anota("escena=%s ", CLASE(e)); return self; } - (void)setRootViewController:(UIViewController *)c { anota("raiz=%s ", CLASE(c)); [c viewDidLoad]; } - (void)makeKeyAndVisible { anota("visible "); } @end
@implementation UIApplication + (UIApplication *)sharedApplication { return [self new]; } - (void)openURL:(NSURL *)u options:(NSDictionary *)o completionHandler:(void (^)(BOOL))h { anota("safari=%s ", u->s); } @end
static id entrega;
@implementation WKWebViewConfiguration - (void)setURLSchemeHandler:(id)x forURLScheme:(NSString *)s { d[0] = x; anota("esquema=%s ", txt(s)); } @end
@implementation WKWebView - (id)initWithFrame:(CGRect)x configuration:(WKWebViewConfiguration *)c { entrega = c->d[0]; return self; } - (void)setNavigationDelegate:(id)d {} - (void)setUIDelegate:(id)d {} - (void)setAllowsBackForwardNavigationGestures:(BOOL)s {} - (void)setAllowsLinkPreview:(BOOL)s {}
- (UIScrollView *)scrollView { if (!d[0]) d[0] = [C(UIScrollView) new]; return d[0]; } - (id)loadRequest:(NSURLRequest *)r { anota("carga=%s ", [r URL]->s); return nil; } - (id)reload { anota("recarga "); return nil; } - (void)evaluateJavaScript:(NSString *)s completionHandler:(void (^)(id, NSError *))h { anota("js=%s ", txt(s)); } @end
@implementation WKNavigationAction - (NSURLRequest *)request { return d[0]; } - (NSInteger)navigationType { return n[0]; } @end
@implementation WKFrameInfo - (NSURLRequest *)request { return d[0]; } - (BOOL)isMainFrame { return n[0]; } @end
static int permiso;
@implementation CLLocation - (CLLocationCoordinate2D)coordinate { return (CLLocationCoordinate2D){19.4352, -99.141345678}; } - (double)horizontalAccuracy { return 65.4; } @end
@implementation CLLocationManager - (void)setDelegate:(id)d {} - (int)authorizationStatus { return permiso; } - (void)requestWhenInUseAuthorization { anota("pregunta "); } - (void)setDesiredAccuracy:(double)m { anota("precision=%g ", m); } - (void)requestLocation { anota("pide "); } @end
@interface Tarea : NSObject @end
@implementation Tarea - (NSURLRequest *)request { return d[0]; } - (void)didReceiveResponse:(NSHTTPURLResponse *)x { anota("%g %s ", x->n[0], txt([(NSDictionary *)x->d[0] objectForKey:@"Content-Type"])); } - (void)didReceiveData:(NSData *)x { anota("bytes=%g ", x->n[0]); } - (void)didFinish { anota("fin "); } @end

static id pedido(const char *u) { return [C(NSURLRequest) requestWithURL:[C(NSURL) URLWithString:cad(u)]]; }
static void pide(const char *u) { Tarea *t = [Tarea new]; t->d[0] = pedido(u); [entrega webView:nil startURLSchemeTask:(id)t]; }
static void navega(Pantalla *p, const char *u, int tipo) { WKNavigationAction *a = [C(WKNavigationAction) new]; a->d[0] = pedido(u); a->n[0] = tipo; [p webView:nil decidePolicyForNavigationAction:a decisionHandler:^(WKNavigationActionPolicy d) { anota("decide=%ld ", d); }]; }
static void orden(Pantalla *p, const char *desde, int principal, const char *m, const char *o) { WKFrameInfo *a = [C(WKFrameInfo) new]; a->d[0] = pedido(desde); a->n[0] = principal;
    [p webView:nil runJavaScriptTextInputPanelWithPrompt:cad(m) defaultText:(o ? cad(o) : nil) initiatedByFrame:a completionHandler:^(NSString *s) { anota("responde=%s ", txt(s)); }]; }
static Escena *abre(const char *acceso) { UISceneConnectionOptions *o = [C(UISceneConnectionOptions) new]; if (acceso) { UIApplicationShortcutItem *i = [C(UIApplicationShortcutItem) new]; i->d[0] = cad(acceso); o->d[0] = i; }
    Escena *e = [Escena new]; [e scene:[C(UIWindowScene) new] willConnectToSession:[C(UISceneSession) new] options:o]; return e; }

int main(int n, char **v) {
    raiz = v[1]; const char *yo = "anden://app/index.html";
    printf("Arranque\n"); ok("arranca", [[Delegado new] application:nil didFinishLaunchingWithOptions:nil]);
    Escena *e = abre(NULL); Pantalla *p = delegado_barra;
    int bien = hay("raiz=Pantalla") && hay("escena=UIWindowScene") && hay("esquema=anden") && hay("ajuste=2") && hay("carga=anden://app/index.html#inicio") && hay("visible"); char copia[8192]; strcpy(copia, bitacora);
    int fuera = strstr(copia, "marca=/casa/Library/WebKit:NSURLIsExcludedFromBackupKey=1") && strstr(copia, "marca=") < strstr(copia, "carga=");
    ok("abre la app incluida en una escena", bien); ok("lo guardado queda fuera de las copias, desde antes de cargar", fuera); strcpy(bitacora, copia);
    ok("barra nativa con las cinco secciones", hay("boton=Inicio/house.fill boton=Mapa/map.fill boton=Rutas/tram.fill boton=Avisos/exclamationmark.triangle.fill boton=Perfil/person.fill") && hay("elegida=Inicio"));
    [p viewDidLayoutSubviews]; ok("la página ocupa toda la pantalla y sabe cuánto tapa la barra", hay("UITabBar=0,761,390,83") && hay("WKWebView=0,0,390,844") && hay("oculta=0") && hay("margen=49")); for (int k = 0; k < 9; k++) { [p viewDidLayoutSubviews]; if (k < 8) { if (hay("margen")) break; bitacora[0] = 0; } } ok("al reacomodar varias veces nada cambia", hay("UITabBar=0,761,390,83") && !hay("margen"));
    Escena *otra = [Escena new]; [otra scene:[C(UIScene) new] willConnectToSession:nil options:nil]; ok("ignora escenas de otro tipo", ![otra window] && !hay("raiz"));
    printf("Accesos rápidos\n"); abre("mapa"); ok("al abrir desde el icono", hay("carga=anden://app/index.html#mapa") && hay("elegida=Mapa")); abre("borrar"); ok("un acceso desconocido va a Inicio", hay("#inicio"));
    UIApplicationShortcutItem *i = [C(UIApplicationShortcutItem) new]; i->d[0] = cad("rutas"); [e windowScene:nil performActionForShortcutItem:i completionHandler:^(BOOL s) { anota("listo=%d ", s); }]; ok("con la app ya abierta", hay("andenIr('rutas')") && hay("listo=1"));
    i->d[0] = cad("x');alert('"); [e windowScene:nil performActionForShortcutItem:i completionHandler:^(BOOL s) {}]; ok("no acepta texto ajeno", !hay("js="));
    printf("Archivos\n");
    pide("anden://app/index.html"); ok("página", hay("200 text/html") && !hay("bytes=0 ") && hay("fin")); pide("anden://app/app.js"); ok("programa", hay("200 text/javascript") && !hay("bytes=0 ")); pide("anden://app/app.css"); ok("estilos", hay("200 text/css") && !hay("bytes=0 ")); pide("anden://app/cierres.json?x=1"); ok("cierres", hay("200 application/json") && !hay("bytes=0 ")); pide("anden://app/dia.webp"); ok("imagen de día", hay("200 image/webp") && !hay("bytes=0 ")); pide("anden://app/noche.webp"); ok("imagen de noche", hay("200 image/webp") && !hay("bytes=0 "));
    const char *malas[] = {"anden://app/../Info.plist", "anden://app/embedded.mobileprovision", "anden://otra/app.js", "anden://app/", "anden:app.js"};
    for (int k = 0; k < 5; k++) { char q[120]; snprintf(q, sizeof q, "niega %s", malas[k]); pide(malas[k]); ok(q, hay("404 text/plain") && hay("bytes=0 ") && hay("fin")); }
    printf("Enlaces\n");
    navega(p, "anden://app/index.html#mapa", -1); ok("los propios pasan", hay("decide=1") && !hay("safari")); navega(p, "https://www.metro.cdmx.gob.mx/", 0); ok("https tocado abre Safari", hay("decide=0") && hay("safari=https://www.metro.cdmx.gob.mx/")); navega(p, "https://malo.test/", -1); ok("https automático no sale", hay("decide=0") && !hay("safari"));
    const char *raros[] = {"http://a.test/", "tel:5555", "javascript:x", "file:///etc/passwd", "itms-apps://x"};
    for (int k = 0; k < 5; k++) { char q[120]; snprintf(q, sizeof q, "bloquea %s", raros[k]); navega(p, raros[k], 0); ok(q, hay("decide=0") && !hay("safari")); }
    printf("Barra\n");
    UITabBarItem *b = [[C(UITabBarItem) alloc] initWithTitle:@"Mapa" image:nil tag:1]; bitacora[0] = 0; [p tabBar:nil didSelectItem:b]; ok("tocar una sección la abre", hay("andenIr('mapa')")); b->n[0] = 9; [p tabBar:nil didSelectItem:b]; ok("un botón inexistente no hace nada", !hay("js="));
    orden(p, yo, 1, "anden", "seccion:avisos"); ok("sigue a la app", hay("elegida=Avisos")); orden(p, yo, 1, "anden", "seccion:nada"); ok("sección desconocida", !hay("elegida"));
    orden(p, yo, 1, "anden", "avisos:3"); ok("contador de avisos", hay("contador Avisos=3")); orden(p, yo, 1, "anden", "avisos:0"); ok("sin avisos no hay contador", hay("contador Avisos=(nil)")); orden(p, yo, 1, "anden", "avisos:hola"); ok("contador inválido", hay("contador Avisos=(nil)"));
    orden(p, yo, 1, "anden", "barra:no"); [p viewDidLayoutSubviews]; ok("se oculta al buscar", hay("reacomoda") && hay("oculta=1") && hay("margen=0")); orden(p, yo, 1, "anden", "barra:si"); [p viewDidLayoutSubviews]; ok("y regresa", hay("oculta=0") && hay("margen=49"));
    printf("Órdenes\n");
    orden(p, yo, 1, "anden", "tema:oscuro"); ok("tema oscuro", hay("responde= ") && hay("fondo=0.05") && hay("estilo=2") && [p preferredStatusBarStyle] == 1); orden(p, yo, 1, "anden", "tema:claro"); ok("tema claro", hay("fondo=1.00") && hay("estilo=1") && [p preferredStatusBarStyle] == 3);
    orden(p, yo, 1, "anden", "compartir:Hola: Zócalo"); ok("compartir en iPhone", hay("presenta=UIActivityViewController") && !hay("globo") && !strcmp(txt(texto_compartido), "Hola: Zócalo")); ipad = 1; orden(p, yo, 1, "anden", "compartir:x"); ok("compartir en iPad", hay("globo en=195,422")); ipad = 0;
    char *largo = calloc(1, 5001); memset(largo, 'a', 5000); memcpy(largo, "compartir:", 10); orden(p, yo, 1, "anden", largo); ok("texto enorme se ignora", !hay("presenta"));
    orden(p, "https://malo.test/", 1, "anden", "compartir:x"); ok("otro sitio no manda", hay("responde=(nil)") && !hay("presenta")); orden(p, yo, 0, "anden", "compartir:x"); ok("un marco interno no manda", !hay("presenta")); orden(p, yo, 1, "otra", "compartir:x"); ok("otra pregunta se cancela", !hay("presenta")); orden(p, yo, 1, "anden", NULL); ok("orden vacía", hay("responde=(nil)"));
    printf("Ubicación\n"); id lugares = [C(NSArray) arrayWithObject:[C(CLLocation) new]];
    permiso = 0; orden(p, yo, 1, "anden", "ubicar:red"); ok("pregunta la primera vez", hay("pregunta") && !hay("pide ")); permiso = 4; [p locationManagerDidChangeAuthorization:nil]; ok("al aceptar, busca", hay("precision=100 pide"));
    [p locationManager:nil didUpdateLocations:lugares]; ok("entrega la ubicación y su error", hay("andenUbicacion(0,19.435200,-99.141346,65)")); [p locationManager:nil didUpdateLocations:lugares]; ok("solo la entrega una vez", !hay("js="));
    orden(p, yo, 1, "anden", "ubicar:gps"); ok("con GPS pide más precisión", hay("precision=10 pide")); NSError *f = [C(NSError) new]; [p locationManager:nil didFailWithError:f]; ok("sin señal avisa", hay("andenUbicacion(2)")); permiso = 2; orden(p, yo, 1, "anden", "ubicar:red"); ok("sin permiso avisa", hay("andenUbicacion(1)") && !hay("pide "));
    printf("Recuperación\n"); for (int k = 0; k < 6; k++) [p webViewWebContentProcessDidTerminate:nil]; int c = 0; for (char *q = bitacora; (q = strstr(q, "recarga")); q++) c++; ok("si el motor web se cae, recarga sin ciclo infinito", c == 3);
    printf("\nFALLAS: %d\n", fallas); return fallas != 0;
}
