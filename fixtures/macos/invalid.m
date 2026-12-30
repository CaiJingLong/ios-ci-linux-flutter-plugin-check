#import <FlutterMacOS/FlutterMacOS.h>
void invalid_mac_call(id<FlutterPluginRegistrar> registrar) {
    [registrar nonexistentFixtureMethod];
}
