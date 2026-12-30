#import <FlutterMacOS/FlutterMacOS.h>
template<typename T> T doubled(T x) { return x+x; }
NSNumber *macos_cpp_fixture(FlutterMethodCall *call) {
    return @(doubled(call.method.length));
}
