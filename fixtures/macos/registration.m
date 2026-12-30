#import <FlutterMacOS/FlutterMacOS.h>
#if !TARGET_OS_OSX || TARGET_OS_IOS || TARGET_OS_IPHONE || TARGET_OS_SIMULATOR
#error wrong macOS platform branch
#endif
@interface FixtureMacOSPlugin : NSObject <FlutterPlugin>
@end
@implementation FixtureMacOSPlugin
+ (void)registerWithRegistrar:(id<FlutterPluginRegistrar>)registrar {
    FlutterMethodChannel *channel =
       [FlutterMethodChannel methodChannelWithName:@"fixture.macos" binaryMessenger:registrar.messenger];
    [registrar addMethodCallDelegate:[[self alloc] init] channel:channel];
}
- (void)handleMethodCall:(FlutterMethodCall *)call result:(FlutterResult)result {
    result(@(call.method.length));
}
@end
