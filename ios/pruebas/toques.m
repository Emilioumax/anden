// Prueba con toques reales en el simulador: secciones, viaje, ubicación, compartir, privacidad y memoria.
// La ejecuta .github/probar_iphone.sh. Deja las capturas en ~/capturas-anden de la Mac.
#import <XCTest/XCTest.h>

@interface Toques : XCTestCase
@end
@implementation Toques { XCUIApplication *app; NSString *tipo; }
- (void)setUp {
    self.continueAfterFailure = NO;
    tipo = UIDevice.currentDevice.userInterfaceIdiom == UIUserInterfaceIdiomPad ? @"iPad" : @"iPhone";
    app = [[XCUIApplication alloc] init];
}
- (void)foto:(NSString *)nombre {
    [NSThread sleepForTimeInterval:1.2];
    NSString *carpeta = [NSProcessInfo.processInfo.environment[@"SIMULATOR_HOST_HOME"] stringByAppendingPathComponent:@"capturas-anden"];
    if (carpeta) [XCUIScreen.mainScreen.screenshot.PNGRepresentation writeToFile:[NSString stringWithFormat:@"%@/%@-%@.png", carpeta, tipo, nombre] atomically:YES];
}
- (XCUIElement *)con:(NSString *)texto {
    return [[app.webViews.firstMatch descendantsMatchingType:XCUIElementTypeAny] matchingPredicate:[NSPredicate predicateWithFormat:@"label CONTAINS[c] %@", texto]].firstMatch;
}
- (XCUIElement *)boton:(NSString *)texto {
    return [app.webViews.firstMatch.buttons matchingPredicate:[NSPredicate predicateWithFormat:@"label CONTAINS[c] %@", texto]].firstMatch;
}
- (void)espera:(XCUIElement *)e que:(NSString *)que { XCTAssertTrue([e waitForExistenceWithTimeout:25], @"No apareció: %@", que); }
- (void)toca:(NSString *)texto { XCUIElement *b = [self boton:texto]; [self espera:b que:texto]; [b tap]; }
- (void)seccion:(NSString *)nombre { XCUIElement *b = app.tabBars.buttons[nombre]; [self espera:b que:nombre]; [b tap]; }
- (void)estacion:(NSString *)campo escribe:(NSString *)letras elige:(NSString *)nombre {
    [self toca:campo];
    XCUIElement *caja = [app.webViews.firstMatch descendantsMatchingType:XCUIElementTypeTextField].firstMatch;
    [self espera:caja que:@"buscador"]; [caja tap]; [caja typeText:letras];
    [self toca:nombre];
}
- (void)testRecorrido {
    [app launch];
    [self espera:[self con:@"¿A dónde vas?"] que:@"pantalla de inicio"];
    XCTAssertEqual(app.tabBars.buttons.count, 5);
    [self seccion:@"Avisos"]; [self espera:[self con:@"no es una app oficial"] que:@"aviso de app no oficial"]; [self foto:@"5-avisos"];
    [self seccion:@"Perfil"]; [self espera:[self con:@"Tus lugares"] que:@"perfil"];
    [self seccion:@"Mapa"]; [self espera:[self boton:@"Buscar estación"] que:@"mapa"]; [self foto:@"6-mapa-completo"];

    // Un viaje completo, escribiendo con el teclado
    [self seccion:@"Rutas"];
    [self estacion:@"Sales de" escribe:@"panti" elige:@"Pantitlán"];
    [self estacion:@"Llegas a" escribe:@"univ" elige:@"Universidad"];
    [self espera:[self con:@"41 min"] que:@"la ruta de 41 minutos"]; [self foto:@"1-rutas"];

    // Hoja nativa de compartir
    [self toca:@"Compartir"];
    XCUIElement *hoja = app.otherElements[@"ActivityListView"];
    [self espera:hoja que:@"hoja de compartir"]; [self foto:@"7-compartir"];
    XCUIElement *cerrar = app.buttons[@"header.closeButton"];
    if (cerrar.exists) [cerrar tap]; else [[app coordinateWithNormalizedOffset:CGVectorMake(.5, .06)] tap];
    XCTAssertTrue([hoja waitForNonExistenceWithTimeout:10], @"La hoja de compartir no se cerró");

    [self seccion:@"Mapa"]; [self espera:[self con:@"Pantitlán a Universidad"] que:@"la ruta en el mapa"]; [self foto:@"2-mapa"];
    [self seccion:@"Inicio"]; [self espera:[self boton:@"Ver rutas"] que:@"inicio"]; [self foto:@"3-inicio"];

    // Ubicación, con el permiso real de iOS
    [self toca:@"Sales de"]; [self toca:@"Estaciones cerca"];
    XCUIElement *permiso = [[XCUIApplication alloc] initWithBundleIdentifier:@"com.apple.springboard"].alerts.firstMatch;
    [self espera:permiso que:@"permiso de ubicación"]; [self foto:@"8-permiso"];
    [[permiso.buttons elementBoundByIndex:1] tap];
    [self espera:[self con:@"en línea recta"] que:@"estaciones cercanas"]; [self espera:[self con:@"Bellas Artes"] que:@"Bellas Artes"]; [self foto:@"4-cerca"];
    [self toca:@"Cerrar"];

    // Aviso de privacidad dentro de la app
    [self seccion:@"Perfil"]; [self toca:@"Aviso de privacidad"]; [self espera:[self con:@"Qué guarda y dónde"] que:@"aviso de privacidad"]; [self foto:@"9-privacidad"]; [self toca:@"Cerrar"];

    // Al cerrar y volver a abrir, recuerda el viaje
    [app terminate]; [app launch];
    [self espera:[self con:@"Universidad"] que:@"el viaje guardado"];
}
@end
