// App de iPhone y iPad: la app web incluida, con barra de secciones, accesos rápidos, compartir y ubicación nativos.
// No usa ARC: los pocos objetos que se crean duran lo que dura la app.
#import "apple.h"

static NSString *const SECCIONES[] = {@"inicio", @"mapa", @"rutas", @"avisos", @"perfil"};
static NSString *const TITULOS[] = {@"Inicio", @"Mapa", @"Rutas", @"Avisos", @"Perfil"};
static NSString *const SIMBOLOS[] = {@"house.fill", @"map.fill", @"tram.fill", @"exclamationmark.triangle.fill", @"person.fill"};
enum { AVISOS = 3, CUANTAS = 5 };
static int numero(NSString *s) { for (int i = 0; s && i < CUANTAS; i++) if ([s isEqualToString:SECCIONES[i]]) return i; return -1; }
static BOOL propia(NSURL *url) { return url && [[url scheme] isEqualToString:@"anden"] && [[url host] isEqualToString:@"app"]; }

/** Entrega solo los archivos de la app. Cualquier otra ruta no existe. */
@interface Archivos : NSObject CUMPLE(WKURLSchemeHandler)
@end
@implementation Archivos
- (void)webView:(WKWebView *)v startURLSchemeTask:(id<WKURLSchemeTask>)t {
    NSURL *url = [[t request] URL]; NSString *ruta = [url path], *tipo = nil; NSData *datos = nil;
    NSMutableDictionary *tipos = [C(NSMutableDictionary) dictionary], *cabeceras = [C(NSMutableDictionary) dictionary];
    [tipos setObject:@"text/html; charset=utf-8" forKey:@"/index.html"];
    [tipos setObject:@"text/javascript; charset=utf-8" forKey:@"/app.js"];
    [tipos setObject:@"text/css; charset=utf-8" forKey:@"/app.css"];
    [tipos setObject:@"application/json; charset=utf-8" forKey:@"/cierres.json"];
    [tipos setObject:@"image/webp" forKey:@"/dia.webp"]; [tipos setObject:@"image/webp" forKey:@"/noche.webp"];
    if (propia(url) && ruta) tipo = [tipos objectForKey:ruta];
    if (tipo) datos = [C(NSData) dataWithContentsOfURL:[[[C(NSBundle) mainBundle] resourceURL] URLByAppendingPathComponent:[@"www" stringByAppendingString:ruta]]];
    [cabeceras setObject:(datos ? tipo : @"text/plain") forKey:@"Content-Type"];
    [cabeceras setObject:@"no-store" forKey:@"Cache-Control"];
    [cabeceras setObject:@"nosniff" forKey:@"X-Content-Type-Options"];
    NSHTTPURLResponse *r = [[C(NSHTTPURLResponse) alloc] initWithURL:url statusCode:(datos ? 200 : 404) HTTPVersion:@"HTTP/1.1" headerFields:cabeceras];
    [t didReceiveResponse:r]; [r release];
    [t didReceiveData:(datos ? datos : [C(NSData) data])];
    [t didFinish];
}
- (void)webView:(WKWebView *)v stopURLSchemeTask:(id<WKURLSchemeTask>)t {}
@end

@interface Pantalla : UIViewController CUMPLE(WKNavigationDelegate, WKUIDelegate, CLLocationManagerDelegate, UITabBarDelegate) {
    UIViewController *cuadro; WKWebView *web; UITabBar *barra; CLLocationManager *gps;
    BOOL oscuro, esperando, precisa, sinBarra;
    int caidas, primera;
    CGFloat extra; // lo que la barra de secciones suma al margen de abajo de la página
}
- (void)empezarEn:(NSString *)seccion;
- (void)ir:(NSString *)seccion;
@end
@implementation Pantalla
- (void)empezarEn:(NSString *)seccion { int n = numero(seccion); primera = n < 0 ? 0 : n; }
- (void)ir:(NSString *)seccion {
    if (numero(seccion) >= 0) [web evaluateJavaScript:[C(NSString) stringWithFormat:@"window.andenIr&&andenIr('%@')", seccion] completionHandler:nil];
}
- (void)pintar {
    UIColor *c = oscuro ? [C(UIColor) colorWithRed:12 / 255. green:18 / 255. blue:38 / 255. alpha:1] : [C(UIColor) colorWithRed:1 green:1 blue:1 alpha:1];
    [[self view] setBackgroundColor:c]; [web setBackgroundColor:c]; [[web scrollView] setBackgroundColor:c];
    [barra setOverrideUserInterfaceStyle:(oscuro ? 2 : 1)];
    [barra setTintColor:(oscuro ? [C(UIColor) colorWithRed:169 / 255. green:179 / 255. blue:1 alpha:1] : [C(UIColor) colorWithRed:43 / 255. green:63 / 255. blue:242 / 255. alpha:1])];
    [self setNeedsStatusBarAppearanceUpdate];
}
// Tus viajes y lugares no salen del iPhone: la carpeta donde los guarda la página queda fuera de las copias de iCloud y de la computadora,
// igual que en Android. Se marca en cada arranque porque la marca vive en la carpeta.
- (void)sinCopias {
    NSFileManager *archivos = [C(NSFileManager) defaultManager];
    NSURL *carpeta = [[[archivos URLsForDirectory:5 inDomains:1] lastObject] URLByAppendingPathComponent:@"WebKit"]; // Library/WebKit
    [archivos createDirectoryAtURL:carpeta withIntermediateDirectories:YES attributes:nil error:NULL];
    [carpeta setResourceValue:[C(NSNumber) numberWithBool:YES] forKey:@"NSURLIsExcludedFromBackupKey" error:NULL];
}
- (void)viewDidLoad {
    [super viewDidLoad];
    [self sinCopias];
    WKWebViewConfiguration *config = [C(WKWebViewConfiguration) new];
    [config setURLSchemeHandler:[Archivos new] forURLScheme:@"anden"];
    web = [[C(WKWebView) alloc] initWithFrame:[[self view] bounds] configuration:config];
    [web setNavigationDelegate:self]; [web setUIDelegate:self];
    [web setAllowsBackForwardNavigationGestures:YES]; [web setAllowsLinkPreview:NO];
    [web setOpaque:NO];
    [[web scrollView] setContentInsetAdjustmentBehavior:2]; // nunca: los márgenes se ponen abajo
    [[web scrollView] setBounces:NO];
    // La página va en un controlador propio: así, lo que suma la barra a sus márgenes no cambia los de la barra ni vuelve a acomodar todo.
    cuadro = [C(UIViewController) new];
    [self addChildViewController:cuadro]; [[self view] addSubview:[cuadro view]]; [cuadro didMoveToParentViewController:self];
    [[cuadro view] addSubview:web];

    NSMutableArray *botones = [C(NSMutableArray) array];
    for (int i = 0; i < CUANTAS; i++) {
        UITabBarItem *b = [[C(UITabBarItem) alloc] initWithTitle:TITULOS[i] image:[C(UIImage) systemImageNamed:SIMBOLOS[i]] tag:i];
        [botones addObject:b]; [b release];
    }
    barra = [[C(UITabBar) alloc] initWithFrame:CGRectMake(0, 0, 0, 0)];
    [barra setItems:botones]; [barra setSelectedItem:[botones objectAtIndex:(NSUInteger)primera]]; [barra setDelegate:self];
    [[self view] addSubview:barra];
    [self pintar];
    [web loadRequest:[C(NSURLRequest) requestWithURL:[C(NSURL) URLWithString:[C(NSString) stringWithFormat:@"anden://app/index.html#%@", SECCIONES[primera]]]]];
}
// La página ocupa toda la pantalla. Los márgenes seguros le dicen qué tapan la hora, la cámara y la barra de secciones.
- (void)viewDidLayoutSubviews {
    [super viewDidLayoutSubviews];
    CGRect b = [[self view] bounds]; UIEdgeInsets s = [[self view] safeAreaInsets]; CGFloat alto = 0;
    if (!sinBarra) { alto = [barra sizeThatFits:CGSizeMake(b.size.width, 0)].height; if (alto < 49 + s.bottom) alto = 49 + s.bottom; }
    [barra setHidden:sinBarra];
    if (!sinBarra) [barra setFrame:CGRectMake(0, b.size.height - alto, b.size.width, alto)];
    [[cuadro view] setFrame:b]; [web setFrame:b];
    CGFloat nuevo = alto > s.bottom ? alto - s.bottom : 0;
    if (nuevo != extra) { extra = nuevo; UIEdgeInsets mas = {0, 0, nuevo, 0}; [cuadro setAdditionalSafeAreaInsets:mas]; }
}
- (UIStatusBarStyle)preferredStatusBarStyle { return oscuro ? 1 : 3; }
- (void)tabBar:(UITabBar *)t didSelectItem:(UITabBarItem *)b { NSInteger n = [b tag]; if (n >= 0 && n < CUANTAS) [self ir:SECCIONES[n]]; }

// Órdenes de src/nativo.js. Solo se atienden si vienen de la propia app.
- (void)webView:(WKWebView *)v runJavaScriptTextInputPanelWithPrompt:(NSString *)mensaje defaultText:(NSString *)orden initiatedByFrame:(WKFrameInfo *)marco completionHandler:(void (^)(NSString *))listo {
    BOOL mia = [marco isMainFrame] && propia([[marco request] URL]) && orden && [mensaje isEqualToString:@"anden"];
    listo(mia ? @"" : nil);
    if (!mia) return;
    if ([orden hasPrefix:@"tema:"]) { oscuro = [orden isEqualToString:@"tema:oscuro"]; [self pintar]; }
    else if ([orden hasPrefix:@"seccion:"]) { int n = numero([orden substringFromIndex:8]); if (n >= 0) [barra setSelectedItem:[[barra items] objectAtIndex:(NSUInteger)n]]; }
    else if ([orden hasPrefix:@"avisos:"]) { NSInteger n = [[orden substringFromIndex:7] integerValue]; [(UITabBarItem *)[[barra items] objectAtIndex:AVISOS] setBadgeValue:(n > 0 && n < 100 ? [orden substringFromIndex:7] : nil)]; }
    else if ([orden hasPrefix:@"barra:"]) { sinBarra = [orden isEqualToString:@"barra:no"]; [[self view] setNeedsLayout]; }
    else if ([orden hasPrefix:@"compartir:"]) [self compartir:[orden substringFromIndex:10]];
    else if ([orden hasPrefix:@"ubicar:"]) [self ubicar:[orden isEqualToString:@"ubicar:gps"]];
}
- (void)compartir:(NSString *)texto {
    if ([self presentedViewController] || [texto length] > 4000) return;
    UIActivityViewController *hoja = [[C(UIActivityViewController) alloc] initWithActivityItems:[C(NSArray) arrayWithObject:texto] applicationActivities:nil];
    CGRect b = [[self view] bounds];
    UIPopoverPresentationController *globo = [hoja popoverPresentationController]; // solo existe en iPad, donde es obligatorio decir de dónde sale
    [globo setSourceView:[self view]]; [globo setSourceRect:CGRectMake(b.size.width / 2, b.size.height / 2, 1, 1)];
    [self presentViewController:hoja animated:YES completion:nil];
    [hoja release];
}

// Los enlaces de fuera se abren en Safari: solo https y solo si la persona los tocó.
- (void)webView:(WKWebView *)v decidePolicyForNavigationAction:(WKNavigationAction *)accion decisionHandler:(void (^)(WKNavigationActionPolicy))decidir {
    NSURL *url = [[accion request] URL];
    if (propia(url)) { decidir(1); return; }
    decidir(0);
    if ([[url scheme] isEqualToString:@"https"] && [accion navigationType] == 0)
        [[C(UIApplication) sharedApplication] openURL:url options:[C(NSDictionary) dictionary] completionHandler:nil];
}
- (void)webViewWebContentProcessDidTerminate:(WKWebView *)v { if (++caidas < 4) [web reload]; }

// Ubicación: la página web no puede pedirla dentro de la app, así que se pide aquí y se le entrega.
- (void)entregar:(NSString *)datos {
    if (!esperando) return;
    esperando = NO;
    [web evaluateJavaScript:[C(NSString) stringWithFormat:@"window.andenUbicacion&&andenUbicacion(%@)", datos] completionHandler:nil];
}
- (void)ubicar:(BOOL)gpsPreciso {
    precisa = gpsPreciso; esperando = YES;
    if (!gps) { gps = [C(CLLocationManager) new]; [gps setDelegate:self]; }
    [self seguir];
}
- (void)seguir {
    if (!esperando) return;
    int permiso = [gps authorizationStatus]; // 0 sin preguntar, 1 y 2 negado, 3 y 4 permitido
    if (permiso == 0) { [gps requestWhenInUseAuthorization]; return; }
    if (permiso < 3) { [self entregar:@"1"]; return; }
    [gps setDesiredAccuracy:(precisa ? 10 : 100)];
    [gps requestLocation];
}
- (void)locationManagerDidChangeAuthorization:(CLLocationManager *)m { if (gps && [gps authorizationStatus]) [self seguir]; }
- (void)locationManager:(CLLocationManager *)m didUpdateLocations:(NSArray *)lugares {
    CLLocation *ultimo = [lugares lastObject];
    if (!ultimo) return;
    CLLocationCoordinate2D c = [ultimo coordinate];
    [self entregar:[C(NSString) stringWithFormat:@"0,%.6f,%.6f,%.0f", c.latitude, c.longitude, [ultimo horizontalAccuracy]]];
}
- (void)locationManager:(CLLocationManager *)m didFailWithError:(NSError *)e { [self entregar:([e code] == 1 ? @"1" : @"2")]; }
@end

/** Ventana de la app. Apple exige este ciclo de escenas desde iOS 27. */
@interface Escena : UIResponder CUMPLE(UIWindowSceneDelegate) {
    UIWindow *ventana; Pantalla *pantalla;
}
@end
@implementation Escena
- (UIWindow *)window { return ventana; }
- (void)setWindow:(UIWindow *)v { ventana = v; }
- (void)scene:(UIScene *)e willConnectToSession:(UISceneSession *)s options:(UISceneConnectionOptions *)o {
    if (![e isKindOfClass:[C(UIWindowScene) class]]) return;
    pantalla = [Pantalla new]; [pantalla empezarEn:[[o shortcutItem] type]];
    ventana = [[C(UIWindow) alloc] initWithWindowScene:(UIWindowScene *)e];
    [ventana setRootViewController:pantalla];
    [ventana makeKeyAndVisible];
}
// Accesos rápidos: mantener presionado el icono de la app
- (void)windowScene:(UIWindowScene *)e performActionForShortcutItem:(UIApplicationShortcutItem *)a completionHandler:(void (^)(BOOL))listo { [pantalla ir:[a type]]; listo(YES); }
@end

@interface Delegado : UIResponder CUMPLE(UIApplicationDelegate)
@end
@implementation Delegado
- (BOOL)application:(UIApplication *)a didFinishLaunchingWithOptions:(NSDictionary *)o { return YES; }
@end

#ifndef PRUEBA
int main(int n, char **v) { return UIApplicationMain(n, v, nil, @"Delegado"); }
#endif
