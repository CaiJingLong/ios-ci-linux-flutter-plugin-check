#ifndef IOS_PLUGIN_CHECK_PUBLIC_PLAYER_VIDEO_OUTPUT_H_
#define IOS_PLUGIN_CHECK_PUBLIC_PLAYER_VIDEO_OUTPUT_H_
#import <Foundation/Foundation.h>
#import <CoreMedia/CMTime.h>
#import <CoreVideo/CVPixelBuffer.h>
// Public measured media output declarations only, from Apple's documented
// Objective-C APIs. No buffer allocation, player implementation, or linking.
@class AVVideoComposition;
@interface AVPlayerItemOutput : NSObject
- (CMTime)itemTimeForHostTime:(CFTimeInterval)hostTimeInSeconds;
@end
@interface AVPlayerItemVideoOutput : AVPlayerItemOutput
- (instancetype)initWithOutputSettings:(nullable NSDictionary<NSString *, id> *)outputSettings
 __attribute__((availability(ios,introduced=10.0))) __attribute__((availability(macos,introduced=10.12)));
- (BOOL)hasNewPixelBufferForItemTime:(CMTime)itemTime;
- (nullable CVPixelBufferRef)copyPixelBufferForItemTime:(CMTime)itemTime
                                     itemTimeForDisplay:(nullable CMTime *)outItemTimeForDisplay
 CF_RETURNS_RETAINED;
@end
#endif
