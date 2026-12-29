// En una Mac se usan las bibliotecas de Apple. Sin Mac, este archivo declara a mano lo mínimo que usa principal.m,
// y las clases se piden por nombre al arrancar con C(), sin depender de en qué biblioteca vive cada una.
#pragma once
#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>
#import <CoreLocation/CoreLocation.h>
#define C(n) n
#define CUMPLE(...) <__VA_ARGS__>
#else
typedef signed long NSInteger; typedef unsigned long NSUInteger; typedef double CGFloat;
#ifdef __APPLE__
typedef _Bool BOOL; typedef struct objc_class *Class; typedef struct objc_object { Class isa; } *id; typedef struct objc_selector *SEL;
#define YES ((BOOL)1)
#define NO ((BOOL)0)
#define nil ((id)0)
extern id objc_getClass(const char *);
#else
#include <objc/objc.h>
#include <objc/runtime.h>
#undef nil
#define nil ((id)0)
#endif
#ifndef NULL
#define NULL ((void *)0)
#endif
#define C(n) ((Class)objc_getClass(#n))
#define CUMPLE(...)
typedef struct { CGFloat x, y; } CGPoint; typedef struct { CGFloat width, height; } CGSize; typedef struct { CGPoint origin; CGSize size; } CGRect;
typedef struct { CGFloat top, left, bottom, right; } UIEdgeInsets;
typedef struct { double latitude, longitude; } CLLocationCoordinate2D;
static inline CGRect CGRectMake(CGFloat x, CGFloat y, CGFloat w, CGFloat h) { CGRect r = {{x, y}, {w, h}}; return r; }
static inline CGSize CGSizeMake(CGFloat w, CGFloat h) { CGSize s = {w, h}; return s; }
#ifdef __APPLE__
__attribute__((objc_root_class)) @interface NSObject { Class isa; }
#else
@interface NSObject { @public Class isa; void *d[6]; double n[6]; char s[700]; } // espacio para las clases simuladas
#endif
+ (id)alloc; + (id)new; + (Class)class; - (id)init; - (id)retain; - (void)release; - (id)autorelease; - (BOOL)isKindOfClass:(Class)c;
@end
// Foundation
@interface NSString : NSObject + (id)stringWithFormat:(NSString *)f, ...; - (BOOL)isEqualToString:(NSString *)s; - (BOOL)hasPrefix:(NSString *)s; - (NSString *)substringFromIndex:(NSUInteger)i; - (NSUInteger)length; - (NSString *)stringByAppendingString:(NSString *)s; - (NSInteger)integerValue; @end
@interface NSURL : NSObject + (id)URLWithString:(NSString *)s; - (NSString *)scheme; - (NSString *)host; - (NSString *)path; - (NSURL *)URLByAppendingPathComponent:(NSString *)s; - (BOOL)setResourceValue:(id)v forKey:(NSString *)k error:(id *)e; @end
@interface NSNumber : NSObject + (id)numberWithBool:(BOOL)b; @end
@interface NSDictionary : NSObject + (id)dictionary; - (id)objectForKey:(id)k; @end
@interface NSMutableDictionary : NSDictionary - (void)setObject:(id)o forKey:(id)k; @end
@interface NSArray : NSObject + (id)arrayWithObject:(id)o; - (id)lastObject; - (id)objectAtIndex:(NSUInteger)i; @end
@interface NSMutableArray : NSArray + (id)array; - (void)addObject:(id)o; @end
@interface NSFileManager : NSObject + (NSFileManager *)defaultManager; - (NSArray *)URLsForDirectory:(NSUInteger)d inDomains:(NSUInteger)m; - (BOOL)createDirectoryAtURL:(NSURL *)u withIntermediateDirectories:(BOOL)i attributes:(id)a error:(id *)e; @end
@interface NSData : NSObject + (id)data; + (id)dataWithContentsOfURL:(NSURL *)u; @end
@interface NSBundle : NSObject + (NSBundle *)mainBundle; - (NSURL *)resourceURL; @end
@interface NSURLRequest : NSObject + (id)requestWithURL:(NSURL *)u; - (NSURL *)URL; @end
@interface NSHTTPURLResponse : NSObject - (id)initWithURL:(NSURL *)u statusCode:(NSInteger)s HTTPVersion:(NSString *)v headerFields:(NSDictionary *)h; @end
@interface NSError : NSObject - (NSInteger)code; @end
// UIKit
@interface UIResponder : NSObject @end
@interface UIColor : NSObject + (UIColor *)colorWithRed:(CGFloat)r green:(CGFloat)g blue:(CGFloat)b alpha:(CGFloat)a; @end
@interface UIImage : NSObject + (UIImage *)systemImageNamed:(NSString *)n; @end
@interface UIView : UIResponder - (id)initWithFrame:(CGRect)f; - (CGRect)bounds; - (void)setFrame:(CGRect)f; - (void)addSubview:(UIView *)v; - (UIEdgeInsets)safeAreaInsets; - (void)setBackgroundColor:(UIColor *)c; - (void)setOpaque:(BOOL)o; - (void)setHidden:(BOOL)h; - (void)setNeedsLayout; - (CGSize)sizeThatFits:(CGSize)s; - (void)setTintColor:(UIColor *)c; - (void)setOverrideUserInterfaceStyle:(NSInteger)e; @end
@interface UIScrollView : UIView - (void)setContentInsetAdjustmentBehavior:(NSInteger)b; - (void)setBounces:(BOOL)b; @end
@interface UITabBarItem : NSObject - (id)initWithTitle:(NSString *)t image:(UIImage *)i tag:(NSInteger)n; - (NSInteger)tag; - (void)setBadgeValue:(NSString *)v; @end
@interface UITabBar : UIView - (void)setItems:(NSArray *)b; - (NSArray *)items; - (void)setSelectedItem:(UITabBarItem *)b; - (void)setDelegate:(id)d; @end
@interface UIPopoverPresentationController : NSObject - (void)setSourceView:(UIView *)v; - (void)setSourceRect:(CGRect)r; @end
typedef NSInteger UIStatusBarStyle;
@interface UIViewController : UIResponder - (UIView *)view; - (void)addChildViewController:(UIViewController *)c; - (void)didMoveToParentViewController:(UIViewController *)c; - (void)setAdditionalSafeAreaInsets:(UIEdgeInsets)m; - (void)viewDidLoad; - (void)viewDidLayoutSubviews; - (UIStatusBarStyle)preferredStatusBarStyle; - (void)setNeedsStatusBarAppearanceUpdate; - (UIViewController *)presentedViewController; - (void)presentViewController:(UIViewController *)c animated:(BOOL)a completion:(void (^)(void))h; - (UIPopoverPresentationController *)popoverPresentationController; @end
@interface UIActivityViewController : UIViewController - (id)initWithActivityItems:(NSArray *)a applicationActivities:(NSArray *)b; @end
@interface UIScene : UIResponder @end
@interface UIWindowScene : UIScene @end
@interface UISceneSession : NSObject @end
@interface UIApplicationShortcutItem : NSObject - (NSString *)type; @end
@interface UISceneConnectionOptions : NSObject - (UIApplicationShortcutItem *)shortcutItem; @end
@interface UIWindow : UIView - (id)initWithWindowScene:(UIWindowScene *)e; - (void)setRootViewController:(UIViewController *)c; - (void)makeKeyAndVisible; @end
@interface UIApplication : UIResponder + (UIApplication *)sharedApplication; - (void)openURL:(NSURL *)u options:(NSDictionary *)o completionHandler:(void (^)(BOOL))h; @end
extern int UIApplicationMain(int, char **, NSString *, NSString *);
// WebKit
@interface WKWebViewConfiguration : NSObject - (void)setURLSchemeHandler:(id)h forURLScheme:(NSString *)s; @end
@interface WKWebView : UIView - (id)initWithFrame:(CGRect)f configuration:(WKWebViewConfiguration *)c; - (void)setNavigationDelegate:(id)d; - (void)setUIDelegate:(id)d; - (void)setAllowsBackForwardNavigationGestures:(BOOL)s; - (void)setAllowsLinkPreview:(BOOL)s; - (UIScrollView *)scrollView; - (id)loadRequest:(NSURLRequest *)r; - (id)reload; - (void)evaluateJavaScript:(NSString *)s completionHandler:(void (^)(id, NSError *))h; @end
@interface WKNavigationAction : NSObject - (NSURLRequest *)request; - (NSInteger)navigationType; @end
@interface WKFrameInfo : NSObject - (NSURLRequest *)request; - (BOOL)isMainFrame; @end
@protocol WKURLSchemeTask - (NSURLRequest *)request; - (void)didReceiveResponse:(NSHTTPURLResponse *)r; - (void)didReceiveData:(NSData *)d; - (void)didFinish; @end
typedef NSInteger WKNavigationActionPolicy;
// CoreLocation
@interface CLLocation : NSObject - (CLLocationCoordinate2D)coordinate; - (double)horizontalAccuracy; @end
@interface CLLocationManager : NSObject - (void)setDelegate:(id)d; - (int)authorizationStatus; - (void)requestWhenInUseAuthorization; - (void)setDesiredAccuracy:(double)m; - (void)requestLocation; @end
#endif
