#import <Foundation/Foundation.h>
#import <Flutter/FlutterCodecs.h>
NSData *fixture_encode(NSString *s) {
    return [[FlutterStandardMessageCodec sharedInstance] encode:s];
}
